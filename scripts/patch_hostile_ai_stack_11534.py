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
import argparse,hashlib,json,pathlib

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

    # 1.15.34.1 production submarine-encounter missions expose the actually
    # spawned encounter vessel through SubmarineEncounterMission.MissionSub.
    # The Workshop-era Util.IsEnemySub predicate misses these current mission
    # vessels in exact pirate1 runs. Preserve the original predicate first, and
    # add only a narrow fallback for the MissionSub of an active pirate* mission.
    enemy_pred_old='''local function isEnemySub(sub)
    return Util.IsEnemySub(sub)
end'''
    enemy_pred_new='''local function isEnemySub(sub)
    if Util.IsEnemySub(sub) then return true end
    local missionEnemy = false
    pcall(function()
        if Game == nil or Game.GameSession == nil or Game.GameSession.Missions == nil then return end
        for mission in Game.GameSession.Missions do
            local id = ""
            local missionSub = nil
            pcall(function()
                id = string.lower(tostring(mission.Prefab and mission.Prefab.Identifier or ""))
                missionSub = mission.MissionSub
            end)
            if missionSub == sub and string.sub(id, 1, 6) == "pirate" then
                missionEnemy = true
                return
            end
        end
    end)
    return missionEnemy
end'''
    s=replace_once(s,enemy_pred_old,enemy_pred_new,"current pirate MissionSub enemy identity")
    changes.append({
        "file":"Lua/PirateAI/EnemyScaling.lua",
        "owner":"EnhancedPirates current SubmarineEncounterMission compatibility",
        "domain":"enemy-submarine identity",
        "fallback":"active pirate* mission MissionSub object identity",
        "retained":"Util.IsEnemySub remains first authority; no generic AIControlled fallback",
        "evidence":"Barotrauma 1.15.34.1 SubmarineEncounterMission exposes public MissionSub"
    })

    before_old='''    if sub == nil or steering == nil or not isEnemySub(sub) then return end
    local role, _, ti = classified(sub)'''
    before_new='''    if sub == nil or steering == nil or not isEnemySub(sub) then return end
    -- Adaptive Europa's special Raider owns its lurk/approach/boarding/retreat navigation.
    if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns and AdaptiveEuropaRaiders.Owns(sub) then return end
    local role, _, ti = classified(sub)'''
    after_old='''    if not isEnemySub(sub) then return end
    if retreating[sub] then return end'''
    after_new='''    if not isEnemySub(sub) then return end
    -- Do not let EP's generic ram logic overwrite Adaptive's special Raider state machine.
    if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns and AdaptiveEuropaRaiders.Owns(sub) then return end
    if retreating[sub] then return end'''
    s=replace_once(s,before_old,before_new,"Adaptive Raider navBefore ownership")
    s=replace_once(s,after_old,after_new,"Adaptive Raider navAfter ownership")
    p.write_text(s,encoding="utf-8")
    changes.append({"file":"Lua/PirateAI/EnemyScaling.lua","owner":"AdaptiveEuropaRaiders",
                    "domain":"special Raider submarine navigation","guard_count":2,
                    "retained_ep":"normal hostile-sub pursuit/retreat/ram"})

    # Current Barotrauma 1.15.34.1 renamed CalculateImportance(bool isEmergency)
    # to CalculateImportance(bool hostilesOnBoard). The stale Workshop key throws on
    # every invocation in LuaCs; rebind only those two parameter-dictionary accesses.
    p=root/"Lua/PirateAI/ShipCommandTweaks.lua"
    s=p.read_text(encoding="utf-8")
    shipcommand_source_sha256=hashlib.sha256(s.encode("utf-8")).hexdigest()
    expected_shipcommand_source_sha256="e6c311a5733da28918701085ce8da3e6c179c68f2eb89dd67f103703e0b16111"
    if shipcommand_source_sha256 != expected_shipcommand_source_sha256:
        raise RuntimeError(
            "ShipCommandTweaks source drift: "
            f"expected {expected_shipcommand_source_sha256}, got {shipcommand_source_sha256}"
        )
    old='ptable["isEmergency"]'
    new='ptable["hostilesOnBoard"]'
    n=s.count(old)
    if n!=2:
        raise RuntimeError(f"ShipCommandTweaks CalculateImportance API key: expected 2 stale accesses, found {n}")
    s=s.replace(old,new)
    s=s.replace("bool isEmergency","bool hostilesOnBoard")
    s=s.replace("isEmergency && StopDuringEmergency","hostilesOnBoard && StopIfHostilesOnBoard")
    s=s.replace("参数名已反射确认 = isEmergency","参数名已反射确认 = hostilesOnBoard")

    # Barotrauma 1.15.34.1 removed ShipCommandManager.character and exposes
    # the same commander through the public Commander property. Exact current
    # Workshop source has five stale member accesses; fail closed on any drift.
    stale_character_access=".character"
    commander_access=".Commander"
    commander_rebind_count=s.count(stale_character_access)
    if commander_rebind_count != 5:
        raise RuntimeError(
            "ShipCommandTweaks ShipCommandManager.character API drift: "
            f"expected 5 stale accesses, found {commander_rebind_count}"
        )
    s=s.replace(stale_character_access,commander_access)

    # Historical compatibility: earlier matched campaign evidence implicated the two
    # global Character order rewrites. Newer exact A/B evidence shows disabling 5/6
    # alone does NOT clear the current recursion, so this neutralization is retained
    # only as an already-tested compatibility reduction, not as the final root-cause fix.
    # The current production-safe ShipCommandTweaks repair must be added only after the
    # 1-4 vs 7-9 isolation closes.
    global_order_hooks = [
        (
            'Hook.Patch("PirateAI.ShipCommandTweaks.5", "Barotrauma.Character", "AddCurrentOrder", nil,\n'
            '        function(instance, ptable)\n',
            'Hook.Patch("PirateAI.ShipCommandTweaks.5", "Barotrauma.Character", "AddCurrentOrder", nil,\n'
            '        function(instance, ptable)\n'
            '            if true then return end -- QYZ 1.15.34.1: disable global AddCurrentOrder priority rewrite\n',
            "ShipCommandTweaks.5/AddCurrentOrder",
        ),
        (
            'Hook.Patch("PirateAI.ShipCommandTweaks.6", "Barotrauma.Character", "SetOrder", nil,\n'
            '        function(instance, ptable)\n',
            'Hook.Patch("PirateAI.ShipCommandTweaks.6", "Barotrauma.Character", "SetOrder", nil,\n'
            '        function(instance, ptable)\n'
            '            if true then return end -- QYZ 1.15.34.1: disable global SetOrder priority rewrite\n',
            "ShipCommandTweaks.6/SetOrder",
        ),
    ]
    neutralized=[]
    for old_hook,new_hook,label in global_order_hooks:
        s=replace_once(s,old_hook,new_hook,label)
        neutralized.append(label)

    p.write_text(s,encoding="utf-8")
    changes.append({"file":"Lua/PirateAI/ShipCommandTweaks.lua","owner":"EnhancedPirates current API compatibility",
                    "old_argument":"isEmergency","current_argument":"hostilesOnBoard",
                    "rebound_accesses":n,"evidence":"Barotrauma 1.15.34.1 ShipIssueWorker.CalculateImportance(bool hostilesOnBoard)"})
    changes.append({"file":"Lua/PirateAI/ShipCommandTweaks.lua","owner":"EnhancedPirates ShipCommandManager API compatibility",
                    "source_sha256":shipcommand_source_sha256,
                    "old_member":"character","current_member":"Commander",
                    "rebound_accesses":commander_rebind_count,
                    "evidence":"Barotrauma 1.15.34.1 ShipCommandManager public AICharacter Commander { get; private set; }"})
    changes.append({"file":"Lua/PirateAI/ShipCommandTweaks.lua","owner":"QYZ combined-campaign compatibility",
                    "neutralized_global_order_hooks":neutralized,
                    "retained":"ShipCommandManager.Update, turret SetOrder, OrderAttendedTo, CalculateImportance and turret hysteresis hooks",
                    "evidence":"historical run 48097768349 implicated 5/6, but current matched run 48142106752 shows 5/6-only still recurses; final root cause pending hooks 1-4 vs 7-9 isolation"})

    report={"target":"Barotrauma 1.15.34.1","root":str(root),"changes":changes}
    rp=pathlib.Path(a.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
