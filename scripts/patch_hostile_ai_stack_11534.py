#!/usr/bin/env python3
"""Narrow stack-compat patch for Enhanced Pirates when Kubek + Adaptive are present.

Run after patch_enhanced_pirates_11534.py on a copied package. This deliberately
changes only two shared decision domains:
1) Kubek owns battery/oxygen AIObjectiveLoadItem selection.
2) Adaptive Europa owns navigation of its special Raider submarine while that
   state machine is active.

EP weapon-ammo restock, turret state, crew logic, scaling, normal-sub pursuit and
all other functionality remain enabled.
"""
from __future__ import annotations
import argparse,json,pathlib

def replace_once(text,old,new,label):
    n=text.count(old)
    if n!=1:
        raise RuntimeError(f"{label}: expected one occurrence, found {n}")
    return text.replace(old,new,1)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--report",required=True)
    a=ap.parse_args()
    root=pathlib.Path(a.root)
    changes=[]

    p=root/"Lua/PirateAI/LoadItems.lua"
    s=p.read_text(encoding="utf-8")
    old='''    activeLoadTypes.battery = LOAD_TYPES.battery
    activeLoadTypes.oxygen = LOAD_TYPES.oxygen'''
    new='''    -- Collection compatibility: Kubek owns the two identical refiller-tag domains.
    -- Leave activeLoadTypes empty so EP's two battery/oxygen hooks become no-ops.
    -- Weapon-ammo restock below remains registered and active.'''
    s=replace_once(s,old,new,"delegate battery/oxygen loading to Kubek")
    p.write_text(s,encoding="utf-8")
    changes.append({"file":"Lua/PirateAI/LoadItems.lua","owner":"Kubek",
                    "domain":["batterycellrecharger","oxygentankrefiller"],
                    "retained_ep":"IdleScheduler weapon-ammo restock"})

    p=root/"Lua/PirateAI/EnemyScaling.lua"
    s=p.read_text(encoding="utf-8")
    needle='''    if sub == nil or steering == nil or not isEnemySub(sub) then return end'''
    guard='''    if sub == nil or steering == nil or not isEnemySub(sub) then return end
    -- Adaptive Europa's special Raider has its own lurk/approach/boarding/retreat state machine.
    -- Yield generic EP navigation only while Adaptive explicitly owns that submarine.
    if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns and AdaptiveEuropaRaiders.Owns(sub) then return end'''
    n=s.count(needle)
    if n!=2:
        raise RuntimeError(f"raider navigation guards: expected two nav entry points, found {n}")
    s=s.replace(needle,guard,2)
    p.write_text(s,encoding="utf-8")
    changes.append({"file":"Lua/PirateAI/EnemyScaling.lua","owner":"AdaptiveEuropaRaiders",
                    "domain":"special Raider submarine navigation","guard_count":2,
                    "retained_ep":"normal hostile-sub pursuit/retreat/ram"})

    report={"target":"Barotrauma 1.15.34.1","root":str(root),"changes":changes}
    rp=pathlib.Path(a.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
