#!/usr/bin/env python3
"""Build deterministic broad-audit shards after the focused fleet batches."""
from __future__ import annotations
import argparse,csv
from pathlib import Path

P=Path("projects/latest_unrestricted_cn_2026-12-07")
C=P/"fleet/candidates"

def read(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def i(v):
    try:return int(float(v or 0))
    except:return 0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--shard",type=int,required=True)
    ap.add_argument("--count",type=int,default=40)
    ap.add_argument("--out",required=True)
    a=ap.parse_args()

    excluded=set()
    for name in ("FLEET_DOWNLOAD_BATCH_01.txt","FLEET_DOWNLOAD_BATCH_02.txt","FLEET_DOWNLOAD_BATCH_03.txt"):
        p=C/name
        if p.exists():excluded.update(x.strip() for x in p.read_text().splitlines() if x.strip())

    cand=read(C/"FLEET_CANDIDATES_V1.csv")
    by={r["WorkshopId"]:r for r in cand}
    manual=read(C/"MANUAL_HIGH_VALUE_SEEDS_V1.csv")
    manual_ids=[]
    for r in manual:
        wid=r["WorkshopId"]
        if wid not in excluded and wid not in manual_ids:manual_ids.append(wid)

    ranked=sorted(cand,key=lambda r:(-float(r.get("VesselEvidenceScore") or 0),-i(r.get("LifetimeSubscriptions"))))
    pool=[]
    seen=set(excluded)
    for wid in manual_ids:
        if wid not in seen:
            pool.append(wid);seen.add(wid)
    for r in ranked:
        wid=r["WorkshopId"]
        if wid in seen:continue
        if i(r.get("FileSize"))>450_000_000:continue
        pool.append(wid);seen.add(wid)

    start=a.shard*a.count
    ids=pool[start:start+a.count]
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("\n".join(ids)+"\n",encoding="utf-8")
    md=out.with_suffix(".md")
    lines=[f"# Broad fleet shard {a.shard}","",f"- offset: **{start}**",f"- roots: **{len(ids)}**","",
           "| ID | Title | Size MiB | Evidence score |","|---:|---|---:|---:|"]
    for wid in ids:
        r=by.get(wid,{})
        title=r.get("Title","MANUAL_SEED")
        lines.append(f"| {wid} | {title.replace('|','/')} | {i(r.get('FileSize'))/1048576:.1f} | {r.get('VesselEvidenceScore','')} |")
    md.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"broad shard={a.shard} roots={len(ids)}")

if __name__=="__main__":main()
