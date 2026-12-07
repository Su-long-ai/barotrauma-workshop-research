#!/usr/bin/env python3
"""Build one deterministic continuation shard after the initial broad V4 audit."""
from __future__ import annotations
import argparse,csv
from pathlib import Path

P=Path("projects/latest_unrestricted_cn_2026-12-07")
C=P/"fleet/candidates"

def read(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def integer(v):
    try:return int(float(v or 0))
    except:return 0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--round",type=int,required=True,help="Continuation round; 1 starts after initial 4x40 broad shards")
    ap.add_argument("--shard",type=int,required=True)
    ap.add_argument("--count",type=int,default=40)
    ap.add_argument("--out",required=True)
    a=ap.parse_args()
    if a.round < 1: raise SystemExit("--round must be >= 1")

    excluded=set()
    for name in ("FLEET_DOWNLOAD_BATCH_01.txt","FLEET_DOWNLOAD_BATCH_02.txt","FLEET_DOWNLOAD_BATCH_03.txt"):
        p=C/name
        if p.exists(): excluded.update(x.strip() for x in p.read_text().splitlines() if x.strip())

    cand=read(C/"FLEET_CANDIDATES_V1.csv")
    by={r["WorkshopId"]:r for r in cand}
    manual=read(C/"MANUAL_HIGH_VALUE_SEEDS_V1.csv")

    retry_ids=[]
    for fail_path in (
        P/"fleet/broad_v4/FLEET_SCAN_FAILURES_BROAD_V4.csv",
        P/"fleet/broad_cumulative/FLEET_SCAN_FAILURES_BROAD_V4.csv",
    ):
        if not fail_path.exists():
            continue
        for r in read(fail_path):
            if r.get("Stage")=="download":
                wid=r.get("WorkshopId","").strip()
                if wid and wid not in retry_ids:
                    retry_ids.append(wid)

    pool=[];seen=set(excluded)
    for r in manual:
        wid=r["WorkshopId"]
        if wid not in seen:
            pool.append(wid);seen.add(wid)

    ranked=sorted(cand,key=lambda r:(-float(r.get("VesselEvidenceScore") or 0),-integer(r.get("LifetimeSubscriptions"))))
    for r in ranked:
        wid=r["WorkshopId"]
        if wid in seen: continue
        if integer(r.get("FileSize")) > 450_000_000: continue
        pool.append(wid);seen.add(wid)

    global_shard=a.round*4+a.shard
    start=global_shard*a.count
    ids=pool[start:start+a.count]
    # Retry prior broad download failures in the first shard of every continuation round.
    # They do not consume permanent pool positions and are deduplicated locally.
    if a.shard == 0 and retry_ids:
        ids=list(dict.fromkeys(retry_ids + ids))[:a.count]
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("\n".join(ids)+("\n" if ids else ""),encoding="utf-8")
    lines=[
        f"# Fleet continuation round {a.round} shard {a.shard}",
        "",
        f"- global shard: **{global_shard}**",
        f"- pool offset: **{start}**",
        f"- roots: **{len(ids)}**",
        "",
        "| ID | Title | Size MiB | Evidence score |",
        "|---:|---|---:|---:|",
    ]
    for wid in ids:
        r=by.get(wid,{})
        lines.append(f"| {wid} | {r.get('Title','MANUAL_SEED').replace('|','/')} | {integer(r.get('FileSize'))/1048576:.1f} | {r.get('VesselEvidenceScore','')} |")
    out.with_suffix(".md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"round={a.round} shard={a.shard} global_shard={global_shard} roots={len(ids)} pool={len(pool)} retry_ids={len(retry_ids)}")

if __name__=="__main__": main()
