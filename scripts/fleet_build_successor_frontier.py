#!/usr/bin/env python3
"""Build a ranked successor queue against the current accepted fleet.

Keep only real Player-vessel candidates. The primary action closes the highest-risk
structural/runtime blocker; SecondaryAction records any remaining visible-text work.
"""
from __future__ import annotations
import argparse,csv,json
from collections import defaultdict
from pathlib import Path

ROLES=("BATTLESHIP","CARRIER","ATTACK","SUPPORT")

def read(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def num(r,k):
    try:return float(r.get(k) or 0)
    except:return 0.0

def action(r):
    b=r.get("FinalBucket","")
    elig=r.get("MainEligibilityGate","")
    lang=r.get("LocalizationGate","")
    env=r.get("FleetEnvironment","")
    if b=="HOLD_DANGLING_LINKED_CRAFT":
        return "RESOLVE_LINKED_CRAFT"
    if b=="HOLD_RUNTIME_KNOWN_BUG":
        return "REPAIR_AND_RUNTIME_RETEST"
    if b=="HOLD_MILITARY_CONFLICT":
        return "MILITARY_ROUTE_ISOLATION"
    if elig=="OPTIONAL_CROSS_ROUTE_MEGA_ROOT":
        return "ISOLATE_EMBEDDED_VESSEL_OR_PROFILE"
    if env=="EK_REMASTERED" or b in {"HOLD_EK_RUNTIME","HOLD_EK_VERSION"}:
        return "EK_ISOLATED_RUNTIME"
    if b=="HOLD_VERSION":
        return "CURRENT_CLIENT_RUNTIME_COMPAT"
    if elig=="OPTIONAL_SMALL_CREW":
        return "SMALL_CREW_OPTIONAL_RUNTIME"
    if b=="HOLD_LOCALIZATION_REVIEW" or lang=="HOLD_VISIBLE_ENGLISH_REVIEW":
        return "TRANSLATE_VISIBLE_UI"
    if r.get("PerformanceRisk","") in {"HIGH","EXTREME"}:
        return "PERFORMANCE_RUNTIME"
    if b=="OPTIONAL":
        return "SELECTED_VESSEL_RUNTIME"
    return "EVIDENCE_REVIEW"

def secondary_action(r):
    primary=action(r)
    b=r.get("FinalBucket","")
    lang=r.get("LocalizationGate","")
    env=r.get("FleetEnvironment","")
    elig=r.get("MainEligibilityGate","")
    tasks=[]
    if primary!="EK_ISOLATED_RUNTIME" and (env=="EK_REMASTERED" or b in {"HOLD_EK_RUNTIME","HOLD_EK_VERSION"}):
        tasks.append("EK_ISOLATED_RUNTIME")
    if primary!="TRANSLATE_VISIBLE_UI" and (b=="HOLD_LOCALIZATION_REVIEW" or lang=="HOLD_VISIBLE_ENGLISH_REVIEW"):
        tasks.append("TRANSLATE_VISIBLE_UI")
    if primary!="CURRENT_CLIENT_RUNTIME_COMPAT" and r.get("VersionCompat","")=="OLDER_LINE":
        tasks.append("CURRENT_CLIENT_RUNTIME_COMPAT")
    return " + ".join(tasks)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--ranking",required=True)
    ap.add_argument("--main",required=True)
    ap.add_argument("--out-dir",required=True)
    ap.add_argument("--per-role",type=int,default=15)
    a=ap.parse_args()
    rows=read(a.ranking);main_rows=read(a.main);out=Path(a.out_dir);out.mkdir(parents=True,exist_ok=True)

    main_by_role=defaultdict(list)
    for r in main_rows:
        if r.get("FinalBucket")=="MAIN":
            main_by_role[r.get("FleetRoleV2","")].append(r)
    floor={role:min((num(r,"MainSelectionScore") for r in arr),default=0.0) for role,arr in main_by_role.items()}

    candidates=[]
    seen=set()
    for r in rows:
        role=r.get("FleetRoleV2","")
        if role not in ROLES or r.get("FinalBucket") in {"MAIN","MAIN_BASELINE","HOLD_NON_FLEET_SEMANTIC"}:
            continue
        if r.get("MainEligibilityGate")=="HOLD_NON_VESSEL_SEMANTIC":
            continue
        if r.get("Classification") not in {"PLAYER_CANDIDATE","PLAYER"}:
            continue
        key=(r.get("WorkshopId",""),r.get("VesselFamilyKey","") or r.get("SubName",""))
        if key in seen: continue
        seen.add(key)
        score=num(r,"MainSelectionScore")
        current_floor=floor.get(role,0.0)
        ratio=(score/current_floor) if current_floor>0 else 0.0
        bucket=r.get("FinalBucket","")
        actionable=bucket in {
            "HOLD_DANGLING_LINKED_CRAFT","HOLD_LOCALIZATION_REVIEW","HOLD_RUNTIME_KNOWN_BUG","HOLD_EK_RUNTIME",
            "HOLD_EK_VERSION","HOLD_MILITARY_CONFLICT"
        } or r.get("MainEligibilityGate")=="OPTIONAL_CROSS_ROUTE_MEGA_ROOT"
        if ratio < 0.72 and not actionable:
            continue
        rec=dict(r)
        rec["CurrentRoleMainFloor"]=round(current_floor,2)
        rec["ScoreVsRoleMainFloor"]=round(score-current_floor,2)
        rec["ScoreRatioToRoleMainFloor"]=round(ratio,4)
        rec["SuccessorAction"]=action(r)
        rec["SecondaryAction"]=secondary_action(r)
        candidates.append(rec)

    priority={
        "RESOLVE_LINKED_CRAFT":0,
        "REPAIR_AND_RUNTIME_RETEST":1,
        "EK_ISOLATED_RUNTIME":2,
        "MILITARY_ROUTE_ISOLATION":3,
        "CURRENT_CLIENT_RUNTIME_COMPAT":4,
        "ISOLATE_EMBEDDED_VESSEL_OR_PROFILE":5,
        "SMALL_CREW_OPTIONAL_RUNTIME":6,
        "TRANSLATE_VISIBLE_UI":7,
        "SELECTED_VESSEL_RUNTIME":8,
        "PERFORMANCE_RUNTIME":9,
        "EVIDENCE_REVIEW":10,
    }
    byrole=defaultdict(list)
    for r in candidates: byrole[r["FleetRoleV2"]].append(r)
    chosen=[]
    for role in ROLES:
        arr=byrole[role]
        arr.sort(key=lambda r:(-float(r["ScoreRatioToRoleMainFloor"]),priority.get(r["SuccessorAction"],99),-num(r,"MainSelectionScore")))
        chosen.extend(arr[:a.per_role])
    chosen.sort(key=lambda r:(ROLES.index(r["FleetRoleV2"]),-float(r["ScoreRatioToRoleMainFloor"]),priority.get(r["SuccessorAction"],99)))

    fields=[
        "FleetRoleV2","WorkshopId","PackageName","SubName","FinalBucket","FinalBucketReason",
        "Classification","TypeRaw","MainEligibilityGate","LocalizationGate","FleetEnvironment","VersionCompat","PerformanceRisk",
        "MainSelectionScore","CurrentRoleMainFloor","ScoreVsRoleMainFloor","ScoreRatioToRoleMainFloor",
        "SuccessorAction","SecondaryAction","ExternalOverrideReason","SteamRequiredWorkshopIds","SteamRequiredTitles",
        "VisibleTextSamples","GameVersion","CrewMin","CrewMax","TurretCount","LargeTurretCount",
        "LinkedCraftCountV2","FleetVesselEvidenceScore"
    ]
    with (out/"FLEET_SUCCESSOR_FRONTIER_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(chosen)

    md=["# Fleet successor frontier V1","",
        "This queue is rebased on the accepted active roster. It excludes non-vessel payloads and keeps primary and secondary blockers separate.",""]
    for role in ROLES:
        md += [f"## {role}","",
               "| Workshop | Submarine | Score | vs role floor | Bucket | Primary action | Secondary | Perf |",
               "|---:|---|---:|---:|---|---|---|---|"]
        for r in [x for x in chosen if x["FleetRoleV2"]==role]:
            md.append(f"| {r['WorkshopId']} | {r['SubName'].replace('|','/')} | {r.get('MainSelectionScore','')} | {r['ScoreVsRoleMainFloor']} | {r.get('FinalBucket','')} | {r['SuccessorAction']} | {r['SecondaryAction']} | {r.get('PerformanceRisk','')} |")
        md.append("")
    status={
        "frontier_rows":len(chosen),
        "per_role":{role:sum(r["FleetRoleV2"]==role for r in chosen) for role in ROLES},
        "actions":{},
        "secondary_actions":{},
        "current_role_main_floor":floor,
        "excluded_non_vessel_rows":sum(
            1 for r in rows
            if r.get("FinalBucket")=="HOLD_NON_FLEET_SEMANTIC" or r.get("MainEligibilityGate")=="HOLD_NON_VESSEL_SEMANTIC"
        ),
    }
    for r in chosen:
        status["actions"][r["SuccessorAction"]]=status["actions"].get(r["SuccessorAction"],0)+1
        if r["SecondaryAction"]:
            status["secondary_actions"][r["SecondaryAction"]]=status["secondary_actions"].get(r["SecondaryAction"],0)+1
    (out/"FLEET_SUCCESSOR_STATUS_V1.json").write_text(json.dumps(status,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"FLEET_SUCCESSOR_FRONTIER_V1.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    print(json.dumps(status,ensure_ascii=False))

if __name__=="__main__":
    main()
