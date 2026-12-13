#!/usr/bin/env python3
"""Run the pinned central standards-adoption validator against the source checkout."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

VALIDATOR_SHA = "db503f0eb579bdbcac702e44237a6610c34690e7"
CENTRAL_REPOSITORY_URL = "https://github.com/lm846802297-bit/high-energy-theory-research.git"
SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")


def checkout_commit(destination, commit):
    if not SHA_RE.fullmatch(commit):
        raise ValueError("a full 40-character central commit SHA is required")
    destination.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", str(destination)], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["git", "-C", str(destination), "remote", "add", "origin", CENTRAL_REPOSITORY_URL], check=True)
    subprocess.run(
        ["git", "-C", str(destination), "fetch", "--no-tags", "--depth=1", "origin", commit],
        check=True,
    )
    subprocess.run(["git", "-C", str(destination), "checkout", "--detach", "FETCH_HEAD"], check=True)


def main():
    project_root = Path.cwd().resolve()
    central_root = Path(os.environ["CI_CENTRAL_ROOT"]).resolve()
    temp_root = Path(os.environ["TMPDIR"]).resolve()
    lock = project_root / "research/standards-lock.yaml"
    if not lock.is_file():
        raise FileNotFoundError("research/standards-lock.yaml is required")

    lock_data = yaml.safe_load(lock.read_text(encoding="utf-8"))
    central_sha = lock_data.get("source_commit")
    if not isinstance(central_sha, str) or not SHA_RE.fullmatch(central_sha):
        raise ValueError("standards lock must pin a full 40-character source_commit")

    validator_root = temp_root / "central-validator"
    standards_root = temp_root / "central-standards"
    checkout_commit(validator_root, VALIDATOR_SHA)
    checkout_commit(standards_root, central_sha)

    validator = validator_root / "docs/schemas/validate_standards_adoption.py"
    if not validator.is_file():
        raise FileNotFoundError("pinned central standards validator is missing")

    def validate(extra):
        command = [
            sys.executable,
            str(validator),
            "--repo-root",
            str(project_root),
            "--central-root",
            str(standards_root),
            "--require-central-commit",
            "--lock",
            str(lock),
            *extra,
        ]
        subprocess.run(command, cwd=project_root, check=True)

    validate([])
    task_count = 0
    task_dir = project_root / "research/standards-provenance/tasks"
    if task_dir.is_dir():
        for task in sorted(task_dir.glob("*.json")):
            extra = ["--task-provenance", str(task)]
            report = project_root / "research/standards-provenance/reports" / task.name
            if report.is_file():
                extra.extend(["--report", str(report)])
            validate(extra)
            task_count += 1

    manifest_count = 0
    ignored = {".git", ".venv", "node_modules", "__pycache__"}
    for manifest_path in project_root.rglob("run_manifest.json"):
        if ignored.intersection(manifest_path.parts):
            continue
        try:
            record = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if record.get("extensions", {}).get("standards_provenance") is not None:
            validate(["--run-manifest", str(manifest_path)])
            manifest_count += 1

    print(json.dumps({
        "status": "passed",
        "project": project_root.name,
        "validator_commit": VALIDATOR_SHA,
        "standards_commit": central_sha,
        "task_provenance_records": task_count,
        "run_manifests": manifest_count,
    }, indent=2))


if __name__ == "__main__":
    main()
