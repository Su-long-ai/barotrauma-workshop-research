#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, pathlib

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--report",required=True)
    a=ap.parse_args()
    p=pathlib.Path(a.root)/"Lua/ae_raiders.lua"
    s=p.read_text(encoding="utf-8")
    if "ae_raiders_testprepare" in s:
        raise RuntimeError("testprepare already present")
    addon=r'''
pcall(function()
 Game.RemoveCommand("ae_raiders_testprepare")
 Game.AddCommand("ae_raiders_testprepare","test-only: unlock/select a real campaign Raider mission",function(args)
  local camp=campaign()
  if not camp then print("[HOSTILE_AE_CAMPAIGN_SELECT] failed=no campaign"); return end
  local n,why=R.UnlockAround(true)
  local loc=nil; pcall(function() loc=camp.Map.CurrentLocation end)
  if not loc then print("[HOSTILE_AE_CAMPAIGN_SELECT] failed=no current location unlocked="..tostring(n).." why="..tostring(why)); return end
  local chosen=nil; local other=nil
  pcall(function()
   for m in loc.AvailableMissions do
    if chosen==nil and isOurs(m) then
     local dst=nil
     pcall(function()
      if m.Locations[0]==loc then dst=m.Locations[1] else dst=m.Locations[0] end
     end)
     if dst~=nil then chosen=m; other=dst end
    end
   end
  end)
  if chosen==nil or other==nil then
   print("[HOSTILE_AE_CAMPAIGN_SELECT] failed=no unlocked Raider mission unlocked="..tostring(n).." why="..tostring(why)); return
  end
  local idx=-1
  pcall(function() idx=camp.Map.Locations.IndexOf(other) end)
  if idx==nil or idx<0 then print("[HOSTILE_AE_CAMPAIGN_SELECT] failed=destination index"); return end
  local ok1,e1=pcall(function() camp.Map.SelectLocation(idx) end)
  local ok2,e2=pcall(function() loc.SelectMission(chosen) end)
  if not ok1 or not ok2 then
   print("[HOSTILE_AE_CAMPAIGN_SELECT] failed=select location="..tostring(e1).." mission="..tostring(e2)); return
  end
  syncMap(camp)
  print("[HOSTILE_AE_CAMPAIGN_SELECT] ok mission="..tostring(idOf(chosen)).." destination="..tostring(other.DisplayName).." unlocked="..tostring(n))
 end,nil,false)
end)
'''
    p.write_text(s+"\n"+addon+"\n",encoding="utf-8")
    rp=pathlib.Path(a.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rp.write_text(json.dumps({"file":str(p),"command":"ae_raiders_testprepare","uses_real_unlock":True,"uses_public_map_select":True},indent=2),encoding="utf-8")
    print(rp.read_text())

if __name__=="__main__":
    main()
