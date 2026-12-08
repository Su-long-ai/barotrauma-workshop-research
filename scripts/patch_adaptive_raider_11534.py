#!/usr/bin/env python3
"""Narrow current-version correctness patch for Adaptive Europa Raider mission unlock.

Barotrauma Location.UnlockMission returns Mission or null. The Workshop script
currently increments its "added" counter whenever pcall itself succeeds, even
when the engine rejected the unlock and returned null. Preserve all generation
rules and only make success mean "a Mission object was actually returned".
"""
from __future__ import annotations
import argparse, hashlib, json, pathlib

OLD = '''     if p then
      local ok,err=pcall(function() loc.UnlockMission(p,conn) end)
      if ok then added=added+1; log("unlocked "..id.." on the route to "..tostring(other.DisplayName)) else log("unlock failed: "..tostring(err)) end
     end'''

NEW = '''     if p then
      local unlocked=nil
      local ok,err=pcall(function() unlocked=loc.UnlockMission(p,conn) end)
      if ok and unlocked~=nil then
       added=added+1
       log("unlocked "..id.." on the route to "..tostring(other.DisplayName))
      elseif not ok then
       log("unlock failed: "..tostring(err))
      else
       log("unlock rejected by engine: "..id.." on the route to "..tostring(other.DisplayName))
      end
     end'''

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    p=a.root/"Lua/ae_raiders.lua"
    before=p.read_text(encoding="utf-8")
    n=before.count(OLD)
    if n!=1:
        raise SystemExit(f"Adaptive Raider UnlockMission block drifted: expected 1, got {n}")
    after=before.replace(OLD,NEW,1)
    p.write_text(after,encoding="utf-8")
    rec={
        "target":"Barotrauma 1.15.34.1",
        "file":"Lua/ae_raiders.lua",
        "change":"count Location.UnlockMission only when returned Mission is non-null",
        "behavior_scope":"receipt/map-sync correctness only; no probability/prefab/AI changes",
        "before_sha256":hashlib.sha256(before.encode()).hexdigest(),
        "after_sha256":hashlib.sha256(after.encode()).hexdigest(),
        "pass":before!=after,
    }
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
