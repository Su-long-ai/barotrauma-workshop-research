#!/usr/bin/env python3
"""Test-only replacement for causal ShipCommandTweaks hook 1.

Keeps only the safe scheduling clamp inside ShipCommandManager.Update Before and
removes all order reads/writes from that re-entrant update boundary.
"""
from __future__ import annotations
import argparse,hashlib,json,pathlib,re

START='    Hook.Patch("PirateAI.ShipCommandTweaks.1", "Barotrauma.ShipCommandManager", "Update", nil,'
NEXT='    -- ① 炮手常驻：'

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    p=a.root/"Lua/PirateAI/ShipCommandTweaks.lua"
    s=p.read_text(encoding="utf-8")
    start=s.find(START)
    end=s.find(NEXT,start)
    if start<0 or end<0: raise SystemExit("hook1 anchors drifted")
    old=s[start:end]
    if old.count("Hook.Patch(")!=1 or "ManualPriority" not in old or "ShipIssueWorkers" not in old:
        raise SystemExit("unexpected hook1 body shape")
    new='''    Hook.Patch("PirateAI.ShipCommandTweaks.1", "Barotrauma.ShipCommandManager", "Update", nil,
    function(instance, ptable)
        if not Util.FastEnemyCheck(instance.character) then return end
        -- 1.15.34.1 production-safe candidate: retain only the scheduling cadence
        -- clamp inside Update. Order enumeration/ManualPriority mutation is moved out
        -- of this re-entrant boundary; matched A/B decides whether this closes recursion.
        if instance.decisionTimer > SCHEDULE_INTERVAL then
            instance.decisionTimer = SCHEDULE_INTERVAL
        end
    end, Hook.HookMethodType.Before)

'''
    before=hashlib.sha256(s.encode()).hexdigest()
    out=s[:start]+new+s[end:]
    p.write_text(out,encoding="utf-8")
    rec={
      "schema":"qyz.hostile.ep.shipcommand-hook1-schedule-only-test.v1",
      "file":"Lua/PirateAI/ShipCommandTweaks.lua",
      "change":"hook1 keeps only decisionTimer scheduling clamp; removes order reads/writes from Update Before",
      "test_only":True,
      "before_sha256":before,
      "after_sha256":hashlib.sha256(out.encode()).hexdigest(),
      "pass":True
    }
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
