#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT=Path("projects/latest_unrestricted_cn_2026-12-07/fleet")
ACTIVE=ROOT/"ACTIVE_FLEET_INDEX_V1.json"
REGISTRY=ROOT/"GENERATED_LOCAL_PACKAGES_V1.json"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--active-index",default=str(ACTIVE))
    ap.add_argument("--registry",default=str(REGISTRY))
    ap.add_argument("--out",default=str(ROOT/"ACTIVE_DEPLOYMENT_REQUIREMENTS_V1.json"))
    a=ap.parse_args()

    active=json.loads(Path(a.active_index).read_text(encoding="utf-8"))
    if active.get("status")!="ACCEPTED":
        raise SystemExit("active fleet is not ACCEPTED")
    profile=Path(active["profile"])
    if not profile.exists():
        raise SystemExit(f"active profile missing: {profile}")
    registry=json.loads(Path(a.registry).read_text(encoding="utf-8")).get("packages",{})

    root=ET.parse(profile).getroot()
    enabled_workshops=[]
    enabled_locals=[]
    materialization_sources=[]
    for e in root:
        if e.tag=="Workshop":
            enabled_workshops.append({"id":e.attrib.get("id",""),"name":e.attrib.get("name","")})
        elif e.tag=="Local":
            name=e.attrib.get("name","")
            enabled_locals.append({"name":name})
            if name in registry:
                rec=registry[name]
                materialization_sources.append({
                    "id":str(rec["source_workshop_id"]),
                    "for_local_package":name,
                    "must_be_downloaded":True,
                    "must_not_be_enabled_as_source_root":True,
                    "builder":rec.get("builder",""),
                    "builder_config":rec.get("builder_config",""),
                    "install_folder":rec.get("install_folder",""),
                })

    enabled_ids={x["id"] for x in enabled_workshops}
    source_ids={x["id"] for x in materialization_sources}
    overlap=enabled_ids & source_ids
    if overlap:
        raise SystemExit(f"generated-local source Workshop unexpectedly enabled directly: {sorted(overlap)}")

    out={
        "schema":"fleet-active-deployment-requirements-v1",
        "active_source":active.get("source",""),
        "active_profile":str(profile),
        "deployable_ship_count":active.get("deployable_ship_count"),
        "enabled_workshops":enabled_workshops,
        "enabled_workshop_count":len(enabled_workshops),
        "enabled_locals":enabled_locals,
        "enabled_local_count":len(enabled_locals),
        "materialization_source_workshops":materialization_sources,
        "materialization_source_count":len(materialization_sources),
        "source_enable_overlap":sorted(overlap),
        "rule":"Materialization source Workshop roots must be downloaded but must not be enabled directly when the active profile uses their generated Local package.",
        "windows_apply_script":active.get("windows_apply_script","scripts/apply_active_fleet_windows.ps1"),
    }
    p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
