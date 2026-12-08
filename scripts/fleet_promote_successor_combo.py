#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT=Path("projects/latest_unrestricted_cn_2026-12-07/fleet")
ACTIVE=ROOT/"ACTIVE_FLEET_INDEX_V1.json"
BASE_CSV=ROOT/"accepted_extended_v1/FLEET_ACCEPTED_EXTENDED_V1.csv"
BASE_PROFILE=ROOT/"profiles/QYZ_FLEET_RUNTIME_ACCEPTED_PLUS_DTVN_V1.xml"
PLAN=ROOT/"successor_combo_v1/PLAN.json"
RESULT=ROOT/"successor_combo_v1/RESULT.json"
RANKING=ROOT/"final_complete/FLEET_STATIC_RANKING_V3.csv"
OUT=ROOT/"accepted_successor_v1"
PROFILE_OUT=ROOT/"profiles/QYZ_FLEET_RUNTIME_ACCEPTED_SUCCESSOR_V1.xml"
GENERATED_REGISTRY=ROOT/"GENERATED_LOCAL_PACKAGES_V1.json"
ROLES=("ATTACK","BATTLESHIP","CARRIER","SUPPORT")

def read_csv(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def ranking_map():
    return {(r["WorkshopId"],r["SubName"]):r for r in read_csv(RANKING)}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--plan",default=str(PLAN))
    ap.add_argument("--result",default=str(RESULT))
    a=ap.parse_args()
    plan=json.loads(Path(a.plan).read_text(encoding="utf-8"))
    result=json.loads(Path(a.result).read_text(encoding="utf-8"))
    active=json.loads(ACTIVE.read_text(encoding="utf-8"))

    if not (
        plan.get("promotion_allowed") is True
        and result.get("promotion_allowed") is True
        and result.get("pass") is True
        and len(result.get("results",[]))==8
        and all(x.get("pass") for x in result.get("results",[]))
    ):
        raise SystemExit("combined successor runtime is not promotion-eligible")

    replacements=plan.get("replacements",[])
    if not replacements:
        raise SystemExit("no successor replacements selected")

    rows=read_csv(BASE_CSV)
    ranks=ranking_map()
    removed=[]
    for rep in replacements:
        matches=[r for r in rows if r["SourceWorkshopId"]==rep["replaces_workshop_id"] and r["Submarine"]==rep["replaces_submarine"]]
        if len(matches)!=1:
            raise SystemExit(f"expected one incumbent for {rep}: {matches}")
        old=matches[0];rows.remove(old);removed.append(old)
        rank=ranks[(rep["workshop_id"],rep["submarine"])]
        rows.append({
            "FleetRole":rep["role"],
            "Submarine":rep["submarine"],
            "DeploymentPackageKind":"LOCAL_GENERATED_FROM_WORKSHOP",
            "DeploymentPackageName":rep["local_package"],
            "SourceWorkshopId":rep["workshop_id"],
            "GameVersion":rank.get("GameVersion","1.15.34.1"),
            "Localization":"PASS_GENERATED_CN_ZERO_LITERAL_ENGLISH",
            "CarrierIntegrity":"NOT_APPLICABLE",
            "PerformanceRisk":rank.get("PerformanceRisk",""),
            "MainSelectionScore":rank.get("MainSelectionScore",""),
            "EA_TSM_SelectedRound":"PASS",
            "FullV4_SelectedRound":"PASS",
            "VisibleEnglishAfterDeployment":"0",
            "Notes":f"Successor promoted after individual coexistence gate plus combined exact 8-vessel full-V4 + DTV-N runtime PASS; generated from Workshop {rep['workshop_id']} via {rep['recipe']}.",
        })

    counts=Counter(r["FleetRole"] for r in rows)
    if len(rows)!=8 or counts!=Counter({"ATTACK":2,"BATTLESHIP":2,"CARRIER":2,"SUPPORT":2}):
        raise SystemExit(f"invalid promoted roster shape: {len(rows)} {counts}")
    passed={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in result["results"] if x.get("pass")}
    expected={(r["SourceWorkshopId"],r["Submarine"]) for r in rows}
    if passed!=expected:
        raise SystemExit(json.dumps({"missing":sorted(expected-passed),"unexpected":sorted(passed-expected)},ensure_ascii=False))

    # Build the accepted profile by replacing the exact incumbent Workshop entries in-place.
    tree=ET.parse(BASE_PROFILE);root=tree.getroot()
    root.set("name","QYZ Fleet Runtime Accepted Successor V1")
    by_id={r["replaces_workshop_id"]:r for r in replacements}
    seen=set()
    for idx,e in enumerate(list(root)):
        if e.tag!="Workshop":continue
        wid=e.attrib.get("id","")
        if wid not in by_id:continue
        rep=by_id[wid]
        root.remove(e)
        root.insert(idx,ET.Element("Local",{"name":rep["local_package"]}))
        seen.add(wid)
    if seen!=set(by_id):
        raise SystemExit(f"profile replacements missing: expected {set(by_id)}, saw {seen}")
    ET.indent(tree,space="  ")
    PROFILE_OUT.parent.mkdir(parents=True,exist_ok=True)
    tree.write(PROFILE_OUT,encoding="utf-8",xml_declaration=True)

    # No source Workshop root may remain active for a generated successor.
    rr=ET.parse(PROFILE_OUT).getroot()
    active_ids={e.attrib.get("id") for e in rr if e.tag=="Workshop"}
    active_locals={e.attrib.get("name") for e in rr if e.tag=="Local"}
    for rep in replacements:
        if rep["workshop_id"] in active_ids:
            raise SystemExit(f"source Workshop unexpectedly active: {rep['workshop_id']}")
        if rep["local_package"] not in active_locals:
            raise SystemExit(f"generated local missing from promoted profile: {rep['local_package']}")

    OUT.mkdir(parents=True,exist_ok=True)
    rows.sort(key=lambda r:(ROLES.index(r["FleetRole"]),r["Submarine"]))
    fields=list(rows[0])
    with (OUT/"FLEET_ACCEPTED_SUCCESSOR_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

    status={
        "schema":"fleet-accepted-successor-v1",
        "status":"FULL_V4_8SHIP_SUCCESSOR_ACCEPTED",
        "deployable_ship_count":8,
        "role_counts":dict(counts),
        "profile":str(PROFILE_OUT),
        "profile_sha256":hashlib.sha256(PROFILE_OUT.read_bytes()).hexdigest(),
        "combined_runtime_result":str(Path(a.result)),
        "combined_tested_commit":result.get("tested_commit",""),
        "replacements":replacements,
        "removed_incumbents":[{"role":r["FleetRole"],"submarine":r["Submarine"],"source_workshop_id":r["SourceWorkshopId"]} for r in removed],
        "roster":[{"role":r["FleetRole"],"submarine":r["Submarine"],"package_kind":r["DeploymentPackageKind"],"source_workshop_id":r["SourceWorkshopId"]} for r in rows],
        "rollback_profile":active.get("profile",""),
        "rollback_runtime_evidence":active.get("runtime_evidence",""),
    }
    (OUT/"STATUS.json").write_text(json.dumps(status,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

    md=[
        "# Accepted successor fleet V1","",
        "Gate: selected successor combination passed an exact eight-vessel full-V4 + DTV-N runtime after individual full-V4 coexistence gates.","",
        "| Role | Submarine | Package | Source | CN | Perf |",
        "|---|---|---|---:|---|---|",
    ]
    for r in rows:
        md.append(f"| {r['FleetRole']} | {r['Submarine']} | {r['DeploymentPackageName']} | {r['SourceWorkshopId']} | {r['Localization']} | {r['PerformanceRisk']} |")
    (OUT/"FLEET_ACCEPTED_SUCCESSOR_V1.md").write_text("\n".join(md)+"\n",encoding="utf-8")

    new_active={
        "schema":"fleet-active-index-v1",
        "status":"ACCEPTED",
        "source":"SUCCESSOR_8SHIP_V1",
        "deployable_ship_count":8,
        "role_counts":dict(counts),
        "profile":str(PROFILE_OUT),
        "profile_sha256":status["profile_sha256"],
        "runtime_evidence":str(Path(a.result)),
        "previous_active_source":active.get("source",""),
        "previous_active_profile":active.get("profile",""),
        "previous_runtime_evidence":active.get("runtime_evidence",""),
        "dtvn_child_craft_runtime_evidence":active.get("dtvn_child_craft_runtime_evidence",""),
        "dtvn_source_workshop_id":active.get("dtvn_source_workshop_id","3851090051"),
        "dtvn_local_package":active.get("dtvn_local_package","QYZ DTV-N CN Local"),
        "dtvn_build_script":active.get("dtvn_build_script","scripts/fleet_build_dtvn_cn_package.py"),
        "successor_replacements":replacements,
        "extension_state":"SUCCESSOR_COMBO_ACCEPTED",
        "generated_local_registry":"projects/latest_unrestricted_cn_2026-12-07/fleet/GENERATED_LOCAL_PACKAGES_V1.json",
        "windows_apply_script":"scripts/apply_active_fleet_windows.ps1",
        "deployment_rule":"Generated fleet Local packages must be freshly reconstructed from downloaded Workshop sources and pass install-time validation; source Workshop roots are materialization inputs, not automatically active packages.",
        "deployment_requirements":"projects/latest_unrestricted_cn_2026-12-07/fleet/ACTIVE_DEPLOYMENT_REQUIREMENTS_V1.json",
    }
    ACTIVE.write_text(json.dumps(new_active,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

    # Keep generated-local registry state consistent with the active index in the same promotion transaction.
    registry=json.loads(GENERATED_REGISTRY.read_text(encoding="utf-8"))
    promoted_names={r["local_package"] for r in replacements}
    active_local_names={e.attrib.get("name","") for e in rr if e.tag=="Local"}
    for name,rec in registry.get("packages",{}).items():
        if name in promoted_names:
            rec["state"]="ACTIVE_SUCCESSOR"
            rec.setdefault("validation",{})["combined_full_v4_runtime"]=str(Path(a.result))
        elif name=="QYZ DTV-N CN Local" and name in active_local_names:
            rec["state"]="ACTIVE"
        elif name in {"QYZ Red Morning T CN Local","QYZ Leo Isolated Local","QYZ Taurus CN Local"}:
            rec["state"]="SUCCESSOR_FALLBACK_NOT_ACTIVE"
    GENERATED_REGISTRY.write_text(json.dumps(registry,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

    req_script=Path("scripts/fleet_build_deployment_requirements.py")
    if not req_script.exists():
        raise SystemExit(f"deployment requirements generator missing: {req_script}")
    subprocess.run([sys.executable,str(req_script)],check=True)

    print(json.dumps({"status":status,"active":new_active,"generated_registry_states":{
        k:v.get("state","") for k,v in registry.get("packages",{}).items()
    }},ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
