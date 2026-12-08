#!/usr/bin/env python3
"""Test-only bisection: neutralize EP ShipCommandTweaks global Character order hooks 5/6.

These two hooks intercept Character.AddCurrentOrder / Character.SetOrder for every
enemy order and rewrite ManualPriority. They are much broader than turret-local
logic, so isolate them before changing production behavior.
"""
import argparse, hashlib, json, pathlib

PATCHES = [
    (
        'Hook.Patch("PirateAI.ShipCommandTweaks.5", "Barotrauma.Character", "AddCurrentOrder", nil,\n'
        '        function(instance, ptable)\n',
        'Hook.Patch("PirateAI.ShipCommandTweaks.5", "Barotrauma.Character", "AddCurrentOrder", nil,\n'
        '        function(instance, ptable)\n'
        '            if true then return end -- HOSTILE_TEST: neutralize global AddCurrentOrder rewrite\n',
        "ShipCommandTweaks.5/AddCurrentOrder",
    ),
    (
        'Hook.Patch("PirateAI.ShipCommandTweaks.6", "Barotrauma.Character", "SetOrder", nil,\n'
        '        function(instance, ptable)\n',
        'Hook.Patch("PirateAI.ShipCommandTweaks.6", "Barotrauma.Character", "SetOrder", nil,\n'
        '        function(instance, ptable)\n'
        '            if true then return end -- HOSTILE_TEST: neutralize global SetOrder rewrite\n',
        "ShipCommandTweaks.6/SetOrder",
    ),
]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    p=a.root/"Lua/PirateAI/ShipCommandTweaks.lua"
    before=hashlib.sha256(p.read_bytes()).hexdigest()
    s=p.read_text(encoding="utf-8")
    changed=[]
    for old,new,label in PATCHES:
        n=s.count(old)
        if n!=1:
            raise SystemExit(f"{label}: expected exact one callback, found {n}")
        s=s.replace(old,new,1)
        changed.append(label)
    p.write_text(s,encoding="utf-8")
    after=hashlib.sha256(p.read_bytes()).hexdigest()
    rec={"file":"Lua/PirateAI/ShipCommandTweaks.lua","neutralized":changed,
         "before":before,"after":after,"test_only":True,"pass":before!=after}
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
