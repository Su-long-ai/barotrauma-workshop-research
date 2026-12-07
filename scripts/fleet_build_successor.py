#!/usr/bin/env python3
"""Build the second bounded fleet entity-audit batch.

Batch 02 preserves manually identified battleship/carrier leads, excludes every Workshop root
already scanned in Batch 01, then fills remaining capacity from the entity-oriented discovery score.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

PROJECT = Path("projects/latest_unrestricted_cn_2026-12-07")
CAND = PROJECT / "fleet" / "candidates" / "FLEET_CANDIDATES_V1.csv"
BATCH1 = PROJECT / "fleet" / "candidates" / "FLEET_DOWNLOAD_BATCH_01.txt"
MANUAL = PROJECT / "fleet" / "candidates" / "MANUAL_HIGH_VALUE_SEEDS_V1.csv"
DISCOVERY = PROJECT / "data" / "discovery_candidates.csv"
OUTDIR = PROJECT / "fleet" / "candidates"


def read_csv(path):
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def to_int(v):
    try:
        return int(float(v or 0))
    except Exception:
        return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-items", type=int, default=36)
    ap.add_argument("--max-bytes", type=int, default=1_500_000_000)
    args = ap.parse_args()

    seen = {x.strip() for x in BATCH1.read_text(encoding="utf-8-sig").splitlines() if x.strip()}
    candidates = read_csv(CAND)
    by_id = {r["WorkshopId"]: r for r in candidates}
    discovery = {r["WorkshopId"]: r for r in read_csv(DISCOVERY)}
    manual = read_csv(MANUAL)

    selected = []
    selected_ids = set()
    total = 0

    def normalized(wid, role="", priority="", reason=""):
        r = dict(by_id.get(wid, {}))
        if not r:
            d = discovery.get(wid, {})
            r = {
                "WorkshopId": wid,
                "Title": d.get("Title", ""),
                "Tags": d.get("Tags", ""),
                "FileSize": to_int(d.get("FileSize")),
                "LifetimeSubscriptions": to_int(d.get("LifetimeSubscriptions")),
                "TimeUpdatedUTC": d.get("TimeUpdatedUTC", ""),
                "VesselEvidenceScore": 999 if priority == "FORCE" else 0,
                "Evidence": "manual_seed_outside_v1_roster",
                "Seed": "MANUAL",
                "URL": d.get("URL", f"https://steamcommunity.com/sharedfiles/filedetails/?id={wid}"),
            }
        r["ManualRole"] = role
        r["ManualPriority"] = priority
        r["ManualReason"] = reason
        return r

    def add(r, force=False):
        nonlocal total
        wid = r["WorkshopId"]
        if wid in seen or wid in selected_ids:
            return
        size = to_int(r.get("FileSize"))
        if not force:
            if len(selected) >= args.max_items:
                return
            if size > 350_000_000:
                return
            if total + size > args.max_bytes:
                return
        selected.append(r)
        selected_ids.add(wid)
        total += size

    for m in manual:
        if m.get("Priority") == "FORCE":
            add(normalized(m["WorkshopId"], m.get("TargetRole",""), m.get("Priority",""), m.get("Reason","")), force=True)
    for m in manual:
        if m.get("Priority") != "FORCE":
            add(normalized(m["WorkshopId"], m.get("TargetRole",""), m.get("Priority",""), m.get("Reason","")), force=False)

    ranked = sorted(
        candidates,
        key=lambda r: (-float(r.get("VesselEvidenceScore") or 0), -to_int(r.get("LifetimeSubscriptions")))
    )
    for r0 in ranked:
        if len(selected) >= args.max_items:
            break
        r = dict(r0)
        r["ManualRole"] = ""
        r["ManualPriority"] = ""
        r["ManualReason"] = ""
        add(r)

    fields = [
        "WorkshopId","Title","Tags","FileSize","LifetimeSubscriptions","TimeUpdatedUTC",
        "VesselEvidenceScore","Evidence","Seed","URL","ManualRole","ManualPriority","ManualReason"
    ]
    OUTDIR.mkdir(parents=True, exist_ok=True)
    with (OUTDIR / "FLEET_DOWNLOAD_BATCH_02.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(selected)
    (OUTDIR / "FLEET_DOWNLOAD_BATCH_02.txt").write_text(
        "\n".join(r["WorkshopId"] for r in selected) + "\n", encoding="utf-8"
    )

    md = [
        "# Fleet download batch 02",
        "",
        f"- Batch 01 excluded roots: **{len(seen)}**.",
        f"- New roots: **{len(selected)}**.",
        f"- Declared Workshop bytes: **{total/(1024**3):.2f} GiB**.",
        "- FORCE rows are targeted battleship/carrier leads found during successor research.",
        "",
        "| ID | Title | MiB | Score | Manual role | Priority |",
        "|---:|---|---:|---:|---|---|",
    ]
    for r in selected:
        md.append(
            f"| {r['WorkshopId']} | {r.get('Title','').replace('|','/')} | "
            f"{to_int(r.get('FileSize'))/1048576:.1f} | {r.get('VesselEvidenceScore','')} | "
            f"{r.get('ManualRole','')} | {r.get('ManualPriority','')} |"
        )
    (OUTDIR / "FLEET_DOWNLOAD_BATCH_02.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"fleet batch02={len(selected)} bytes={total}")


if __name__ == "__main__":
    main()
