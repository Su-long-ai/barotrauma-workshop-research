#!/usr/bin/env python3
"""Validate canonical project status and cross-branch navigation."""

import json
import re
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_REF = "refs/remotes/origin/release/one-click-2026-12-08"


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
        "schema_version", "updated_at", "project", "authority",
        "release", "steam_collection", "gates", "route_summary", "navigation",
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

    if authority.get("branch_reconciliation", {}).get("safe_to_force_reset_main") is not False:
        fail("branch reconciliation must explicitly protect the diverged main branch")

    breakdown = release.get("profile_entry_breakdown", {})
    if breakdown != {"vanilla": 1, "workshop": 26, "local_support": 8}:
        fail("release profile entry breakdown changed; update STATUS.json deliberately")
    if sum(breakdown.values()) != release.get("main_entries"):
        fail("release profile entry count does not match its breakdown")

    if steam.get("visibility") != "Private":
        fail("the canonical Steam collection must remain Private")
    if steam.get("public_manifest_present") != steam.get("public_manifest_count"):
        fail("public manifest is not fully present in the Steam collection")
    if steam.get("missing_count") != 0 or steam.get("duplicate_count") != 0:
        fail("Steam collection missing/duplicate counts are not zero")
    if steam.get("actual_member_count") != steam.get("public_manifest_count", 0) + steam.get("private_owner_support_count", 0):
        fail("Steam collection member accounting is inconsistent")

    if gates.get("promotion", {}).get("CORE") != "READY":
        fail("CORE promotion state must be explicit and READY")
    allowed = {"READY", "PASS", "BLOCKED", "PENDING", "OPTIONAL", "EXPERIMENTAL", "ISOLATED_EXPERIMENTAL", "HOLD", "FAIL"}
    for name, state in gates.get("promotion", {}).items():
        if state not in allowed:
            fail(f"unknown promotion state for {name}: {state}")

    required_files = [
        "README.md", "STATUS.md", "AGENTS.md",
        "docs/REPOSITORY_GUIDE.md", "docs/WORKFLOW_STANDARD.md",
        "docs/ROUTE_INDEX.md", "docs/BRANCH_RECONCILIATION.md", "docs/templates/ROUTE_STATE_TEMPLATE.md",
        ".github/PULL_REQUEST_TEMPLATE.md",
    ]
    missing_files = [path for path in required_files if not (ROOT / path).is_file()]
    if missing_files:
        fail(f"navigation/governance files missing: {missing_files}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for marker in ("STATUS.md", "STATUS.json", "AGENTS.md", "docs/ROUTE_INDEX.md", "docs/BRANCH_RECONCILIATION.md"):
        if marker not in readme:
            fail(f"README.md does not link the required entrypoint: {marker}")

    route_index = (ROOT / "docs/ROUTE_INDEX.md").read_text(encoding="utf-8")
    route_paths = re.findall(r"blob/release/one-click-2026-12-08/([^\s)]+)", route_index)
    if len(route_paths) < 15:
        fail(f"ROUTE_INDEX.md has too few direct release evidence links: {len(route_paths)}")

    ref_check = subprocess.run(
        ["git", "rev-parse", "--verify", RELEASE_REF],
        cwd=ROOT, capture_output=True, text=True,
    )
    if ref_check.returncode != 0:
        fail("release branch ref was not fetched; route-link validation cannot run")

    missing_links = []
    for path in route_paths:
        check = subprocess.run(
            ["git", "cat-file", "-e", f"{RELEASE_REF}:{path}"],
            cwd=ROOT, capture_output=True, text=True,
        )
        if check.returncode != 0:
            missing_links.append(path)
    if missing_links:
        fail(f"ROUTE_INDEX.md contains broken release links: {missing_links}")

    print("PASS: status schema, Steam invariants, promotion labels and route links")
    print(f"Project: {status['project'].get('name')} | Game: {status['project'].get('game_version')}")
    print(f"Release: {release.get('branch')} | Steam collection: {steam.get('id')} ({steam.get('visibility')})")
    print(f"Verified {len(route_paths)} direct links against {RELEASE_REF}")


if __name__ == "__main__":
    main()
