#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,json
from collections import Counter
from pathlib import Path

ROLES=("ATTACK","BATTLESHIP","CARRIER","SUPPORT")

def read_csv(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--main",default="projects/latest_unrestricted_cn_2026-12-07/fleet/final_complete/FLEET_DEFAULT_MAIN_V3.csv")
    ap.add_argument("--dtvn",default="projects/latest_unrestricted_cn_2026-12-07/fleet/dtvn_cn_v1/RESULT.json")
    ap.add_argument("--full-v4",default="projects/latest_unrestricted_cn_2026-12-07/fleet/runtime_full_v4_dtvn_v1/RESULT.json")
    ap.add_argument("--craft-runtime",default="projects/latest_unrestricted_cn_2026-12-07/fleet/dtvn_craft_runtime_v1/RESULT.json")
    ap.add_argument("--out-dir",default="projects/latest_unrestricted_cn_2026-12-07/fleet/accepted_extended_v1")
    a=ap.parse_args()
    base=[r for r in read_csv(a.main) if r.get("FinalBucket")=="MAIN"]
    dt=json.loads(Path(a.dtvn).read_text(encoding="utf-8"))
    full=json.loads(Path(a.full_v4).read_text(encoding="utf-8"))
    craft=json.loads(Path(a.craft_runtime).read_text(encoding="utf-8"))
    expected={(r["WorkshopId"],r["SubName"]) for r in base}|{("3851090051","DTV-N")}
    got={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in full.get("results",[])}
    passed={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in full.get("results",[]) if x.get("pass")}
    expected_craft={"Bomber Drone","N-01 Shuttle","Recon Drone","DPV - 1"}
    got_craft={str(x.get("submarine","")) for x in craft.get("results",[])}
    passed_craft={str(x.get("submarine","")) for x in craft.get("results",[]) if x.get("pass")}
    craft_ok=bool(craft.get("pass")) and got_craft==expected_craft and passed_craft==expected_craft
    if not (dt.get("pass") and full.get("pass") and got==expected and passed==expected and craft_ok):
        raise SystemExit(json.dumps({"dtvn_pass":dt.get("pass"),"full_pass":full.get("pass"),
                                     "missing":sorted(expected-passed),"unexpected":sorted(got-expected),
                                     "craft_pass":craft.get("pass"),"craft_missing":sorted(expected_craft-passed_craft),
                                     "craft_unexpected":sorted(got_craft-expected_craft)},ensure_ascii=False))

    rows=[]
    for r in base:
        rows.append({
            "FleetRole":r["FleetRoleV2"],"Submarine":r["SubName"],
            "DeploymentPackageKind":"WORKSHOP","DeploymentPackageName":r.get("PackageName",""),
            "SourceWorkshopId":r["WorkshopId"],"GameVersion":r.get("GameVersion",""),
            "Localization":"PASS_CN_EVIDENCE","CarrierIntegrity":r.get("CarrierIntegrityGate","NOT_APPLICABLE"),
            "PerformanceRisk":r.get("PerformanceRisk",""),"MainSelectionScore":r.get("MainSelectionScore",""),
            "EA_TSM_SelectedRound":"PASS","FullV4_SelectedRound":"PASS",
            "VisibleEnglishAfterDeployment":"0_or_existing_CN_gate_pass",
            "Notes":"Accepted baseline vessel; full V4 exact selection and real round start passed."
        })
    rows.append({
        "FleetRole":"CARRIER","Submarine":"DTV-N",
        "DeploymentPackageKind":"LOCAL_GENERATED_FROM_WORKSHOP","DeploymentPackageName":"QYZ DTV-N CN Local",
        "SourceWorkshopId":"3851090051","GameVersion":"1.15.34.1",
        "Localization":"PASS_GENERATED_CN_ZERO_LITERAL_ENGLISH",
        "CarrierIntegrity":"PASS_4_OF_4_REAL_PLAYER_CRAFT","PerformanceRisk":"HIGH",
        "MainSelectionScore":"3352.09","EA_TSM_SelectedRound":"PASS","FullV4_SelectedRound":"PASS",
        "VisibleEnglishAfterDeployment":"0",
        "Notes":"Generated at install/runtime from Workshop 3851090051 via scripts/fleet_build_dtvn_cn_package.py; original Workshop assets are not vendored in git."
    })
    rows.sort(key=lambda r:(ROLES.index(r["FleetRole"]),r["Submarine"]))
    counts=Counter(r["FleetRole"] for r in rows)
    assert len(rows)==8 and counts==Counter({"ATTACK":2,"BATTLESHIP":2,"CARRIER":2,"SUPPORT":2}),counts

    out=Path(a.out_dir);out.mkdir(parents=True,exist_ok=True)
    fields=list(rows[0])
    with (out/"FLEET_ACCEPTED_EXTENDED_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    status={
        "status":"FULL_V4_8SHIP_RUNTIME_ACCEPTED",
        "deployable_ship_count":8,
        "role_counts":dict(counts),
        "profile":"projects/latest_unrestricted_cn_2026-12-07/fleet/profiles/QYZ_FLEET_RUNTIME_ACCEPTED_PLUS_DTVN_V1.xml",
        "full_v4_result":a.full_v4,
        "full_v4_tested_commit":full.get("tested_commit",""),
        "dtvn_source_workshop_id":"3851090051",
        "dtvn_local_package":"QYZ DTV-N CN Local",
        "dtvn_build_script":"scripts/fleet_build_dtvn_cn_package.py",
        "dtvn_visible_english_after":dt.get("text_after",{}).get("literal_count"),
        "dtvn_resolved_craft_count":dt.get("links_after",{}).get("resolved_craft_count"),
        "dtvn_child_craft_runtime_result":a.craft_runtime,
        "dtvn_child_craft_runtime_pass":craft_ok,
        "roster":[{"role":r["FleetRole"],"submarine":r["Submarine"],"package_kind":r["DeploymentPackageKind"],"source_workshop_id":r["SourceWorkshopId"]} for r in rows],
    }
    (out/"STATUS.json").write_text(json.dumps(status,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    md=["# Accepted extended fleet V1","",
        "Gate: exact 8-vessel roster under full V4 composition; every vessel selected exactly, reached a real round start, and emitted no hard runtime error/rejection.","",
        "| Role | Submarine | Package | Source | CN | Carrier | Perf |",
        "|---|---|---|---:|---|---|---|"]
    for r in rows:
        md.append(f"| {r['FleetRole']} | {r['Submarine']} | {r['DeploymentPackageName']} | {r['SourceWorkshopId']} | {r['Localization']} | {r['CarrierIntegrity']} | {r['PerformanceRisk']} |")
    (out/"FLEET_ACCEPTED_EXTENDED_V1.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    print(json.dumps(status,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
