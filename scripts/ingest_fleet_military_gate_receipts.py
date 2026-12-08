#!/usr/bin/env python3
"""Ingest completed fleet+military gate receipts into GLOBAL_MOD_REGISTRY.csv.

Conservative rules:
- never promote from a missing/failed receipt;
- promote per vessel when a matrix is partially green;
- generated-local vessels require fresh generation validation;
- Haiyequ 8-drone sibling evidence does not automatically promote the currently
  selected six-drone sibling;
- G6 requires a real network connection receipt and a bound witness in every phase;
- this script only edits fleet/military rows and preserves unrelated columns.
"""
from __future__ import annotations
import argparse,csv,json,pathlib,sys
from typing import Any

ROOT=pathlib.Path(__file__).resolve().parents[1]

def load_json(path:pathlib.Path)->dict[str,Any]|None:
    if not path.exists():return None
    try:return json.loads(path.read_text(encoding="utf-8"))
    except Exception:return None

def append_evidence(row:dict[str,str],evidence:str)->None:
    xs=[x for x in row.get("Evidence","").split(";") if x]
    if evidence not in xs:xs.append(evidence)
    row["Evidence"]=";".join(xs)
    row["EvidenceImportState"]="CURRENT"

def main()->int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--registry",default="docs/governance/GLOBAL_MOD_REGISTRY.csv")
    ap.add_argument("--dry-run",action="store_true")
    a=ap.parse_args()
    reg=ROOT/a.registry
    rows=list(csv.DictReader(reg.open(encoding="utf-8-sig",newline="")))
    if not rows:raise SystemExit("empty registry")
    fields=list(rows[0].keys())
    bywid={r.get("WorkshopId",""):r for r in rows}
    changed:list[str]=[]

    # Workshop-active fleet: accept each independently.
    p=ROOT/"projects/fleet_military_2026-12-08/fleet_workshop_g5_g7_v1/RESULT.json"
    j=load_json(p)
    mapping={"BASTION":"3850067179","HAIYEQU":"3330701878","SINGULARITY":"2911269447","SEA_SHARK":"3744659028"}
    if isinstance(j,dict):
        for s in j.get("ships",[]):
            wid=mapping.get(s.get("key"));r=bywid.get(wid or "")
            if not r:continue
            if s.get("g5_pass") is True:r["G5_Campaign"]="PASS_PROFILE";changed.append(f"{wid}:G5")
            if s.get("g7_pass") is True:r["G7_Lifecycle"]="PASS_PROFILE";changed.append(f"{wid}:G7")
            if s.get("g5_pass") is True or s.get("g7_pass") is True:
                append_evidence(r,"integration/fleet-military-continuation-2026-12-08:projects/fleet_military_2026-12-08/fleet_workshop_g5_g7_v1/RESULT.json")

    # Generated-local fleet: source bytes may be downloaded but cannot be enabled.
    p=ROOT/"projects/fleet_military_2026-12-08/fleet_generated_g5_g7_v1/FINAL_RESULT.json"
    j=load_json(p)
    mapping={"TAURUS":"3724580862","RED_MORNING_T":"3844743799","DTVN":"3851090051"}
    if isinstance(j,dict) and j.get("generated_validation",{}).get("pass") is True:
        for s in j.get("gate_matrix",{}).get("ships",[]):
            wid=mapping.get(s.get("key"));r=bywid.get(wid or "")
            if not r:continue
            if s.get("g5_pass") is True:r["G5_Campaign"]="PASS_PROFILE";changed.append(f"{wid}:G5-generated")
            if s.get("g7_pass") is True:r["G7_Lifecycle"]="PASS_PROFILE";changed.append(f"{wid}:G7-generated")
            if s.get("g5_pass") is True or s.get("g7_pass") is True:
                append_evidence(r,"integration/fleet-military-continuation-2026-12-08:projects/fleet_military_2026-12-08/fleet_generated_g5_g7_v1/FINAL_RESULT.json")
                r["Blocker"]="Fresh generated-local package is validated with source Workshop disabled. Remaining G6/final-composition/client-scoped handling gates are not waived."

    # Same-package eight-drone Haiyequ repair candidate: evidence only.
    p=ROOT/"projects/fleet_military_2026-12-08/haiyequ_8drone_g5_g7_v1/RESULT.json"
    j=load_json(p)
    if isinstance(j,dict) and j.get("pass") is True and "3330701878" in bywid:
        r=bywid["3330701878"]
        append_evidence(r,"integration/fleet-military-continuation-2026-12-08:projects/fleet_military_2026-12-08/haiyequ_8drone_g5_g7_v1/RESULT.json")
        r["Blocker"]="Current active 海夜曲级洋誓歌号 is a verified six-drone carrier, not eight. Same-Workshop sibling 海夜曲护航型无人机母舰 has exact 8/8 G4 plus its own G5/G7 PASS and remains the preferred repair candidate pending G6/final composition/client command-GUI handling."
        changed.append("3330701878:8drone-repair-evidence")

    # Expanded FFE/Tide G8.
    p=ROOT/"projects/fleet_military_2026-12-08/expanded_g8_v1/RESULT.json"
    j=load_json(p)
    if isinstance(j,dict) and j.get("pass") is True and j.get("test_harness_packages_present") is False:
        for wid,label in [("2976013863","FFE"),("3516482057","Tidebreaker")]:
            r=bywid.get(wid)
            if not r:continue
            r["G8_FinalComposition"]="PASS_PROFILE"
            append_evidence(r,"integration/fleet-military-continuation-2026-12-08:projects/fleet_military_2026-12-08/expanded_g8_v1/RESULT.json")
            r["Blocker"]=f"{label} has exact expanded D-15 G3/G5/G7/G8 server evidence. G6 station transition and client-scoped balance/ergonomics remain."
            changed.append(f"{wid}:G8-expanded")

    # Test-free 8-fleet + expanded military FULL G8.
    p=ROOT/"projects/fleet_military_2026-12-08/full_final_g8_v1/RESULT.json"
    j=load_json(p)
    if isinstance(j,dict):
        strict=bool(
            j.get("pass") is True and
            j.get("test_harness_packages_present") is False and
            j.get("deployment_rule",{}).get("pass") is True and
            j.get("generated_validation",{}).get("pass") is True and
            j.get("content",{}).get("pass") is True and
            j.get("lifecycle",{}).get("pass") is True
        )
        if strict:
            members=[
                "3850067179","3724580862","3116931023","3844743799",
                "3851090051","3330701878","2911269447","3744659028",
                "2764968387","3341377109","2964069479","2895083880",
                "3732248096","2976013863","3516482057"
            ]
            evidence="integration/fleet-military-continuation-2026-12-08:projects/fleet_military_2026-12-08/full_final_g8_v1/RESULT.json"
            for wid in members:
                r=bywid.get(wid)
                if not r:continue
                r["G8_FinalComposition"]="PASS_PROFILE"
                append_evidence(r,evidence)
                if wid == "3330701878":
                    r["Blocker"]="Same-Workshop eight-drone 海夜曲护航型无人机母舰 has exact 8/8 G4, G5/G7 and FULL G8 package-composition PASS. Current six-drone sibling remains separately accepted; mandatory G6 and Windows client command/GUI handling remain."
                elif r.get("PrimaryRoute") == "fleet":
                    remaining=[]
                    if r.get("G5_Campaign") not in {"PASS_EXACT","PASS_PROFILE"}:remaining.append("G5")
                    if r.get("G6_StationTransition") not in {"PASS_EXACT","PASS_PROFILE"}:remaining.append("G6")
                    if r.get("G7_Lifecycle") not in {"PASS_EXACT","PASS_PROFILE"}:remaining.append("G7")
                    if r.get("ClientGate") not in {"PASS_EXACT","PASS_PROFILE","NOT_REQUIRED"}:remaining.append("client")
                    r["Blocker"]="FULL G8 exact composition is proven. Remaining gates: "+(", ".join(remaining) if remaining else "none in this registry scope")+"."
                elif r.get("PrimaryRoute") == "military":
                    r["Blocker"]="G3 content/economy evidence, G5 campaign persistence, G7 lifecycle and FULL G8 exact composition are proven for the current route. Mandatory G6 station transition and applicable client-scoped acceptance remain."
                changed.append(f"{wid}:G8-FULL")

    # Clean EK optional hardening: representative content, campaign persistence and
    # repeated lifecycle are independently proven without conflating this optional
    # stack with DDA or with final-composition G8.
    p=ROOT/"projects/fleet_military_2026-12-08/ek_optional_d15_v1/RESULT.json"
    j=load_json(p)
    if isinstance(j,dict):
        ek_ids={"2995424153","3000949045","3008781099","3012187347"}
        observed=set(j.get("ek_package_ids",[]))
        strict=bool(
            j.get("pass") is True and j.get("representative_content_pass") is True and
            j.get("save_identity_pass") is True and j.get("g3",{}).get("pass") is True and
            j.get("g5_create",{}).get("pass") is True and
            j.get("g5_reload",{}).get("pass") is True and
            j.get("g7",{}).get("pass") is True and ek_ids.issubset(observed)
        )
        if strict:
            evidence="integration/fleet-military-continuation-2026-12-08:projects/fleet_military_2026-12-08/ek_optional_d15_v1/RESULT.json"
            for wid in sorted(ek_ids):
                r=bywid.get(wid)
                if not r:continue
                r["G3_Content"]="PASS_PROFILE"
                r["G5_Campaign"]="PASS_PROFILE"
                r["G7_Lifecycle"]="PASS_PROFILE"
                append_evidence(r,evidence)
                r["Blocker"]="Clean EK optional D15 profile proves representative content, campaign save/reload and repeated lifecycle with no injected diagnostic C# package. Mandatory G6, exact optional-stack G8 and applicable client physical/visual fit remain."
                changed.append(f"{wid}:EK-CLEAN-G3-G5-G7")

    # DDA + EK hardening: representative content, manufacturing/economy, campaign persistence,
    # lifecycle and exact composition must all be green before any promotion.
    p=ROOT/"projects/fleet_military_2026-12-08/dda_ek_hardening_v1/RESULT.json"
    j=load_json(p)
    if isinstance(j,dict):
        target_ids={"3159849099","3847821021","2995424153","3000949045","3008781099","3012187347"}
        strict=bool(
            j.get("pass") is True and j.get("g3_pass") is True and
            j.get("g3_spawn_pass") is True and j.get("g3_economy_fit_pass") is True and
            j.get("g5_pass") is True and j.get("g7_pass") is True and j.get("g8_pass") is True and
            target_ids.issubset(set(j.get("target_workshops",[]))) and
            j.get("test_harness_packages_present") is False
        )
        if strict:
            evidence="integration/fleet-military-continuation-2026-12-08:projects/fleet_military_2026-12-08/dda_ek_hardening_v1/RESULT.json"
            for wid in sorted(target_ids):
                r=bywid.get(wid)
                if not r:continue
                r["G3_Content"]="PASS_PROFILE"
                r["G5_Campaign"]="PASS_PROFILE"
                r["G7_Lifecycle"]="PASS_PROFILE"
                r["G8_FinalComposition"]="PASS_PROFILE"
                append_evidence(r,evidence)
                if wid == "3159849099":
                    r["Blocker"]="DDA representative content plus fabrication/economy fit, campaign save/reload, lifecycle and exact D15+military composition are proven. DDA behavior G4, mandatory G6 station transition, localization route reevaluation and Windows client gameplay remain."
                else:
                    r["Blocker"]="Representative content plus fabrication/economy fit, campaign save/reload, lifecycle and exact D15+military composition are proven. Mandatory G6 station transition and applicable client-scoped acceptance remain."
                changed.append(f"{wid}:DDA-EK-G3-G5-G7-G8")

    # Network-backed D15+MAIN G6.
    p=ROOT/"projects/fleet_military_2026-12-08/g6_network_v4/RESULT.json"
    j=load_json(p)
    if isinstance(j,dict):
        con=j.get("network_connection_receipts")
        wit=j.get("network_witness_bound_each_phase")
        strict=bool(j.get("pass") is True and isinstance(con,list) and con and isinstance(wit,list) and wit and all(wit))
        if strict:
            for wid in ["3116931023","2764968387","3341377109","2964069479","2895083880","3732248096"]:
                r=bywid.get(wid)
                if not r:continue
                r["G6_StationTransition"]="PASS_PROFILE"
                append_evidence(r,"integration/fleet-military-continuation-2026-12-08:projects/fleet_military_2026-12-08/g6_network_v4/RESULT.json")
                changed.append(f"{wid}:G6")

    print(json.dumps({"changes":changed,"count":len(changed)},ensure_ascii=False,indent=2))
    if a.dry_run:return 0
    tmp=reg.with_suffix(reg.suffix+".tmp")
    with tmp.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n")
        w.writeheader();w.writerows(rows)
    tmp.replace(reg)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
