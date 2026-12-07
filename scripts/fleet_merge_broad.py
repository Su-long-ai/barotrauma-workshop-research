#!/usr/bin/env python3
"""Merge V3 entity evidence with parallel broad-audit shard evidence."""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path

def read(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--base",required=True)
    ap.add_argument("--shards-root",required=True)
    ap.add_argument("--out",required=True)
    a=ap.parse_args()
    base=Path(a.base);root=Path(a.shards_root);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)

    shard_files=sorted(root.rglob("FLEET_PLAYER_SUBS_V1.csv"))
    base_file=base/"FLEET_PLAYER_SUBS_V1.csv"
    v3_refresh=Path("projects/latest_unrestricted_cn_2026-12-07/fleet/entity_scan_v3/FLEET_PLAYER_SUBS_V1.csv")
    files=[base_file]
    if v3_refresh.exists() and v3_refresh != base_file:
        files.append(v3_refresh)
    files += shard_files
    allrows=[];field_order=[]
    for fp in files:
        if not fp.exists():continue
        rs=read(fp)
        for r in rs:
            for k in r:
                if k not in field_order:field_order.append(k)
            if fp == base_file:
                r["EvidenceSource"]="CUMULATIVE_BASE"
            elif fp == v3_refresh:
                r["EvidenceSource"]="V3_REFRESH"
            else:
                r["EvidenceSource"]=fp.parent.name
            if "EvidenceSource" not in field_order:field_order.append("EvidenceSource")
            allrows.append(r)

    dedup={}
    for r in allrows:
        key=(r.get("WorkshopId",""),r.get("SubFile",""),r.get("SubName",""))
        # File order is intentional: cumulative base -> refreshed V3 -> new shards.
        # Later evidence wins for the same concrete .sub.
        dedup[key]=r
    merged=list(dedup.values())
    merged.sort(key=lambda r:(r.get("WorkshopId",""),r.get("SubName",""),r.get("SubFile","")))
    with (out/"FLEET_PLAYER_SUBS_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=field_order,extrasaction="ignore");w.writeheader();w.writerows(merged)

    failure_rows=[]
    for fp in sorted(root.rglob("FLEET_SCAN_FAILURES_V1.csv")):
        for r in read(fp):
            r["Shard"]=fp.parent.name
            failure_rows.append(r)
    if failure_rows:
        fields=[]
        for r in failure_rows:
            for k in r:
                if k not in fields:fields.append(k)
        with (out/"FLEET_SCAN_FAILURES_BROAD_V4.csv").open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(failure_rows)

    base_count=len(read(base_file)) if base_file.exists() else 0
    refresh_count=len(read(v3_refresh)) if v3_refresh.exists() and v3_refresh != base_file else 0
    shard_count=sum(len(read(fp)) for fp in shard_files if fp.exists())
    status={
      "source_player_rows":len(allrows),
      "dedup_player_rows":len(merged),
      "base_player_rows":base_count,
      "v3_refresh_rows":refresh_count,
      "shard_player_rows":shard_count,
      "shard_failure_rows":len(failure_rows),
      "shard_files":len(shard_files),
    }
    (out/"BROAD_MERGE_STATUS_V4.json").write_text(json.dumps(status,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(status,ensure_ascii=False))
if __name__=="__main__":main()
