#!/usr/bin/env python3
"""Normalize existing military G3 receipts into a durable progression/economy gate.

No Workshop rescan is performed here. The script intentionally reuses the
already-proven current 1.15.34.1 runtime receipts and fails closed if their
package surfaces or manufacturing invariants drift.
"""
from __future__ import annotations
import argparse,json,pathlib,sys

ROOT=pathlib.Path(__file__).resolve().parents[1]
MAIN=ROOT/"projects/fleet_military_2026-12-08/g3_economy_fit_v2/RESULT.json"
EXPANDED=ROOT/"projects/fleet_military_2026-12-08/g3_expanded_ffe_tide_v1/RESULT.json"
OUT=ROOT/"projects/fleet_military_2026-12-08/equipment_progression_v1/RESULT.json"

ROLES={
 "EA":{"band":"BASELINE","scope":"handheld_arsenal_ammunition_baseline_economy"},
 "SAFS":{"band":"SPECIALIST","scope":"powered_armor_exosuit_repairable_protection"},
 "AA":{"band":"SPECIALIST","scope":"replaceable_destructible_armor_durability"},
 "GUNNERY":{"band":"SHIP_GUNNERY","scope":"submarine_turret_heavy_gunnery"},
 "AMMOSTORAGE":{"band":"LOGISTICS","scope":"ammo_storage_racks_no_independent_vendor_economy"},
 "FFE":{"band":"NATIVE_EXTENSION","scope":"EA_native_extension_deeper_progression"},
 "TIDE":{"band":"HIGH_END_OPTIONAL","scope":"additional_high_end_arsenal_progression"}
}
ALTERNATIVES={
 "DDA":{"band":"ALTERNATIVE_SYSTEM","policy":"keep isolated until broad override/world/economy ownership policy and client gate close"},
 "EK_REMASTERED":{"band":"ALTERNATIVE_SYSTEM","policy":"retain as alternate military ecosystem; do not silently merge into default MAIN"}
}

def load(p):
 return json.loads(p.read_text(encoding="utf-8-sig"))

def pkg_ok(row,key,require_economy=False):
 p=row["packages"].get(key)
 if not p:return False
 if p.get("missing_ingredients")!=0:return False
 if p.get("recipes",0)>0 and p.get("compatible_recipes",0)<=0:return False
 if require_economy and (p.get("priced",0)<=0 or p.get("adjusted_buy_positive",0)<=0):return False
 return True

def build():
 m=load(MAIN);e=load(EXPANDED)
 checks={}
 checks["main_receipt_pass"]=m.get("pass") is True and m.get("round_started") is True
 checks["expanded_receipt_pass"]=e.get("pass") is True and e.get("round_started") is True
 for k in ("EA","SAFS","AA","GUNNERY","AMMOSTORAGE"):
  checks[f"main_{k}_surface"]=pkg_ok(m,k,require_economy=k in {"EA","AA","GUNNERY"})
 for k in ("FFE","TIDE"):
  checks[f"expanded_{k}_surface"]=pkg_ok(e,k,require_economy=True)
 checks["expanded_expected_packages"]=set(e.get("expected_packages",[]))==set(ROLES)
 checks["main_recipe_chain_closed"]=m.get("summary",{}).get("recipe_missing")==0
 checks["expanded_recipe_chain_closed"]=e.get("summary",{}).get("recipe_missing")==0
 for label,row in (("main",m),("expanded",e)):
  d=row.get("d15",{})
  checks[f"{label}_d15_weapon_fit"]=(
   d.get("weapon_containers",0)>0 and d.get("ship_ammo",0)>0 and
   d.get("compatible_ship_ammo",0)>0 and row.get("d15_fit_ok") is True
  )
 result={
  "schema":"fleet-military-equipment-progression-v1",
  "target_game":"1.15.34.1",
  "source_receipts":[str(MAIN.relative_to(ROOT)).replace("\\","/"),str(EXPANDED.relative_to(ROOT)).replace("\\","/")],
  "historical_economy_provenance":{
   "branch":"agent/military-industrial-2026-12-08",
   "paths":[
    "projects/latest_unrestricted_cn_2026-12-07/military_industrial/economy_v1/SUMMARY.json",
    "projects/latest_unrestricted_cn_2026-12-07/military_industrial/ECONOMY_DECISIONS_V1.md"
   ],
   "policy":"migrated as role semantics only; current runtime receipts are authoritative for gate status"
  },
  "roles":ROLES,
  "alternative_systems":ALTERNATIVES,
  "runtime_density":{
   "MAIN":{k:m["packages"][k] for k in ("EA","SAFS","AA","GUNNERY","AMMOSTORAGE")},
   "EXPANDED_ONLY":{k:e["packages"][k] for k in ("FFE","TIDE")}
  },
  "d15_fit":{
   "MAIN":m.get("d15",{}),
   "EXPANDED":e.get("d15",{})
  },
  "checks":checks,
  "pass":all(checks.values()),
  "policy":[
   "EA remains the baseline military economy.",
   "FFE extends EA rather than replacing its baseline role.",
   "Tidebreaker stays high-end optional even when technically green.",
   "SAFS and AdvancedArmor occupy specialist protection roles; Ssparky owns ship-gunnery expansion.",
   "Ammo Storage is logistics-only and is not required to create a separate store/crafting economy.",
   "DDA and EK Remastered remain compatible high-value alternatives until their own exact hardening/client gates justify composition changes."
  ]
 }
 return result

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--check",action="store_true");a=ap.parse_args()
 result=build();text=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
 if a.check:
  if not OUT.exists() or OUT.read_text(encoding="utf-8")!=text:
   print("equipment progression receipt drift",file=sys.stderr);return 2
 else:
  OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(text,encoding="utf-8")
 print(json.dumps({"pass":result["pass"],"checks":result["checks"]},ensure_ascii=True,indent=2))
 return 0 if result["pass"] else 2
if __name__=="__main__":raise SystemExit(main())
