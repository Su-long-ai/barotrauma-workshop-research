#!/usr/bin/env python3
"""Test-only entry instrumentation for EP navigation vs Adaptive Raider ownership.

Runs only on a temporary Enhanced Pirates compatibility copy. It logs BEFORE
EP's isEnemySub early-return so we can distinguish:
- Adaptive owns the same sub and EP would otherwise act on it;
- Adaptive owns it but EP already excludes it;
- Adaptive never bound the mission sub.
"""
from __future__ import annotations
import argparse,pathlib,json

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--report",required=True)
    a=ap.parse_args()
    p=pathlib.Path(a.root)/"Lua/PirateAI/EnemyScaling.lua"
    s=p.read_text(encoding="utf-8")

    before='''    if sub == nil or steering == nil or not isEnemySub(sub) then return end'''
    after='''    if not isEnemySub(sub) then return end'''
    if s.count(before)!=1:
        raise RuntimeError(f"expected one navBefore early-return, found {s.count(before)}")

    def block(site, original):
        return f'''    do
        local __p = "?"
        local __owns = false
        local __enemy = false
        local __name = "?"
        pcall(function() if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Phase then __p=tostring(AdaptiveEuropaRaiders.Phase()) end end)
        pcall(function() if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns then __owns=AdaptiveEuropaRaiders.Owns(sub)==true end end)
        pcall(function() __enemy=isEnemySub(sub)==true end)
        pcall(function() if sub and sub.Info then __name=tostring(sub.Info.Name) end end)
        local __key="[HOSTILE_ENTRY] {site} phase="..__p.." owns="..tostring(__owns).." enemy="..tostring(__enemy).." sub="..__name
        if __owns or (__p~="?" and __p~="none") then print(__key) end
    end
{original}'''

    s=s.replace(before,block("BEFORE",before),1)
    # Current EP has two independent short isEnemySub early-returns after the
    # compound BEFORE guard. Instrument both deterministically without letting
    # inserted text become a new replacement target.
    n_after=s.count(after)
    if n_after!=2:
        raise RuntimeError(f"expected two remaining isEnemySub early-returns, found {n_after}")
    parts=s.split(after)
    rebuilt=parts[0]
    sites=["BEFORE"]
    for i in range(n_after):
        site=f"AFTER{i+1}"
        sites.append(site)
        rebuilt+=block(site,after)+parts[i+1]
    s=rebuilt
    p.write_text(s,encoding="utf-8")
    rp=pathlib.Path(a.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rp.write_text(json.dumps({"file":str(p),"sites":sites},indent=2),encoding="utf-8")
    print(rp.read_text())

if __name__=="__main__":
    main()
