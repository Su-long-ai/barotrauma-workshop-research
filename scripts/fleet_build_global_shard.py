#!/usr/bin/env python3
"""Build one deterministic global broad-audit shard.

Global shard numbering shares the same pool as the initial V4 broad audit:
  0..3  = initial V4 broad audit
  4..7  = continuation round 1
  8..49 = remaining eligible pool (last shard may be partial)
"""
from __future__ import annotations
import argparse,csv
from pathlib import Path

P=Path("projects/latest_unrestricted_cn_2026-12-07")
C=P/"fleet/candidates"

def read(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def integer(v):
    try:return int(float(v or 0))
    except:return 0

def build_pool():
    excluded=set()
    for name in ("FLEET_DOWNLOAD_BATCH_01.txt","FLEET_DOWNLOAD_BATCH_02.txt","FLEET_DOWNLOAD_BATCH_03.txt"):
        p=C/name
        if p.exists():
            excluded.update(x.strip() for x in p.read_text().splitlines() if x.strip())
    cand=read(C/"FLEET_CANDIDATES_V1.csv")
    manual=read(C/"MANUAL_HIGH_VALUE_SEEDS_V1.csv")
    pool=[];seen=set(excluded)
    for r in manual:
        wid=r.get("WorkshopId","").strip()
        if wid and wid not in seen:
            pool.append(wid);seen.add(wid)
    ranked=sorted(
        cand,
        key=lambda r:(-float(r.get("VesselEvidenceScore") or 0),-integer(r.get("LifetimeSubscriptions")))
    )
    for r in ranked:
        wid=r["WorkshopId"]
        if wid in seen: continue
        if integer(r.get("FileSize"))>450_000_000: continue
        pool.append(wid);seen.add(wid)
    return pool,{r["WorkshopId"]:r for r in cand}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--global-shard",type=int,required=True)
    ap.add_argument("--count",type=int,default=40)
    ap.add_argument("--out",required=True)
    a=ap.parse_args()
    pool,by=build_pool()
    start=a.global_shard*a.count
    ids=pool[start:start+a.count]
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("\n".join(ids)+("\n" if ids else ""),encoding="utf-8")
    lines=[
        f"# Fleet global shard {a.global_shard}","",
        f"- pool size: **{len(pool)}**",
        f"- offset: **{start}**",
        f"- roots: **{len(ids)}**","",
        "| ID | Title | Size MiB | Evidence score |",
        "|---:|---|---:|---:|",
    ]
    for wid in ids:
        r=by.get(wid,{})
        lines.append(
            f"| {wid} | {r.get('Title','MANUAL_SEED').replace('|','/')} | "
            f"{integer(r.get('FileSize'))/1048576:.1f} | {r.get('VesselEvidenceScore','')} |"
        )
    out.with_suffix(".md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"global_shard={a.global_shard} roots={len(ids)} pool={len(pool)} offset={start}")

if __name__=="__main__":main()
