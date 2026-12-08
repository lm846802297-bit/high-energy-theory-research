#!/usr/bin/env python3
"""Run a registered project's bounded CI manifest on the central runner."""
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PROFILE_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
ENV_RE = re.compile(r"^[A-Z_][A-Z0-9_]{0,63}$")
RESERVED_ENV = ("GITHUB_", "ACTIONS_", "RUNNER_", "CENTRAL_CI_")
PROTECTED_ENV = {"PATH", "HOME", "CI", "LANG", "TMPDIR", "PWD", "SHELL", "BASH_ENV"}
MAX_ARTIFACT_FILES = 500
MAX_ARTIFACT_BYTES = 250 * 1024 * 1024


def _integer(value, label, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
        raise ValueError(f"{label} must be an integer from {minimum} to {maximum}")
    return value


def _inside(root, relative, label):
    if not isinstance(relative, str) or not relative or "\x00" in relative:
        raise ValueError(f"{label} must be a non-empty relative path")
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_dir():
        raise ValueError(f"{label} escapes the source repository or is not a directory")
    return path


def validate_manifest(manifest, allowed_profiles, max_timeout, source_root):
    """Validate a project manifest without executing any project code."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    if set(manifest) - {"schema_version", "profile", "timeout_minutes", "steps", "artifacts"}:
        raise ValueError("manifest contains unsupported top-level fields")
    if manifest.get("schema_version") != 1 or isinstance(manifest.get("schema_version"), bool):
        raise ValueError("unsupported manifest schema version")
    profile = manifest.get("profile")
    if not isinstance(profile, str) or not PROFILE_RE.fullmatch(profile):
        raise ValueError("invalid CI profile")
    if profile not in set(allowed_profiles):
        raise ValueError("CI profile is not centrally allowlisted")

    total_timeout = _integer(manifest.get("timeout_minutes", max_timeout), "timeout_minutes", 1, max_timeout)
    steps = manifest.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= 20:
        raise ValueError("manifest must contain 1 to 20 steps")

    normalized = []
    timeout_sum = 0
    for index, step in enumerate(steps, 1):
        if not isinstance(step, dict):
            raise ValueError(f"step {index} must be an object")
        if set(step) - {"name", "run", "working_directory", "timeout_minutes", "env"}:
            raise ValueError(f"step {index} contains unsupported fields")
        name = step.get("name")
        command = step.get("run")
        if not isinstance(name, str) or not name.strip() or len(name) > 100:
            raise ValueError(f"step {index} has an invalid name")
        if not isinstance(command, str) or not command.strip() or len(command) > 8000:
            raise ValueError(f"step {index} has an invalid command")
        cwd = _inside(source_root, step.get("working_directory", "."), f"step {index} working_directory")
        timeout = _integer(step.get("timeout_minutes", min(10, total_timeout)), f"step {index} timeout_minutes", 1, total_timeout)
        timeout_sum += timeout

        step_env = step.get("env", {})
        if not isinstance(step_env, dict):
            raise ValueError(f"step {index} env must be an object")
        env = {}
        for key, value in step_env.items():
            if not isinstance(key, str) or not ENV_RE.fullmatch(key) or key.startswith(RESERVED_ENV) or key in PROTECTED_ENV:
                raise ValueError(f"step {index} contains a protected or invalid environment key")
            if not isinstance(value, str) or len(value) > 2000 or "\x00" in value:
                raise ValueError(f"step {index} contains an invalid environment value")
            env[key] = value

        normalized.append({"name": name, "run": command, "cwd": cwd, "timeout": timeout, "env": env})

    if timeout_sum > total_timeout:
        raise ValueError("sum of step timeouts exceeds the manifest timeout")

    artifacts = manifest.get("artifacts", [])
    if not isinstance(artifacts, list) or len(artifacts) > 30:
        raise ValueError("artifacts must be a list of at most 30 patterns")
    for pattern in artifacts:
        if not isinstance(pattern, str) or not pattern or len(pattern) > 500 or "\x00" in pattern:
            raise ValueError("invalid artifact pattern")
        p = Path(pattern)
        if p.is_absolute() or ".." in p.parts:
            raise ValueError("artifact pattern escapes the source repository")

    return {"profile": profile, "timeout": total_timeout, "steps": normalized, "artifacts": artifacts}


def _copy_artifacts(source, output, patterns):
    artifact_root = output / "artifacts"
    count = 0
    total = 0
    seen = set()
    for pattern in patterns:
        for item in source.glob(pattern):
            if item.is_symlink():
                raise ValueError("symlink artifacts are not permitted")
            if not item.is_file():
                continue
            resolved = item.resolve()
            if not resolved.is_relative_to(source):
                raise ValueError("artifact resolves outside the source repository")
            relative = item.relative_to(source)
            if relative in seen:
                continue
            seen.add(relative)
            count += 1
            total += item.stat().st_size
            if count > MAX_ARTIFACT_FILES or total > MAX_ARTIFACT_BYTES:
                raise ValueError("artifact export exceeds the central size/count limit")
            destination = artifact_root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, destination)


def main():
    started = datetime.now(timezone.utc)
    start_clock = time.monotonic()
    source = Path(os.environ["SOURCE"]).resolve()
    output = Path(os.environ["RUNNER_TEMP"]) / "central-ci-results"
    output.mkdir(parents=True, exist_ok=True)
    private = os.environ["VISIBILITY"] == "private"
    logs = output / "logs"
    logs.mkdir(exist_ok=True)
    steps = []
    status = "failed"
    profile = "unknown"
    failure_reason = None

    try:
        manifest_path = source / ".central-ci.json"
        if manifest_path.is_symlink() or not manifest_path.resolve().is_relative_to(source):
            raise ValueError("manifest must be a regular file inside the source repository")
        manifest_bytes = manifest_path.read_bytes()
        manifest = json.loads(manifest_bytes.decode("utf-8"))
        manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest()
        config = validate_manifest(
            manifest,
            os.environ["PROFILES"].split(","),
            _integer(int(os.environ["MAX_TIMEOUT"]), "central timeout", 1, 120),
            source,
        )
        profile = config["profile"]

        for index, step in enumerate(config["steps"], 1):
            child_env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "HOME": str(output / "home"),
                "CI": "true",
                "LANG": "C.UTF-8",
                "TMPDIR": str(output / "tmp"),
                "PYTHONUNBUFFERED": "1",
                "CI_CENTRAL_ROOT": os.environ.get("GITHUB_WORKSPACE", ""),
            }
            (output / "home").mkdir(exist_ok=True)
            (output / "tmp").mkdir(exist_ok=True)
            child_env.update(step["env"])
            log_path = logs / f"step-{index:02d}.log"
            try:
                with log_path.open("w", encoding="utf-8") as log:
                    result = subprocess.run(
                        ["bash", "--noprofile", "--norc", "-euo", "pipefail", "-c", step["run"]],
                        cwd=step["cwd"],
                        env=child_env,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        timeout=step["timeout"] * 60,
                        check=False,
                    )
                exit_code = result.returncode
                step_status = "passed" if exit_code == 0 else "failed"
            except subprocess.TimeoutExpired:
                exit_code = 124
                step_status = "timed_out"

            record = {
                "index": index,
                "name": step["name"] if not private else f"step-{index}",
                "status": step_status,
                "exit_code": exit_code,
                "timeout_minutes": step["timeout"],
                "working_directory": str(step["cwd"].relative_to(source)),
                "command_sha256": hashlib.sha256(step["run"].encode("utf-8")).hexdigest(),
            }
            if not private:
                record["log_file"] = f"logs/{log_path.name}"
                print(log_path.read_text(encoding="utf-8", errors="replace"))
            else:
                print(f"Private central CI step {index}: {step_status}")
            steps.append(record)
            if step_status != "passed":
                break

        if len(steps) != len(config["steps"]) or any(item["status"] != "passed" for item in steps):
            raise RuntimeError("one or more central CI steps did not pass")

        if not private:
            _copy_artifacts(source, output, config["artifacts"])
        status = "passed"

    except Exception as exc:
        failure_reason = str(exc) if not private else "private central CI execution failed"
        print("Central CI failed: " + failure_reason)

    summary = {
        "schema_version": 1,
        "status": status,
        "started_at": started.isoformat(),
        "duration_seconds": round(time.monotonic() - start_clock, 3),
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
        "steps": steps,
    }
    if not private:
        summary.update({
            "profile": profile,
            "source_repository": os.environ.get("SOURCE_REPOSITORY", "unknown"),
            "source_commit": os.environ["SOURCE_SHA"],
            "central_commit": os.environ.get("CENTRAL_COMMIT", "unknown"),
            "manifest_sha256": manifest_sha256 if "manifest_sha256" in locals() else None,
        })
        if failure_reason:
            summary["failure_reason"] = failure_reason
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as result_file:
            result_file.write(f"status={status}\n")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary_file:
            summary_file.write(f"## Central CI\n\nStatus: **{status.upper()}**\n")
    raise SystemExit(0 if status == "passed" else 1)


if __name__ == "__main__":
    main()
