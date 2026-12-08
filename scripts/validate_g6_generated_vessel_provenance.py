#!/usr/bin/env python3
"""Bind a freshly generated local vessel package back to its source Workshop ID."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--identity", required=True, type=Path)
    ap.add_argument("--build-manifest", required=True, type=Path)
    ap.add_argument("--text-report", required=True, type=Path)
    ap.add_argument("--source-workshop-id", required=True)
    ap.add_argument("--generated-package-name", required=True)
    ap.add_argument("--submarine", required=True)
    ap.add_argument("--game-version", default="1.15.34.1")
    ap.add_argument("--link-report", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    ident = json.loads(args.identity.read_text(encoding="utf-8"))
    build = json.loads(args.build_manifest.read_text(encoding="utf-8"))
    text_report = json.loads(args.text_report.read_text(encoding="utf-8"))
    link = json.loads(args.link_report.read_text(encoding="utf-8")) if args.link_report else None
    errors: list[str] = []

    if build.get("pass") is not True:
        errors.append("builder manifest is not passing")
    if str(build.get("source_workshop_id") or "") != args.source_workshop_id:
        errors.append("builder source_workshop_id mismatch")
    if str(build.get("generated_package_name") or "") != args.generated_package_name:
        errors.append("builder generated_package_name mismatch")
    target_version = build.get("target_game_version")
    if target_version not in (None, "", args.game_version):
        errors.append(f"builder target game version mismatch: {target_version!r}")
    targets = list(build.get("target_submarines") or [])
    if targets and args.submarine not in targets:
        errors.append(f"builder target submarines do not contain {args.submarine!r}")
    if int(text_report.get("literal_count", -1)) != 0:
        errors.append("generated package still has visible literal text")
    if link is not None:
        if link.get("carrier_link_integrity_pass") is not True:
            errors.append("generated carrier link integrity did not pass")
        if int(link.get("unresolved_craft_count", -1)) != 0:
            errors.append("generated carrier has unresolved craft links")

    packages = ident.get("packages") or []
    matches = [
        pkg for pkg in packages
        if pkg.get("type") == "Local"
        and str(pkg.get("name") or "") == args.generated_package_name
    ]
    if len(matches) != 1:
        errors.append(
            f"exact profile identity has {len(matches)} matching generated packages; expected 1"
        )
        pkg = {}
    else:
        pkg = matches[0]
    tree = str(pkg.get("tree_sha256") or "")
    if len(tree) != 64:
        errors.append("generated package tree hash missing/invalid in profile identity")

    receipt = {
        "schema": "qyz.g6.generated-vessel-source-proof.v1",
        "game_version": args.game_version,
        "source_workshop_id": args.source_workshop_id,
        "generated_package_name": args.generated_package_name,
        "generated_package_tree_sha256": tree,
        "submarine": args.submarine,
        "profile_sha256": ident.get("profile_sha256"),
        "build_manifest": str(args.build_manifest),
        "build_manifest_sha256": sha256_file(args.build_manifest),
        "text_report": str(args.text_report),
        "text_report_sha256": sha256_file(args.text_report),
        "link_report": str(args.link_report) if args.link_report else "",
        "link_report_sha256": sha256_file(args.link_report) if args.link_report else "",
        "builder_summary": {
            "source_package_name": build.get("source_package_name"),
            "target_submarines": build.get("target_submarines"),
            "does_not_vendor_workshop_assets_in_git": build.get("does_not_vendor_workshop_assets_in_git"),
        },
        "pass": not errors,
        "errors": errors,
        "boundary": (
            "This proof maps one validated generated Local package in the exact runtime profile "
            "back to one source Workshop ID. It does not enable or test the source Workshop package."
        ),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
