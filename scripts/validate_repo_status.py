#!/usr/bin/env python3
"""Validate the lightweight, human- and machine-readable repository entrypoints."""

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def main() -> None:
    status_path = ROOT / "STATUS.json"
    if not status_path.is_file():
        fail("STATUS.json is missing")

    try:
        status = json.loads(status_path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"STATUS.json is invalid JSON: {exc}")

    required = [
        "schema_version",
        "updated_at",
        "project",
        "authority",
        "release",
        "steam_collection",
        "gates",
        "route_summary",
        "navigation",
    ]
    missing = [key for key in required if key not in status]
    if missing:
        fail(f"STATUS.json missing required keys: {missing}")

    if status["schema_version"] != 1:
        fail("Unsupported STATUS.json schema_version")

    try:
        date.fromisoformat(status["updated_at"])
    except Exception:
        fail("updated_at must be an ISO date (YYYY-MM-DD)")

    authority = status["authority"]
    release = status["release"]
    steam = status["steam_collection"]
    gates = status["gates"]

    if authority.get("release_branch") != release.get("branch"):
        fail("authority.release_branch and release.branch disagree")

    if not authority.get("branch_reconciliation", {}).get("safe_to_force_reset_main") is False:
        fail("branch reconciliation must explicitly protect the diverged main branch")

    if steam.get("visibility") != "Private":
        fail("the canonical Steam collection must remain Private")

    if steam.get("public_manifest_present") != steam.get("public_manifest_count"):
        fail("public manifest is not fully present in the Steam collection")

    if steam.get("missing_count") != 0 or steam.get("duplicate_count") != 0:
        fail("Steam collection missing/duplicate counts are not zero")

    if gates.get("promotion", {}).get("CORE") != "READY":
        fail("CORE promotion state must be explicit and READY")

    allowed = {"READY", "PASS", "BLOCKED", "PENDING", "OPTIONAL", "EXPERIMENTAL", "ISOLATED_EXPERIMENTAL", "HOLD", "FAIL"}
    for name, state in gates.get("promotion", {}).items():
        if state not in allowed:
            fail(f"unknown promotion state for {name}: {state}")

    required_files = [
        "README.md",
        "STATUS.md",
        "AGENTS.md",
        "docs/REPOSITORY_GUIDE.md",
        "docs/WORKFLOW_STANDARD.md",
        "docs/ROUTE_INDEX.md",
        ".github/PULL_REQUEST_TEMPLATE.md",
    ]
    missing_files = [path for path in required_files if not (ROOT / path).is_file()]
    if missing_files:
        fail(f"navigation/governance files missing: {missing_files}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for marker in ("STATUS.md", "STATUS.json", "AGENTS.md", "docs/ROUTE_INDEX.md"):
        if marker not in readme:
            fail(f"README.md does not link the required entrypoint: {marker}")

    print("PASS: STATUS.json schema, Steam privacy/integrity, promotion states and navigation files")
    print(f"Project: {status['project'].get('name')} | Game: {status['project'].get('game_version')}")
    print(f"Release: {release.get('branch')} | Steam collection: {steam.get('id')} ({steam.get('visibility')})")


if __name__ == "__main__":
    main()
