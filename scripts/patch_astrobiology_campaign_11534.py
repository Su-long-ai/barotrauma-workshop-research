#!/usr/bin/env python3
"""Narrow Barotrauma 1.15.34.1 campaign eligibility patch for Astrobiology fauna.

The current package declares the always-selected additive fauna master without
campaign=true. Barotrauma campaign rounds filter initial EventSet prefabs to
IsCampaignSet=true whenever any campaign-specific sets exist, so this master is
excluded before its distance-gated child sets can become pending.

This patch changes only that root EventSet eligibility bit. It does not change
commonness, species, distance gates, intensity, spawn counts or event timing.
"""
from __future__ import annotations
import argparse,hashlib,json,pathlib,re,xml.etree.ElementTree as ET

TARGET="astrobiology_fauna_additive_master"

def sha(p:pathlib.Path)->str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()

    fl=ET.parse(a.root/"filelist.xml").getroot()
    candidates=[]
    for e in fl.iter():
        fp=e.attrib.get("file","")
        if not fp.lower().endswith(".xml"): continue
        rel=re.sub(r"^%ModDir%[\\/]?","",fp,flags=re.I).replace("\\","/")
        p=a.root/pathlib.PurePosixPath(rel)
        if not p.exists(): continue
        raw=p.read_text(encoding="utf-8-sig",errors="strict")
        if TARGET in raw:
            candidates.append(p)
    if len(candidates)!=1:
        raise SystemExit(f"expected exactly one XML containing {TARGET}, got {len(candidates)}: {candidates}")
    p=candidates[0]
    before=p.read_text(encoding="utf-8-sig")
    xr=ET.fromstring(before)
    matches=[n for n in xr.iter() if n.tag.split("}")[-1].lower()=="eventset" and
             str(n.attrib.get("identifier","")).lower()==TARGET]
    if len(matches)!=1:
        raise SystemExit(f"expected one target EventSet, got {len(matches)}")
    attrs={str(k).lower():str(v).lower() for k,v in matches[0].attrib.items()}
    if attrs.get("campaign")=="true":
        raise SystemExit("target already campaign=true; patch no longer required")
    if attrs.get("additive")!="true":
        raise SystemExit(f"target additive drifted: {attrs.get('additive')}")
    if attrs.get("selectalways")!="true":
        raise SystemExit(f"target selectalways drifted: {attrs.get('selectalways')}")

    # Preserve author formatting: patch only the one opening EventSet tag.
    pat=re.compile(
        r'(<EventSet\\b(?=[^>]*\\bidentifier\\s*=\\s*["\\\']'+re.escape(TARGET)+
        r'["\\\'])[^>]*)(/?>)',
        re.I,
    )
    m=pat.search(before)
    if not m:
        raise SystemExit("target opening EventSet tag not found textually")
    opening=m.group(1)
    if re.search(r'\\bcampaign\\s*=',opening,re.I):
        raise SystemExit("campaign attribute already present with non-true value; refuse implicit overwrite")
    after=before[:m.start(1)]+opening+' campaign="true"'+m.group(2)+before[m.end(2):]
    p.write_text(after,encoding="utf-8")

    rec={
        "schema":"qyz.world.astrobiology.campaign-eligibility-patch.v1",
        "target_game":"1.15.34.1",
        "workshop_id":"3745737955",
        "file":p.relative_to(a.root).as_posix(),
        "eventset_identifier":TARGET,
        "change":"add campaign=true to existing additive/selectalways master only",
        "behavior_scope":"campaign eligibility only; no commonness/species/distance/intensity/spawn-count changes",
        "before_sha256":hashlib.sha256(before.encode("utf-8")).hexdigest(),
        "after_sha256":hashlib.sha256(after.encode("utf-8")).hexdigest(),
        "pass":before!=after,
    }
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
