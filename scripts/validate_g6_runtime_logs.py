#!/usr/bin/env python3
"""Validate runtime version and selected-vessel identity from canonical G6 server logs."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
VERSION = re.compile(r"^\s*Barotrauma (?:Dedicated Server\s+|v)(\d+\.\d+\.\d+\.\d+)\b", re.M)
SELECTED = re.compile(r"^\s*Selected (?:submarine|sub):\s*(.*?)\s*$", re.M | re.I)


def normalize_selected(raw: str) -> str:
    # The dedicated-server console may append a parenthesized diagnostic after
    # the exact submarine name. Accept only that suffix; never substring-match.
    return re.sub(r"\s+\([^()\r\n]*\)\s*$", "", raw).strip()


def clean(text: str) -> str:
    return ANSI.sub("", text).replace("\r\n", "\n").replace("\r", "\n")


def inspect(path: Path) -> dict:
    raw = clean(path.read_text(encoding="utf-8", errors="replace"))
    selected_raw = [x.strip() for x in SELECTED.findall(raw)]
    return {
        "path": str(path),
        "versions": sorted(set(VERSION.findall(raw))),
        "selected_submarines_raw": selected_raw,
        "selected_submarines": [normalize_selected(x) for x in selected_raw],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase1-log", required=True, type=Path)
    ap.add_argument("--phase2-log", required=True, type=Path)
    ap.add_argument("--expected-version", required=True)
    ap.add_argument("--expected-submarine", required=True)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    p1 = inspect(args.phase1_log)
    p2 = inspect(args.phase2_log)
    errors: list[str] = []
    for label, rec in (("phase1", p1), ("phase2", p2)):
        if rec["versions"] != [args.expected_version]:
            errors.append(
                f"{label}: expected one runtime version {args.expected_version}, "
                f"observed {rec['versions']!r}"
            )

    selected = p1["selected_submarines"]
    if args.expected_submarine not in selected:
        errors.append(
            f"phase1: exact selected submarine {args.expected_submarine!r} not observed; "
            f"observed={selected!r}"
        )

    receipt = {
        "schema": "qyz.g6.runtime-log-identity.v1",
        "expected_version": args.expected_version,
        "expected_submarine": args.expected_submarine,
        "phase1": p1,
        "phase2": p2,
        "pass": not errors,
        "errors": errors,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
