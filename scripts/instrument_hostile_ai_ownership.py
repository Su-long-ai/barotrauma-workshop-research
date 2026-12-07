#!/usr/bin/env python3
"""Test-only instrumentation for the hostile AI ownership compatibility copy.

Adds one-shot log markers to the two Enhanced Pirates navigation ownership guards.
This is NOT part of the shipped compatibility behavior and must only be used in CI.
"""
from __future__ import annotations
import argparse, pathlib, json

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
    repls=[
        """if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns and AdaptiveEuropaRaiders.Owns(sub) then
        if not _G.__HOSTILE_EP_NAV_BEFORE_YIELD_LOGGED then
            print("[HOSTILE_TEST] EP_NAV_BEFORE_YIELD_ADAPTIVE_RAIDER")
            _G.__HOSTILE_EP_NAV_BEFORE_YIELD_LOGGED = true
        end
        return
    end""",
        """if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns and AdaptiveEuropaRaiders.Owns(sub) then
        if not _G.__HOSTILE_EP_NAV_AFTER_YIELD_LOGGED then
            print("[HOSTILE_TEST] EP_NAV_AFTER_YIELD_ADAPTIVE_RAIDER")
            _G.__HOSTILE_EP_NAV_AFTER_YIELD_LOGGED = true
        end
        return
    end"""
    ]
    s=s.replace(old,repls[0],1).replace(old,repls[1],1)
    p.write_text(s,encoding="utf-8")
    rp=pathlib.Path(a.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rp.write_text(json.dumps({"file":str(p),"markers":[
        "EP_NAV_BEFORE_YIELD_ADAPTIVE_RAIDER",
        "EP_NAV_AFTER_YIELD_ADAPTIVE_RAIDER"
    ]},indent=2),encoding="utf-8")
    print(rp.read_text())
if __name__=="__main__":
    main()
