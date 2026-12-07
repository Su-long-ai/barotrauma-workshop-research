from __future__ import annotations

import argparse
import collections
import csv
import json
from pathlib import Path


def canonical_type(value: str) -> str:
    value = str(value or "").strip()
    if value.lower().startswith("barotrauma."):
        value = value[len("Barotrauma."):]
    if value.lower().startswith("items.components."):
        value = value[len("Items.Components."):]
    return value.lower()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("reports", nargs="+", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    exact = collections.defaultdict(list)
    domains = collections.defaultdict(list)

    for path in args.reports:
        data = json.loads(path.read_text(encoding="utf-8"))
        wid = str(data["workshop_id"])
        for hf in data.get("hook_files", []):
            src = hf.get("path", "")
            for p in hf.get("lua_patch_targets", []):
                typ = str(p.get("type", "")).strip()
                method = str(p.get("method", "")).strip()
                patch_id = str(p.get("patch_id", "")).strip()
                if typ:
                    domains[canonical_type(typ)].append((wid, src, patch_id, typ, method, "Lua"))
                if typ and method:
                    exact[f"{canonical_type(typ)}::{method.lower()}"].append((wid, src, patch_id, typ, method, "Lua"))
            for p in hf.get("csharp_method_targets", []):
                typ = str(p.get("type", "")).strip()
                method = str(p.get("method", "")).strip()
                if typ:
                    domains[canonical_type(typ)].append((wid, src, "", typ, method, "C#"))
                if typ and method:
                    exact[f"{canonical_type(typ)}::{method.lower()}"].append((wid, src, "", typ, method, "C#"))

    rows = []
    for level, mapping in (("exact_method", exact), ("type_domain", domains)):
        for target, refs in sorted(mapping.items()):
            mods = sorted({r[0] for r in refs})
            if len(mods) < 2:
                continue
            display = refs[0][3] if level == "type_domain" else f"{refs[0][3]}::{refs[0][4]}"
            rows.append({
                "level": level,
                "target": display,
                "workshop_ids": ";".join(mods),
                "occurrences": len(refs),
                "evidence": " | ".join(
                    f"{wid}:{lang}:{src}:{patch_id or method}"
                    for wid, src, patch_id, typ, method, lang in refs[:40]
                ),
            })

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["level", "target", "workshop_ids", "occurrences", "evidence"])
        w.writeheader()
        w.writerows(rows)
    print(f"cross_mod_hook_overlaps={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
