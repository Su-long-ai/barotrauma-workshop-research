#!/usr/bin/env python3
"""Hard validation for final super-fleet manifests."""
from __future__ import annotations
import argparse,csv,json
from collections import Counter,defaultdict
from pathlib import Path

TARGET_ROLES={"BATTLESHIP","CARRIER","ATTACK","SUPPORT"}
PASS_LANG={"PASS_CN_EVIDENCE","PASS_LOW_VISIBLE_TEXT"}
PASS_VERSION={"EXACT","CURRENT_LINE"}
PASS_ENV={"GENERIC","NEUTRAL_EA"}
BASELINE_ID="2852411866"

def read(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def n(r,k):
    try:return float(r.get(k) or 0)
    except:return 0.0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--final-dir",required=True)
    args=ap.parse_args()
    root=Path(args.final_dir)
    main_rows=read(root/"FLEET_DEFAULT_MAIN_V3.csv")
    ranking=read(root/"FLEET_STATIC_RANKING_V3.csv")
    optional=read(root/"FLEET_OPTIONAL_V3.csv")
    hold=read(root/"FLEET_HOLD_V3.csv")
    status=json.loads((root/"FLEET_MANIFEST_STATUS_V3.json").read_text(encoding="utf-8"))

    errors=[]
    role_counts=Counter(r.get("FleetRoleV2","") for r in main_rows)
    missing=TARGET_ROLES-set(role_counts)
    if missing:errors.append(f"missing MAIN roles: {sorted(missing)}")

    seen_by_role=defaultdict(set)
    seen_global=set()
    seen_fingerprints=set()
    seen_families=set()
    for r in main_rows:
        role=r.get("FleetRoleV2","")
        wid=r.get("WorkshopId","")
        bucket=r.get("FinalBucket","")
        if role not in TARGET_ROLES:
            errors.append(f"unexpected MAIN role {role}: {wid} {r.get('SubName','')}")
        if bucket not in {"MAIN","MAIN_BASELINE"}:
            errors.append(f"non-MAIN bucket in MAIN file: {wid} {bucket}")
        if wid in seen_by_role[role]:
            errors.append(f"duplicate Workshop root within role {role}: {wid}")
        seen_by_role[role].add(wid)
        if wid in seen_global and wid != BASELINE_ID:
            errors.append(f"duplicate Workshop root across MAIN roles: {wid}")
        seen_global.add(wid)
        fp=r.get("VesselFingerprint","")
        family=r.get("VesselFamilyKey","")
        if bucket!="MAIN_BASELINE" and fp and fp in seen_fingerprints:
            errors.append(f"duplicate MAIN vessel fingerprint: {wid} {r.get('SubName','')}")
        if bucket!="MAIN_BASELINE" and family and family in seen_families:
            errors.append(f"duplicate MAIN vessel family: {wid} family={family} {r.get('SubName','')}")
        if fp: seen_fingerprints.add(fp)
        if family: seen_families.add(family)
        if r.get("VersionCompat") not in PASS_VERSION:
            errors.append(f"MAIN not current 1.15 line: {wid} {r.get('VersionCompat')}")
        if r.get("FleetEnvironment") not in PASS_ENV:
            errors.append(f"MAIN military route conflict/non-default: {wid} {r.get('FleetEnvironment')}")
        if r.get("LocalizationGate") not in PASS_LANG:
            errors.append(f"MAIN language gate not passed: {wid} {r.get('LocalizationGate')}")
        if r.get("FleetRoleV2")=="CARRIER" and r.get("CarrierIntegrityGate")!="PASS":
            errors.append(f"MAIN carrier linked-craft integrity not passed: {wid} {r.get('SubName','')} {r.get('CarrierIntegrityGate')}")
        if bucket!="MAIN_BASELINE" and r.get("MainEligibilityGate")!="PASS":
            errors.append(f"MAIN eligibility gate not passed: {wid} {r.get('MainEligibilityGate')}")
        if r.get("VisibleEnglishUIGate")=="HOLD":
            errors.append(f"MAIN has explicit visible English UI: {wid} {r.get('VisibleTextSamples','')[:120]}")
        if n(r,"HullCount")==0 and n(r,"EngineCount")==0 and n(r,"CrewMax")==0:
            errors.append(f"MAIN has no vessel core: {wid} {r.get('SubName','')}")
        if n(r,"FleetVesselEvidenceScore") < 4:
            errors.append(f"MAIN lacks complete-vessel evidence: {wid} score={r.get('FleetVesselEvidenceScore')} {r.get('SubName','')}")
        if not r.get("FleetRoleReason"):
            errors.append(f"MAIN lacks role reason: {wid}")
        if not r.get("FinalBucketReason"):
            errors.append(f"MAIN lacks bucket reason: {wid}")

    baselines=[r for r in main_rows if r.get("WorkshopId")==BASELINE_ID and "关外" in r.get("SubName","")]
    if len(baselines)!=1:
        errors.append(f"expected exactly one Guanwai baseline in MAIN, got {len(baselines)}")
    elif baselines[0].get("FinalBucket")!="MAIN_BASELINE":
        errors.append("Guanwai baseline lacks MAIN_BASELINE bucket")

    for r in main_rows:
        if r.get("FleetRoleV2")=="CARRIER":
            reason=r.get("FleetRoleReason","")
            craft=int(n(r,"LinkedCraftCountV2"))
            if reason not in {"external_role_override","explicit_carrier_or_mothership_name"} and craft<3:
                errors.append(f"carrier lacks true carrier evidence: {r.get('WorkshopId')} craft={craft} reason={reason}")

    if status.get("default_main")!=len(main_rows):
        errors.append(f"status default_main={status.get('default_main')} != MAIN rows={len(main_rows)}")
    if status.get("optional")!=len(optional):
        errors.append(f"status optional={status.get('optional')} != OPTIONAL rows={len(optional)}")
    if status.get("hold")!=len(hold):
        errors.append(f"status hold={status.get('hold')} != HOLD rows={len(hold)}")

    report={
        "main_rows":len(main_rows),
        "role_counts":dict(role_counts),
        "ranking_rows":len(ranking),
        "optional_rows":len(optional),
        "hold_rows":len(hold),
        "guanwai_baseline_rows":len(baselines),
        "errors":errors,
        "pass":not errors,
    }
    (root/"FLEET_FINAL_VALIDATION_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
    if errors:
        raise SystemExit(1)

if __name__=="__main__":
    main()
