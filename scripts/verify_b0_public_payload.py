#!/usr/bin/env python3
"""Plan and verify the public Workshop roots required by the locked B0 profile.

This is a membership/identity lock, not a claim that Steam Workshop bytes are
immutably version-pinned. The exact runtime receipt records each downloaded tree
hash, while the profile SHA binds the intended Workshop ids and order.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import xml.etree.ElementTree as ET

B0_PROFILE_SHA256 = "3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
B0_WORKSHOP_IDS = [
    "3745737955",
    "2184257427",
    "2544952900",
    "3623124595",
    "2559634234",
    "2852411866",
    "2811300302",
    "3783463427",
    "3638836658",
    "3231293294",
    "3822006749",
    "3603749650",
    "2389600483",
    "3850067179",
    "3116931023",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_sha256(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted((x for x in root.rglob("*") if x.is_file()), key=lambda x: x.relative_to(root).as_posix()):
        rel = p.relative_to(root).as_posix().encode("utf-8")
        h.update(len(rel).to_bytes(4, "big"))
        h.update(rel)
        size = p.stat().st_size
        h.update(size.to_bytes(8, "big"))
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
    return h.hexdigest()


def attrs_casefold(root: ET.Element) -> dict[str, str]:
    return {str(k).casefold(): str(v) for k, v in root.attrib.items()}


def plan(out: Path) -> int:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(B0_WORKSHOP_IDS) + "\n", encoding="ascii")
    print(json.dumps({
        "schema": "qyz.g6.b0-public-payload-plan.v1",
        "profile_sha256": B0_PROFILE_SHA256,
        "workshop_ids": B0_WORKSHOP_IDS,
        "count": len(B0_WORKSHOP_IDS),
    }, indent=2))
    return 0


def check(content: Path, out: Path) -> int:
    rows = []
    errors: list[str] = []
    for wid in B0_WORKSHOP_IDS:
        root = content / wid
        fl = root / "filelist.xml"
        row = {
            "workshop_id": wid,
            "root": str(root),
            "present": root.is_dir(),
            "filelist_present": fl.is_file(),
        }
        if not root.is_dir():
            errors.append(f"{wid}: Workshop root missing")
            rows.append(row)
            continue
        if not fl.is_file():
            errors.append(f"{wid}: filelist.xml missing")
            rows.append(row)
            continue
        try:
            doc = ET.parse(fl).getroot()
            attrs = attrs_casefold(doc)
        except ET.ParseError as e:
            errors.append(f"{wid}: filelist parse error: {e}")
            rows.append(row)
            continue
        declared = attrs.get("steamworkshopid") or attrs.get("workshopid") or attrs.get("workshop") or ""
        if declared and declared != wid:
            errors.append(f"{wid}: filelist declares Workshop id {declared}")
        row.update({
            "declared_workshop_id": declared,
            "name": attrs.get("name", ""),
            "modversion": attrs.get("modversion", ""),
            "gameversion": attrs.get("gameversion", ""),
            "expectedhash": attrs.get("expectedhash", ""),
            "filelist_sha256": sha256_file(fl),
            "tree_sha256": tree_sha256(root),
            "file_count": sum(1 for p in root.rglob("*") if p.is_file()),
        })
        rows.append(row)

    report = {
        "schema": "qyz.g6.b0-public-payload-check.v1",
        "profile_sha256": B0_PROFILE_SHA256,
        "expected_workshop_ids": B0_WORKSHOP_IDS,
        "content_root": str(content),
        "packages": rows,
        "errors": errors,
        "outcome": "MATCH" if not errors else "MISMATCH",
        "boundary": (
            "MATCH proves every public Workshop root required by the locked B0 profile "
            "was downloaded under the intended Workshop id and records its exact runtime tree hash. "
            "Workshop bytes are not independently version-pinned by the B0 profile, so this supports "
            "PASS_PROFILE identity rather than candidate state PASS_EXACT."
        ),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 2


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--out", type=Path, required=True)
    c = sub.add_parser("check")
    c.add_argument("--content", type=Path, required=True)
    c.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.cmd == "plan":
        return plan(args.out)
    return check(args.content, args.out)


if __name__ == "__main__":
    raise SystemExit(main())
