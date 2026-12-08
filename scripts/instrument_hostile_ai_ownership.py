#!/usr/bin/env python3
"""Test-only instrumentation for the hostile AI ownership compatibility copy.

Adds diagnostics around the two Enhanced Pirates navigation ownership guards.
This is NOT part of the shipped compatibility behavior and must only be used in CI.
"""
from __future__ import annotations
import argparse, pathlib, json

def diagnostic_block(site: str) -> str:
    prefix=f"__HOSTILE_EP_NAV_{site}"
    return f'''local __hostile_phase = "?"
    local __hostile_owns = false
    local __hostile_sub = "?"
    pcall(function()
        if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Phase then
            __hostile_phase = tostring(AdaptiveEuropaRaiders.Phase())
        end
    end)
    pcall(function()
        if sub and sub.Info then __hostile_sub = tostring(sub.Info.Name) end
    end)
    pcall(function()
        if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns then
            __hostile_owns = AdaptiveEuropaRaiders.Owns(sub) == true
        end
    end)
    if not _G.{prefix}_SEEN then
        print("[HOSTILE_TEST] EP_NAV_{site}_SEEN phase="..__hostile_phase.." owns="..tostring(__hostile_owns).." epSub="..__hostile_sub)
        _G.{prefix}_SEEN = true
    end
    if __hostile_phase ~= "?" and __hostile_phase ~= "none" and not _G.{prefix}_ACTIVE then
        print("[HOSTILE_TEST] EP_NAV_{site}_ACTIVE phase="..__hostile_phase.." owns="..tostring(__hostile_owns).." epSub="..__hostile_sub)
        _G.{prefix}_ACTIVE = true
    end
    if __hostile_owns then
        if not _G.{prefix}_YIELD_LOGGED then
            print("[HOSTILE_TEST] EP_NAV_{site}_YIELD_ADAPTIVE_RAIDER phase="..__hostile_phase.." epSub="..__hostile_sub)
            _G.{prefix}_YIELD_LOGGED = true
        end
        return
    end'''

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--report",required=True)
    a=ap.parse_args()
    root=pathlib.Path(a.root)
    p=root/"Lua/PirateAI/EnemyScaling.lua"
    s=p.read_text(encoding="utf-8")
    old="if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns and AdaptiveEuropaRaiders.Owns(sub) then return end"
    if s.count(old)!=2:
        raise RuntimeError(f"expected two Adaptive Raider ownership guards, found {s.count(old)}")
    s=s.replace(old,diagnostic_block("BEFORE"),1)
    s=s.replace(old,diagnostic_block("AFTER"),1)
    p.write_text(s,encoding="utf-8")
    markers=[
        "EP_NAV_BEFORE_SEEN",
        "EP_NAV_BEFORE_ACTIVE",
        "EP_NAV_BEFORE_YIELD_ADAPTIVE_RAIDER",
        "EP_NAV_AFTER_SEEN",
        "EP_NAV_AFTER_ACTIVE",
        "EP_NAV_AFTER_YIELD_ADAPTIVE_RAIDER",
    ]
    rp=pathlib.Path(a.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rp.write_text(json.dumps({"file":str(p),"markers":markers},indent=2),encoding="utf-8")
    print(rp.read_text())

if __name__=="__main__":
    main()
