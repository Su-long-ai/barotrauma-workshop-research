#!/usr/bin/env python3
"""Fail-closed public promotion for World V6 + Chinese-safe FLEET_NEXT.

This script deliberately refuses to touch COMBINATION_MATRIX_V1.json until:
- current WORLD_MAIN_V6 experimental runtime passes;
- current FLEET_NEXT 9-vessel runtime passes;
- every selected FLEET_NEXT vessel passes exact runtime CN assertions;
- selected-vessel Chinese static gate passes;
- current cross-route content audit passes.

Default mode is dry-run. Use --apply to rewrite the matrix atomically.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
import xml.etree.ElementTree as ET

ROOT=pathlib.Path(__file__).resolve().parents[1]
MATRIX=ROOT/"global_compat/COMBINATION_MATRIX_V1.json"
CAND=ROOT/"global_compat/candidate_runtime/RESULT.json"
FLEET_RESULT=ROOT/"global_compat/fleet_next/runtime/RESULT.json"
FLEET_XML=ROOT/"global_compat/fleet_next/FLEET_NEXT.xml"
WORLD_XML=ROOT/"global_compat/generated/EXPERIMENTAL__WORLD_MAIN_V6.xml"
FLEET_SPEC=ROOT/"global_compat/fleet_next/FLEET_NEXT_SPEC_V1.json"
FLEET_CN=ROOT/"global_compat/fleet_next/SELECTED_VISIBLE_TEXT_V1.json"
CONTENT=ROOT/"global_compat/content_results/CROSSROUTE_CONTENT_AUDIT_V1.json"

WORLD_REMOVE={
    "2772926011":"Movable and Sellable Wrecks",
    "3218219821":"Artifacts and Ruins Enhanced",
    "2389600483":"Beacons Extended",
}
WORLD_ADD=[
    {"id":"2184257427","name":"New Wrecks For Barotrauma (With sellable wrecks)","route":"world-exploration","decision":"MAIN_V6",
     "evidence":"natural-spawn CN 4/4 + deterministic 8/8 + fresh campaign/save/reload PASS"},
    {"id":"3745737955","name":"Astrobiology","route":"world-exploration","decision":"MAIN_V6",
     "evidence":"1.15.34.1 exact additive ecology; current World V6"},
]
FLEET_ADD=[
    {"id":"3850067179","name":"Bastion F 1.06","route":"fleet/final_complete","decision":"MAIN"},
    {"id":"3724580862","name":"星座潜艇","route":"fleet/final_complete","decision":"MAIN"},
    {"id":"3851110956","name":"CRUX 欧若拉号 MK-X","route":"fleet/final_complete","decision":"MAIN"},
    {"id":"3116931023","name":"[LRSS]潜艇","route":"fleet/final_complete","decision":"MAIN"},
    {"id":"3774257277","name":"䲟鱼级官船改Remora Pro(饥饿欧罗巴版)","route":"fleet/final_complete","decision":"MAIN"},
    {"id":"3330701878","name":"海夜曲护航型无人机母舰","route":"fleet/final_complete","decision":"MAIN"},
    {"id":"2911269447","name":"奇点级Singularity","route":"fleet/global-cn-projection","decision":"MAIN_SUPPORT_REPLACEMENT"},
    {"id":"3744659028","name":"海鲨号MK1","route":"fleet/global-cn-projection","decision":"MAIN_SUPPORT_REPLACEMENT"},
]
FLEET_VESSELS=[
    "Bastion F 1.06","双鱼座~Pisces","CRUX  欧若拉号  MK-X","[LRSS] D-15歼星舰",
    "【TSM】重型火力支援舰 '关外'","Remora Plus","海夜曲级洋誓歌号","奇点级","海鲨号MK1",
]
FLEET_SUPPORTS=[
    {"root_id":"3851110956","name":"QYZ Fleet NEXT CN Runtime 1.1",
     "evidence":"global_compat/generated_support/QYZ_Fleet_NEXT_CN_Runtime_1.1/VALIDATION.json"},
    {"root_id":"3724580862","name":"QYZ Constellation Pisces CN Runtime 1.0",
     "evidence":"global_compat/generated_support/QYZ_Constellation_Pisces_CN_Runtime_1.0/VALIDATION.json"},
]

def load(path:pathlib.Path):
    if not path.exists():
        raise SystemExit(f"required evidence missing: {path.relative_to(ROOT)}")
    return json.loads(path.read_text(encoding="utf-8"))

def semantic_hash(path:pathlib.Path)->str:
    r=ET.parse(path).getroot()
    p={"root":{"tag":r.tag.split("}")[-1],"attrs":sorted(r.attrib.items())},
       "entries":[{"tag":e.tag.split("}")[-1],"attrs":sorted(e.attrib.items())} for e in list(r)]}
    return hashlib.sha256(json.dumps(p,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def require(ok:bool,msg:str):
    if not ok:
        raise SystemExit("PROMOTION_REFUSED: "+msg)

def add_unique(additions:list[dict],rec:dict):
    wid=str(rec["id"])
    if not any(str(x.get("id"))==wid for x in additions):
        additions.append(dict(rec))

def set_world(spec:dict):
    removals={str(x.get("id")):x for x in spec.get("workshop_removals",[]) if isinstance(x,dict)}
    for wid,name in WORLD_REMOVE.items():
        removals[wid]={"id":wid,"name":name,"reason":"World V6 public projection"}
    spec["workshop_removals"]=list(removals.values())
    additions=[x for x in spec.get("workshop_additions",[]) if str(x.get("id")) not in WORLD_REMOVE]
    for rec in WORLD_ADD:add_unique(additions,rec)
    spec["workshop_additions"]=additions

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--apply",action="store_true")
    ap.add_argument("--world-only",action="store_true",
                    help="promote only World V6; do not read or mutate fleet evidence/config")
    a=ap.parse_args()

    matrix=load(MATRIX)
    cand=load(CAND)
    content=load(CONTENT)

    cmap={x.get("variant"):x for x in cand.get("results",[])}
    world=cmap.get("WORLD_MAIN_V6")
    require(bool(world and world.get("pass")),"WORLD_MAIN_V6 candidate runtime is not PASS")
    require(WORLD_XML.exists(),"current generated WORLD_MAIN_V6.xml missing")
    world_hash=semantic_hash(WORLD_XML)
    require(world.get("profile_sha256")==world_hash,
            f"WORLD_MAIN_V6 candidate evidence/profile hash mismatch evidence={world.get('profile_sha256')} current={world_hash}")

    require(bool(content.get("pass")),"current cross-route content audit is not PASS")
    world_content=(content.get("profile_order",{}).get("EXPERIMENTAL__WORLD_MAIN_V6") or {})
    require(bool(world_content.get("pass")) and not world_content.get("findings"),
            "WORLD_MAIN_V6 current content/order profile is not clean")
    require(world_content.get("profile_sha256")==world_hash,
            f"WORLD_MAIN_V6 content evidence/profile hash mismatch evidence={world_content.get('profile_sha256')} current={world_hash}")

    fleet=fleet_spec=fleet_cn=None
    results=[];observed=None
    if not a.world_only:
        fleet=load(FLEET_RESULT)
        fleet_spec=load(FLEET_SPEC)
        fleet_cn=load(FLEET_CN)
        require(bool(fleet.get("pass")),"FLEET_NEXT runtime RESULT pass != true")
        results=fleet.get("results",[])
        require(len(results)==9,f"FLEET_NEXT result count {len(results)} != 9")
        by_name={x.get("submarine"):x for x in results}
        require(set(by_name)==set(FLEET_VESSELS),"FLEET_NEXT result vessel set differs from promotion set")
        for name in FLEET_VESSELS:
            r=by_name[name]
            require(bool(r.get("pass")) and bool(r.get("server_started")) and bool(r.get("selected_exact")),
                    f"{name}: runtime/selection gate failed")
            require(bool(r.get("round_signals")),f"{name}: no real-round signal")
            require(bool(r.get("cn_runtime_pass")),f"{name}: runtime Chinese assertion failed")

        require(bool(fleet_cn.get("pass")) and int(fleet_cn.get("selected_count",0))==9,
                "selected-vessel Chinese static gate is not 9/9 PASS")
        for r in fleet_cn.get("results",[]):
            require(not r.get("description_blockers") and not r.get("itemlabel_blockers"),
                    f"{r.get('submarine')}: selected-text blocker remains")

        require(FLEET_XML.exists(),"FLEET_NEXT.xml missing")
        observed=semantic_hash(FLEET_XML)
        require(observed==fleet.get("profile_sha256"),
                f"FLEET_NEXT evidence/profile hash mismatch evidence={fleet.get('profile_sha256')} current={observed}")
        require(fleet_spec.get("vessels")==FLEET_VESSELS,"FLEET_NEXT spec vessel order drifted")


    combos=matrix["combinations"]
    for name in ("CORE","FULL","COMBAT","FLEET"):
        set_world(combos[name])

    if not a.world_only:
        # Replace the old public fleet roots atomically after World V6 additions/removals are in place.
        fleet_spec_public=combos["FLEET"]
        world_ids={str(x["id"]) for x in WORLD_ADD}
        retained=[x for x in fleet_spec_public.get("workshop_additions",[]) if str(x.get("id")) in world_ids]
        fleet_spec_public["workshop_additions"]=retained+[dict(x) for x in FLEET_ADD]
        fleet_spec_public["fleet_sub_probes"]=list(FLEET_VESSELS)
        fleet_spec_public["source_evidence"]="global_compat/fleet_next/runtime/RESULT.json"
        fleet_spec_public["localization_adversarial_evidence"]="global_compat/fleet_next/SELECTED_VISIBLE_TEXT_V1.json"
        fleet_spec_public["purpose"]="Chinese-safe 9-vessel public fleet + T.S.M 关外 baseline, on World V6"
        fleet_spec_public["known_blockers"]=[]
        fleet_spec_public["known_warnings"]=[
            {"kind":"FLEET_HIGH_COMPLEXITY_CLIENT_OBSERVATION",
             "detail":"Some selected capital ships have HIGH/EXTREME static load proxies. Dedicated real-round and CN gates pass; long client campaign FPS/transition behavior remains observational rather than a promotion blocker."}
        ]
        fleet_spec_public["promotion_evidence"]={
            "runtime":"global_compat/fleet_next/runtime/RESULT.json",
            "selected_text":"global_compat/fleet_next/SELECTED_VISIBLE_TEXT_V1.json",
            "route_static":"projects/latest_unrestricted_cn_2026-12-07/fleet/final_complete/FLEET_FINAL_VALIDATION_V1.json",
        }

        supports=matrix.setdefault("auto_local_support",[])
        for rec in FLEET_SUPPORTS:
            if not any(str(x.get("root_id"))==str(rec["root_id"]) and x.get("name")==rec["name"] for x in supports):
                supports.append(dict(rec))



    # Durable public-world annotation without changing the route-owned experimental record.
    matrix["public_world_state"]={
        "generation":"WORLD_MAIN_V6",
        "promoted":True,
        "new_wrecks":"MAIN",
        "astrobiology":"MAIN",
        "adv_beacon":"MAIN inherited",
        "movable_sellable_wrecks":"OPTIONAL_SALVAGE",
        "artifacts_ruins_enhanced":"EXPERIMENTAL_DLC_FIX_PENDING",
        "beacons_extended":"OPTIONAL_RICH_BEACON",
        "evidence":"agent/world-exploration-ecosystem-20261208 FINAL_WORLD_TIERS_V6 + global candidate/content gates",
    }

    summary={
        "world_runtime_generated_utc":world.get("generated_utc"),
        "world_only":a.world_only,
        "fleet_runtime_generated_utc":None if a.world_only else fleet.get("generated_utc"),
        "world_profile_sha256":world_hash,
        "fleet_profile_sha256":observed,
        "fleet_count":len(results),
        "fleet_cn_runtime_all":None if a.world_only else all(bool(x.get("cn_runtime_pass")) for x in results),
        "selected_text_pass":None if a.world_only else fleet_cn.get("pass"),
        "content_generated_utc":content.get("generated_utc"),
        "apply":a.apply,
    }
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if not a.apply:
        print("DRY_RUN_OK:", "World V6 gates passed" if a.world_only else "World V6 + fleet gates passed", "; rerun with --apply")
        return
    tmp=MATRIX.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(matrix,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    tmp.replace(MATRIX)
    print("APPLIED",MATRIX.relative_to(ROOT))

if __name__=="__main__":
    main()
