#!/usr/bin/env python3
"""Read-only instrumentation for Adaptive Europa's natural Raider unlock path.

Applied only to a temporary Workshop copy in CI. It does not call UnlockAround,
change chance, enable debug, select a route, select a mission, or mutate campaign
state. It only records the result of the mod's existing UnlockAround(false)
round-start call and enumerates resulting current-location missions.
"""
from __future__ import annotations
import argparse, json, pathlib

def replace_once(s: str, old: str, new: str, label: str) -> str:
    n=s.count(old)
    if n != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {n}")
    return s.replace(old,new,1)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--report",required=True)
    a=ap.parse_args()
    p=pathlib.Path(a.root)/"Lua/ae_raiders.lua"
    s=p.read_text(encoding="utf-8")
    old=' if outpost and cfg.enabled then pcall(R.UnlockAround,false) end'
    new=r''' if outpost and cfg.enabled then
  local ok,n,why=pcall(R.UnlockAround,false)
  local loc=nil; local ids={}; local routes=0
  pcall(function()
   local camp=campaign()
   if camp and camp.Map then loc=camp.Map.CurrentLocation end
   if loc then
    for c in loc.Connections do routes=routes+1 end
    for m in loc.AvailableMissions do
     local id=idOf(m)
     if id:find("^ae_raiders") then ids[#ids+1]=id end
    end
   end
  end)
  print("[HOSTILE_AE_NATURAL] ok="..tostring(ok).." added="..tostring(n)..
        " why="..tostring(why).." routes="..tostring(routes)..
        " raiders="..table.concat(ids,","))
 end'''
    s=replace_once(s,old,new,"natural UnlockAround(false)")
    p.write_text(s,encoding="utf-8")
    rp=pathlib.Path(a.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rec={
      "file":str(p),
      "marker":"HOSTILE_AE_NATURAL",
      "read_only":True,
      "force_unlock":False,
      "changes_behavior":False,
      "anchor":"existing roundStart UnlockAround(false)"
    }
    rp.write_text(json.dumps(rec,indent=2),encoding="utf-8")
    print(rp.read_text())

if __name__=="__main__":
    main()
