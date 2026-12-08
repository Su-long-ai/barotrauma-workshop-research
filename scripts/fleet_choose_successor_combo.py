#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path("projects/latest_unrestricted_cn_2026-12-07/fleet")
RANKING = ROOT / "final_complete/FLEET_STATIC_RANKING_V3.csv"
SUB_ROOT = ROOT / "substitution_full_v4_v1"

CANDIDATES = {
    "RED_MORNING_T": {
        "role": "BATTLESHIP",
        "workshop_id": "3844743799",
        "submarine": "红晨T级超重型潜艇",
        "local_package": "QYZ Red Morning T CN Local",
        "recipe": "projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/RED_MORNING_T_V1.json",
        "replaces_workshop_id": "3851110956",
        "replaces_submarine": "CRUX  欧若拉号  MK-X",
        "individual_test_replaces_workshop_id": "3116931023",
        "individual_test_replaces_submarine": "[LRSS] D-15歼星舰",
    },
    "LEO": {
        "role": "ATTACK",
        "workshop_id": "3724580862",
        "submarine": "狮子座~Leo",
        "local_package": "QYZ Leo Isolated Local",
        "recipe": "projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/LEO_ISOLATED_V1.json",
        "replaces_workshop_id": "2801643929",
        "replaces_submarine": "潜龙级-镇海",
    },
    "TAURUS": {
        "role": "ATTACK",
        "workshop_id": "3724580862",
        "submarine": "金牛座~Taurus",
        "local_package": "QYZ Taurus CN Local",
        "recipe": "projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/TAURUS_CN_V1.json",
        "replaces_workshop_id": "2801643929",
        "replaces_submarine": "潜龙级-镇海",
    },
}

def ranking_rows():
    with RANKING.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def score_map():
    out={}
    for r in ranking_rows():
        out[(r.get("WorkshopId",""),r.get("SubName",""))]=float(r.get("MainSelectionScore") or 0)
    return out

def load_result(variant):
    p=SUB_ROOT/variant/"RESULT.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default=str(ROOT/"successor_combo_v1/PLAN.json"))
    a=ap.parse_args()
    scores=score_map()
    evaluated={}
    passing=[]
    for variant,spec in CANDIDATES.items():
        res=load_result(variant)
        passed=bool(res and res.get("pass"))
        score=scores.get((spec["workshop_id"],spec["submarine"]),0.0)
        tested_replacement=(res or {}).get("substitution",{}).get("replaced",{})
        evaluated[variant]={
            **spec,
            "individual_full_v4_pass":passed,
            "individual_test_replacement":tested_replacement,
            "main_selection_score":score,
            "evidence":str(SUB_ROOT/variant/"RESULT.json"),
        }
        if passed:
            passing.append((variant,spec,score))

    replacements=[]
    battles=[x for x in passing if x[1]["role"]=="BATTLESHIP"]
    attacks=[x for x in passing if x[1]["role"]=="ATTACK"]
    if battles:
        variant,spec,score=max(battles,key=lambda x:x[2])
        replacements.append({"variant":variant,**spec,"main_selection_score":score})
    if attacks:
        variant,spec,score=max(attacks,key=lambda x:x[2])
        replacements.append({"variant":variant,**spec,"main_selection_score":score})

    plan={
        "schema":"fleet-successor-combo-plan-v1",
        "source_active_index":str(ROOT/"ACTIVE_FLEET_INDEX_V1.json"),
        "source_active_profile":"projects/latest_unrestricted_cn_2026-12-07/fleet/profiles/QYZ_FLEET_RUNTIME_ACCEPTED_PLUS_DTVN_V1.xml",
        "evaluated":evaluated,
        "replacements":replacements,
        "replacement_count":len(replacements),
        "requires_combined_full_v4_runtime":len(replacements)>0,
        "promotion_allowed":False,
        "note":"Individual full-V4 substitution PASS is a coexistence gate. Final replacements are chosen for global fleet diversity and must pass one combined exact 8-vessel full-V4 + DTV-N runtime before active-index promotion. Red Morning's individual gate may replace D-15, while the final combined target deliberately replaces CRUX to preserve D-15's unique mobility/logistics.",
    }
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(plan,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
