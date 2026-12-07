#!/usr/bin/env python3
"""Build a reproducible high-value submarine audit roster from the current discovery snapshot.

The full discovery set remains authoritative. This script only chooses a bounded cloud-download
batch; it never drops candidates from the long-term fleet roster.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
from pathlib import Path

PROJECT = Path("projects/latest_unrestricted_cn_2026-12-07")
DISCOVERY = PROJECT / "data" / "discovery_candidates.csv"
MANIFEST = PROJECT / "collection" / "COLLECTION_MANIFEST_FINAL_V1.csv"
OUTDIR = PROJECT / "fleet" / "candidates"
BASELINE_ID = "2852411866"  # T.S.M MISSIONS; contains the current Guanwai baseline route.

VESSEL_WORDS = re.compile(
    r"(submarine|\bsub\b|ship|dreadnought|battleship|battlecruiser|cruiser|carrier|destroyer|"
    r"frigate|corvette|gunship|warship|flagship|tier\s*[123]|class\b|fleet|u-\d|"
    r"潜艇|潜航|舰|战列|航母|巡洋|驱逐|护卫|旗舰|炮舰|级)",
    re.I,
)
NON_VESSEL_WORDS = re.compile(
    r"(outpost|station|editor|black box|replay|hull deformation|crew ai|flora|subtitle|"
    r"mechanic|framework|library|sound replacer|training|hospital|optimizer|qol)",
    re.I,
)


def read_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def to_int(v):
    try:
        return int(float(v or 0))
    except Exception:
        return 0


def tagset(s):
    return {x.strip().lower() for x in (s or "").split(";") if x.strip()}


def vessel_score(row):
    title = row.get("Title", "")
    desc = row.get("ShortDescription", "")
    tags = tagset(row.get("Tags", ""))
    score = 0.0
    reasons = []
    if tags == {"submarine"}:
        score += 18
        reasons.append("pure_submarine_tag")
    elif "submarine" in tags:
        score += 7
        reasons.append("submarine_tag")
    if VESSEL_WORDS.search(title):
        score += 8
        reasons.append("vessel_title")
    if VESSEL_WORDS.search(desc[:900]):
        score += 3
        reasons.append("vessel_description")
    if NON_VESSEL_WORDS.search(title):
        score -= 12
        reasons.append("non_vessel_title_penalty")
    if len(tags) >= 7:
        score -= 3
        reasons.append("broad_content_penalty")
    lifetime = to_int(row.get("LifetimeSubscriptions"))
    current = to_int(row.get("Subscriptions"))
    favs = to_int(row.get("LifetimeFavorites"))
    score += min(12.0, math.log10(max(1, lifetime)) * 2.25)
    score += min(4.0, math.log10(max(1, current)) * 0.7)
    score += min(3.0, math.log10(max(1, favs)) * 0.55)
    signal = sum(to_int(row.get(k)) for k in ("SignalTopRated", "SignalTotalUniqueSubscribers", "SignalTrend"))
    score += min(6.0, signal * 0.12)
    return score, ";".join(reasons)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-items", type=int, default=28)
    ap.add_argument("--max-bytes", type=int, default=3_000_000_000)
    args = ap.parse_args()

    OUTDIR.mkdir(parents=True, exist_ok=True)
    rows = read_csv(DISCOVERY)
    by_id = {r["WorkshopId"]: r for r in rows}
    manifest = read_csv(MANIFEST)

    # Existing hand-curated submarine-profile roots are mandatory evidence seeds.
    seed_ids = [BASELINE_ID]
    for r in manifest:
        if r.get("Group") == "PROFILE_SUBMARINE":
            seed_ids.append(r["WorkshopId"])
    seed_ids = list(dict.fromkeys(seed_ids))

    candidates = []
    for r in rows:
        tags = tagset(r.get("Tags", ""))
        if "submarine" not in tags:
            continue
        score, why = vessel_score(r)
        candidates.append({
            "WorkshopId": r["WorkshopId"],
            "Title": r.get("Title", ""),
            "Tags": r.get("Tags", ""),
            "FileSize": to_int(r.get("FileSize")),
            "LifetimeSubscriptions": to_int(r.get("LifetimeSubscriptions")),
            "TimeUpdatedUTC": r.get("TimeUpdatedUTC", ""),
            "VesselEvidenceScore": round(score, 3),
            "Evidence": why,
            "Seed": "YES" if r["WorkshopId"] in seed_ids else "NO",
            "URL": r.get("URL", ""),
        })

    candidates.sort(key=lambda r: (r["Seed"] != "YES", -float(r["VesselEvidenceScore"]), -r["LifetimeSubscriptions"]))

    # Keep the entire roster, but build one bounded first cloud batch.
    selected = []
    selected_ids = set()
    total_bytes = 0

    def add_candidate(rec, force=False):
        nonlocal total_bytes
        if rec["WorkshopId"] in selected_ids:
            return
        size = rec["FileSize"]
        if not force and (len(selected) >= args.max_items or total_bytes + size > args.max_bytes):
            return
        selected.append(rec)
        selected_ids.add(rec["WorkshopId"])
        total_bytes += size

    for wid in seed_ids:
        r = next((x for x in candidates if x["WorkshopId"] == wid), None)
        if r:
            add_candidate(r, force=True)
        elif wid in by_id:
            src = by_id[wid]
            score, why = vessel_score(src)
            add_candidate({
                "WorkshopId": wid, "Title": src.get("Title", ""), "Tags": src.get("Tags", ""),
                "FileSize": to_int(src.get("FileSize")), "LifetimeSubscriptions": to_int(src.get("LifetimeSubscriptions")),
                "TimeUpdatedUTC": src.get("TimeUpdatedUTC", ""), "VesselEvidenceScore": round(score,3),
                "Evidence": why + ";forced_seed", "Seed": "YES", "URL": src.get("URL", "")
            }, force=True)

    for r in candidates:
        if len(selected) >= args.max_items:
            break
        add_candidate(r)

    fields = ["WorkshopId","Title","Tags","FileSize","LifetimeSubscriptions","TimeUpdatedUTC",
              "VesselEvidenceScore","Evidence","Seed","URL"]
    with (OUTDIR / "FLEET_CANDIDATES_V1.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(candidates)

    with (OUTDIR / "FLEET_DOWNLOAD_BATCH_01.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(selected)

    (OUTDIR / "FLEET_DOWNLOAD_BATCH_01.txt").write_text(
        "\n".join(r["WorkshopId"] for r in selected) + "\n", encoding="utf-8"
    )

    pure = sum(1 for r in candidates if tagset(r["Tags"]) == {"submarine"})
    md = [
        "# Fleet candidate roster V1",
        "",
        "Target: Barotrauma 1.15.34.1 player-driveable submarines.",
        "",
        f"- Discovery rows tagged Submarine: **{len(candidates)}**.",
        f"- Pure Submarine-tag roots: **{pure}**.",
        f"- Initial entity-download batch: **{len(selected)}** Workshop roots.",
        f"- Declared Workshop bytes in batch: **{total_bytes / (1024**3):.2f} GiB**.",
        f"- Mandatory baseline package: T.S.M MISSIONS \\({BASELINE_ID}\\), to locate and score **关外** from the actual .sub.",
        "- Existing PROFILE_SUBMARINE entries are forced into the first entity audit even when their title may be a false positive.",
        "",
        "## Batch 01",
        "",
        "| ID | Title | Size MiB | Evidence score | Seed |",
        "|---:|---|---:|---:|:---:|",
    ]
    for r in selected:
        md.append(f"| {r['WorkshopId']} | {r['Title'].replace('|','/')} | {r['FileSize']/1048576:.1f} | {r['VesselEvidenceScore']} | {r['Seed']} |")
    md += [
        "",
        "The batch is only a download bound, not a candidate cutoff. Entity results feed successor batches.",
    ]
    (OUTDIR / "FLEET_CANDIDATES_V1.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"fleet roster={len(candidates)} batch={len(selected)} bytes={total_bytes}")


if __name__ == "__main__":
    main()
