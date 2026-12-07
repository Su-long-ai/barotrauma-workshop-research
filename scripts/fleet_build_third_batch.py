#!/usr/bin/env python3
"""Build a third fleet batch from unresolved downloads, new manual seeds, and fresh candidates."""
from __future__ import annotations
import argparse, csv
from pathlib import Path

P=Path("projects/latest_unrestricted_cn_2026-12-07")
C=P/"fleet/candidates"
V2=P/"fleet/entity_scan_v2"

def rows(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def integer(x):
    try:return int(float(x or 0))
    except:return 0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--max-items",type=int,default=48)
    ap.add_argument("--max-bytes",type=int,default=1_500_000_000)
    a=ap.parse_args()

    cand=rows(C/"FLEET_CANDIDATES_V1.csv")
    by={r["WorkshopId"]:r for r in cand}
    manual=rows(C/"MANUAL_HIGH_VALUE_SEEDS_V1.csv")
    successful={x.strip() for x in (V2/"DOWNLOADED_WORKSHOP_IDS_V2.txt").read_text().splitlines() if x.strip()}
    failed=[r["WorkshopId"] for r in rows(V2/"FLEET_SCAN_FAILURES_V1.csv") if r["Stage"]=="download"]
    requested=set()
    for name in ("FLEET_DOWNLOAD_BATCH_01.txt","FLEET_DOWNLOAD_BATCH_02.txt"):
        requested.update(x.strip() for x in (C/name).read_text().splitlines() if x.strip())

    out=[]; ids=set(); total=0
    def make(wid,source,role="",priority="",reason=""):
        r=dict(by.get(wid,{}))
        if not r:
            r={"WorkshopId":wid,"Title":"","Tags":"","FileSize":0,"LifetimeSubscriptions":0,
               "TimeUpdatedUTC":"","VesselEvidenceScore":0,"Evidence":"manual_outside_roster",
               "Seed":"MANUAL","URL":f"https://steamcommunity.com/sharedfiles/filedetails/?id={wid}"}
        r.update({"Batch3Source":source,"ManualRole":role,"ManualPriority":priority,"ManualReason":reason})
        return r
    def add(r,force=False):
        nonlocal total
        wid=r["WorkshopId"]
        if wid in successful or wid in ids:return
        size=integer(r.get("FileSize"))
        if not force and (len(out)>=a.max_items or size>400_000_000 or total+size>a.max_bytes):return
        out.append(r);ids.add(wid);total+=size

    for wid in failed:
        add(make(wid,"V2_DOWNLOAD_RETRY"),force=True)

    for m in manual:
        wid=m["WorkshopId"]
        if wid not in successful:
            add(make(wid,"MANUAL_SEED",m.get("TargetRole",""),m.get("Priority",""),m.get("Reason","")),
                force=(m.get("Priority")=="FORCE"))

    ranked=sorted(cand,key=lambda r:(-float(r.get("VesselEvidenceScore") or 0),-integer(r.get("LifetimeSubscriptions"))))
    for r0 in ranked:
        if len(out)>=a.max_items:break
        if r0["WorkshopId"] in requested:continue
        r=dict(r0);r.update({"Batch3Source":"FRESH_RANKED","ManualRole":"","ManualPriority":"","ManualReason":""})
        add(r)

    fields=["WorkshopId","Title","Tags","FileSize","LifetimeSubscriptions","TimeUpdatedUTC","VesselEvidenceScore",
            "Evidence","Seed","URL","Batch3Source","ManualRole","ManualPriority","ManualReason"]
    with (C/"FLEET_DOWNLOAD_BATCH_03.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(out)
    (C/"FLEET_DOWNLOAD_BATCH_03.txt").write_text("\n".join(r["WorkshopId"] for r in out)+"\n",encoding="utf-8")
    md=["# Fleet download batch 03","",f"- V2 successful roots excluded: **{len(successful)}**.",
        f"- Batch 03 roots: **{len(out)}**.",f"- Declared bytes: **{total/(1024**3):.2f} GiB**.",
        "- Priority order: V2 connection failures -> new manual fleet seeds -> fresh ranked candidates.",
        "","| ID | Title | Source | Role | Priority |","|---:|---|---|---|---|"]
    for r in out:
        md.append(f"| {r['WorkshopId']} | {r.get('Title','').replace('|','/')} | {r['Batch3Source']} | {r.get('ManualRole','')} | {r.get('ManualPriority','')} |")
    (C/"FLEET_DOWNLOAD_BATCH_03.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    print(f"batch03 roots={len(out)} declared_bytes={total}")

if __name__=="__main__":main()
