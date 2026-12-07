#!/usr/bin/env python3
"""Validate untrusted CI dispatch metadata against the central allowlists."""
import json
import os
import re
import sys
from pathlib import Path

OWNER = "lm846802297-bit"
REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")
PROFILE_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")


def _private_entries(value):
    if isinstance(value, str):
        try:
            value = json.loads(value or "[]")
        except json.JSONDecodeError as exc:
            raise ValueError("private allowlist is not valid JSON") from exc
    if isinstance(value, dict):
        value = value.get("repositories", [])
    if not isinstance(value, list):
        raise ValueError("private allowlist must be a JSON array")
    result = {}
    for item in value:
        if not isinstance(item, dict):
            raise ValueError("private allowlist entries must be objects")
        name = item.get("repository")
        if not isinstance(name, str) or not REPOSITORY_RE.fullmatch(name):
            raise ValueError("private allowlist contains an invalid repository name")
        if name in result:
            raise ValueError("private allowlist contains a duplicate repository")
        result[name] = item
    return result


def validate_request(event_name, event, registry, private_allowlist="[]"):
    """Return normalized request metadata or raise ValueError."""
    if event_name not in ("repository_dispatch", "workflow_dispatch"):
        raise ValueError("unsupported event")
    if not isinstance(event, dict) or not isinstance(registry, dict):
        raise ValueError("event and registry must be objects")

    payload = event.get("client_payload", {}) if event_name == "repository_dispatch" else event.get("inputs", {})
    if not isinstance(payload, dict):
        raise ValueError("event payload must be an object")

    repository = payload.get("repository")
    sha = payload.get("sha")
    if not isinstance(repository, str) or not REPOSITORY_RE.fullmatch(repository):
        raise ValueError("invalid repository")
    if repository.split("/", 1)[0].lower() != OWNER:
        raise ValueError("repository owner is not registered")
    if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
        raise ValueError("full 40-character commit SHA required")

    public = registry.get("repositories")
    if not isinstance(public, dict):
        raise ValueError("public repository registry is invalid")
    private = _private_entries(private_allowlist)

    if repository in public:
        entry = public[repository]
        visibility = "public"
    else:
        entry = private.get(repository)
        visibility = "private"
        if entry is None:
            raise ValueError("repository is not registered")
        if event_name != "repository_dispatch":
            raise ValueError("private repositories must use repository_dispatch")

    if not isinstance(entry, dict):
        raise ValueError("repository registry entry must be an object")
    if entry.get("visibility", visibility) != visibility:
        raise ValueError("repository visibility does not match its registry")
    profiles = entry.get("allowed_profiles")
    if not isinstance(profiles, list) or not profiles:
        raise ValueError("repository must allow at least one CI profile")
    if any(not isinstance(p, str) or not PROFILE_RE.fullmatch(p) for p in profiles):
        raise ValueError("repository contains an invalid CI profile")
    if len(set(profiles)) != len(profiles):
        raise ValueError("repository contains duplicate CI profiles")
    timeout = entry.get("max_timeout_minutes", 45)
    if isinstance(timeout, bool) or not isinstance(timeout, int) or not 1 <= timeout <= 120:
        raise ValueError("repository timeout must be an integer from 1 to 120 minutes")

    return {
        "repository": repository,
        "sha": sha.lower(),
        "visibility": visibility,
        "profiles": profiles,
        "timeout": timeout,
    }


def main():
    try:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
        event_name = os.environ["GITHUB_EVENT_NAME"]
        if event_name == "workflow_dispatch":
            event = {
                "inputs": {
                    "repository": event.get("inputs", {}).get("repository") or os.environ.get("REPOSITORY_INPUT", ""),
                    "sha": event.get("inputs", {}).get("sha") or os.environ.get("SHA_INPUT", ""),
                }
            }
        registry = json.loads(Path("ci/repositories.json").read_text(encoding="utf-8"))
        result = validate_request(event_name, event, registry, os.environ.get("PRIVATE_ALLOWLIST", "[]"))
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            output.write(f"repository={result['repository']}\n")
            output.write(f"sha={result['sha']}\n")
            output.write(f"visibility={result['visibility']}\n")
            output.write(f"profiles={','.join(result['profiles'])}\n")
            output.write(f"timeout={result['timeout']}\n")
    except Exception as exc:
        print("Central CI request rejected: " + str(exc), file=sys.stderr)
        raise SystemExit(2)


if __name__ == "__main__":
    main()
