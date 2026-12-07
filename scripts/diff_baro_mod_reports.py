from __future__ import annotations

import argparse
import collections
import csv
import json
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("reports", nargs="+", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--mode", choices=["all", "definitions"], default="all")
    args = ap.parse_args()

    rows = []
    by_key = collections.defaultdict(list)
    for path in args.reports:
        data = json.loads(path.read_text(encoding="utf-8"))
        wid = str(data["workshop_id"])
        source = data.get("definitions", []) if args.mode == "definitions" else data.get("identifiers", [])
        for item in source:
            key = (str(item.get("tag", "")).lower(), str(item.get("identifier", "")).lower())
            if key[1]:
                by_key[key].append({
                    "workshop_id": wid,
                    "tag": item.get("tag", ""),
                    "identifier": item.get("identifier", ""),
                    "path": item.get("path", ""),
                    "override": item.get("override", ""),
                    "depth": item.get("depth", ""),
                })

    for (tag, ident), refs in sorted(by_key.items()):
        mods = sorted({r["workshop_id"] for r in refs})
        if len(mods) < 2:
            continue
        rows.append({
            "tag": tag,
            "identifier": ident,
            "workshop_ids": ";".join(mods),
            "occurrences": len(refs),
            "any_override": any(str(r["override"]).lower() in {"true", "1"} for r in refs),
            "paths": " | ".join(f'{r["workshop_id"]}:{r["path"]}@d{r["depth"]}' for r in refs[:30]),
        })

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["tag", "identifier", "workshop_ids", "occurrences", "any_override", "paths"])
        w.writeheader()
        w.writerows(rows)

    print(f"cross_mod_{args.mode}_collisions={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
