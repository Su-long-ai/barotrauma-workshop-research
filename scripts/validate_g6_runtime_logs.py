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
LEAVING_SUB = re.compile(r"leaving sub:\s*([^,\r\n]+)", re.I)


def normalize_selected(raw: str) -> str:
    # The dedicated-server console may append a parenthesized diagnostic after
    # the exact submarine name. Accept only that suffix; never substring-match.
    return re.sub(r"\s+\([^()\r\n]*\)\s*$", "", raw).strip()


def clean(text: str) -> str:
    return ANSI.sub("", text).replace("\r\n", "\n").replace("\r", "\n")


def inspect(path: Path) -> dict:
    raw = clean(path.read_text(encoding="utf-8", errors="replace"))
    selected_raw = [x.strip() for x in SELECTED.findall(raw)]
    leaving_raw = [x.strip() for x in LEAVING_SUB.findall(raw)]
    return {
        "path": str(path),
        "versions": sorted(set(VERSION.findall(raw))),
        "selected_submarines_raw": selected_raw,
        "selected_submarines": [normalize_selected(x) for x in selected_raw],
        "transition_leaving_submarines_raw": leaving_raw,
        "transition_leaving_submarines": [normalize_selected(x) for x in leaving_raw],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase1-log", required=True, type=Path)
    ap.add_argument("--phase2-log", required=True, type=Path)
    ap.add_argument("--expected-version", required=True)
    ap.add_argument("--expected-submarine", required=True)
    ap.add_argument(
        "--result",
        type=Path,
        help="Optional canonical RESULT.json; when supplied, save-root version/submarine identity is authoritative.",
    )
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
    leaving = p1["transition_leaving_submarines"]
    save_identity = []
    if args.result:
        payload = json.loads(args.result.read_text(encoding="utf-8"))
        candidates = [
            ("phase1.a_save", ((payload.get("phase1") or {}).get("a_save") or {})),
            ("phase1.b_save", ((payload.get("phase1") or {}).get("b_save") or {})),
            ("phase2.b_save", ((payload.get("phase2") or {}).get("b_save") or {})),
        ]
        for label, rec in candidates:
            if not rec:
                continue
            item = {
                "label": label,
                "save_version": rec.get("save_version", ""),
                "submarine_name": rec.get("submarine_name", ""),
                "sha256": rec.get("sha256", ""),
            }
            save_identity.append(item)
            if item["save_version"] != args.expected_version:
                errors.append(
                    f"{label}: save version {item['save_version']!r} != {args.expected_version!r}"
                )
            if item["submarine_name"] != args.expected_submarine:
                errors.append(
                    f"{label}: exact saved submarine {item['submarine_name']!r} "
                    f"!= {args.expected_submarine!r}"
                )
        if not save_identity:
            errors.append("RESULT.json contains no authoritative campaign save identity")
    else:
        if args.expected_submarine not in selected and args.expected_submarine not in leaving:
            errors.append(
                f"phase1: exact runtime submarine {args.expected_submarine!r} not observed in "
                f"lobby selection or production transition; selected={selected!r}, leaving={leaving!r}"
            )

    receipt = {
        "schema": "qyz.g6.runtime-log-identity.v2",
        "expected_version": args.expected_version,
        "expected_submarine": args.expected_submarine,
        "identity_authority": "campaign-save-root" if args.result else "server-console",
        "result_path": str(args.result) if args.result else None,
        "save_identity": save_identity,
        "phase1": p1,
        "phase2": p2,
        "console_submarine_diagnostic": {
            "selected": selected,
            "transition_leaving": leaving,
        },
        "pass": not errors,
        "errors": errors,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
