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
    unlock_anchor="if ok and unlocked~=nil then"
    if s.count(unlock_anchor)!=1:
        raise RuntimeError(f"patched UnlockMission success anchor count={s.count(unlock_anchor)}")
    s=s.replace(
        unlock_anchor,
        "if ok and unlocked~=nil then\n       if __qyzLastUnlockedRaider==nil then __qyzLastUnlockedRaider=unlocked; __qyzLastUnlockedDestination=other; __qyzLastUnlockedConnection=conn end",
        1,
    )
    addon=r'''
__qyzLastUnlockedRaider=nil
__qyzLastUnlockedDestination=nil
__qyzLastUnlockedConnection=nil
pcall(function()
 Game.RemoveCommand("ae_raiders_testprepare")
 Game.AddCommand("ae_raiders_testprepare","test-only: unlock/select a real campaign Raider mission",function(args)
  local camp=campaign()
  if not camp then print("[HOSTILE_AE_CAMPAIGN_SELECT] failed=no campaign"); return end
  local n,why=R.UnlockAround(true)
  local loc=nil; pcall(function() loc=camp.Map.CurrentLocation end)
  if not loc then print("[HOSTILE_AE_CAMPAIGN_SELECT] failed=no current location unlocked="..tostring(n).." why="..tostring(why)); return end
  local chosen=nil; local other=nil; local forced=false; local receipts={}
  local function scan()
   pcall(function()
    for m in loc.AvailableMissions do
     local mid=idOf(m); local mtype="-"; local dst=nil
     pcall(function() mtype=tostring(m.Prefab.Type) end)
     pcall(function()
      if m.Locations[0]==loc then dst=m.Locations[1] else dst=m.Locations[0] end
     end)
     receipts[#receipts+1]=mid..":"..mtype..":"..tostring(dst and dst.DisplayName or "-")
     if chosen==nil and isOurs(m) and dst~=nil then chosen=m; other=dst end
    end
   end)
  end
  scan()
  if chosen==nil and __qyzLastUnlockedRaider~=nil and isOurs(__qyzLastUnlockedRaider) then
   chosen=__qyzLastUnlockedRaider
   other=__qyzLastUnlockedDestination
   if other==nil then
    pcall(function()
     if chosen.Locations[0]==loc then other=chosen.Locations[1] else other=chosen.Locations[0] end
    end)
   end
   print("[HOSTILE_AE_DIRECT] id="..tostring(idOf(chosen)).." destination="..
         tostring(other and other.DisplayName or "-").." captured_route="..
         tostring(__qyzLastUnlockedDestination~=nil))
  end
  -- G3 already has native 5/6 natural campaign proof. G4 needs the authored
  -- Raider behavior itself, so if this fresh outpost cannot expose the native
  -- unlocked mission, inject one exact authored mission through the engine's
  -- public ForceUnlockMission API rather than treating pcall success as unlock.
  local force_p_found=false; local force_conn_found=false
  local force_ok=false; local force_res=false; local force_err="-"
  if chosen==nil then
   local p=prefabById("ae_raiders_small"); local conn=nil
   force_p_found=(p~=nil)
   pcall(function() for c in loc.Connections do conn=c; break end end)
   force_conn_found=(conn~=nil)
   if p~=nil and conn~=nil then
    local ok,res=pcall(function() return loc.ForceUnlockMission(p,conn) end)
    force_ok=ok; force_res=(res~=nil)
    if not ok then force_err=tostring(res) end
    if ok and res~=nil then
     chosen=res; forced=true
     pcall(function()
      if chosen.Locations[0]==loc then other=chosen.Locations[1] else other=chosen.Locations[0] end
     end)
    end
   end
  end
  print("[HOSTILE_AE_UNLOCKED] native_added="..tostring(n).." why="..tostring(why)..
        " forced="..tostring(forced).." available="..table.concat(receipts,"|")..
        " direct="..tostring(__qyzLastUnlockedRaider and idOf(__qyzLastUnlockedRaider) or "-")..
        " p_found="..tostring(force_p_found).." conn_found="..tostring(force_conn_found)..
        " force_ok="..tostring(force_ok).." force_res="..tostring(force_res)..
        " force_err="..tostring(force_err)..
        " chosen="..tostring(chosen and idOf(chosen) or "-"))
  if chosen==nil or other==nil then
   print("[HOSTILE_AE_CAMPAIGN_SELECT] failed=no Raider mission native_added="..tostring(n).." why="..tostring(why)); return
  end
  -- Resolve the exact production packet indices. MultiPlayerCampaign.ServerRead
  -- consumes a map location index and byte indices into CurrentLocation's
  -- availableMissions list. Enumerating avoids depending on LuaCs exposing
  -- List<T>.IndexOf while preserving the engine's own ordering.
  local current_index=-1; local destination_index=-1; local li=0
  pcall(function()
   for l in camp.Map.Locations do
    if l==loc then current_index=li end
    if l==other then destination_index=li end
    li=li+1
   end
  end)
  local mission_index=-1; local mi=0
  pcall(function()
   for m in loc.AvailableMissions do
    if m==chosen then mission_index=mi end
    mi=mi+1
   end
  end)
  print("[HOSTILE_AE_ROUTE] current_index="..tostring(current_index)..
        " destination_index="..tostring(destination_index)..
        " mission_index="..tostring(mission_index)..
        " mission="..tostring(idOf(chosen))..
        " destination="..tostring(other.DisplayName)..
        " forced="..tostring(forced))
  -- Barotrauma exposes a public SelectLocation(Location) overload. Keep the
  -- direct selection only as a diagnostic mirror; the production G4 workflow
  -- commits this route through the real ManageCampaign packet path.
  -- exact destination object returned by the native unlock instead of depending
  -- on LuaCs exposing List<Location>.IndexOf.
  local ok1,e1=pcall(function() camp.Map.SelectLocation(other) end)
  local selected_ok=false
  pcall(function() selected_ok=(camp.Map.SelectedLocation==other) end)
  local ok2,e2=pcall(function() loc.SelectMission(chosen) end)
  local mission_ok=false
  pcall(function()
   for m in loc.SelectedMissions do if m==chosen then mission_ok=true; break end end
  end)
  if not ok1 or not selected_ok or not ok2 or not mission_ok then
   print("[HOSTILE_AE_CAMPAIGN_SELECT] failed=select location="..tostring(e1)..
         " selected_ok="..tostring(selected_ok).." mission="..tostring(e2)..
         " mission_ok="..tostring(mission_ok)); return
  end
  syncMap(camp)
  print("[HOSTILE_AE_CAMPAIGN_SELECT] ok mission="..tostring(idOf(chosen))..
        " destination="..tostring(other.DisplayName).." selected_ok="..tostring(selected_ok)..
        " mission_ok="..tostring(mission_ok).." native_added="..tostring(n).." forced="..tostring(forced))
 end,nil,false)
 Game.RemoveCommand("ae_raiders_teststate")
 Game.AddCommand("ae_raiders_teststate","test-only: dump campaign Raider production state",function(args)
  local camp=campaign()
  local cur="-"; local sel="-"
  pcall(function() cur=tostring(camp and camp.Map and camp.Map.CurrentLocation and camp.Map.CurrentLocation.DisplayName or "-") end)
  pcall(function() sel=tostring(camp and camp.Map and camp.Map.SelectedLocation and camp.Map.SelectedLocation.DisplayName or "-") end)
  print("[HOSTILE_AE_STATE] current="..cur.." selected="..sel)
  pcall(function()
   for m in Game.GameSession.Missions do
    local id="-"; local typ="-"; local enemy="-"
    pcall(function() id=tostring(m.Prefab.Identifier) end)
    pcall(function() typ=tostring(m.Prefab.Type) end)
    pcall(function() enemy=tostring(m.EnemySubmarineInfo and m.EnemySubmarineInfo.Name or "-") end)
    print("[HOSTILE_AE_STATE_MISSION] id="..id.." type="..typ.." enemy="..enemy.." ours="..tostring(isOurs(m)))
   end
  end)
  pcall(function()
   for sub in Submarine.Loaded do
    local name="-"; local typ="-"; local team="-"
    pcall(function() name=tostring(sub.Info and sub.Info.Name or "-") end)
    pcall(function() typ=tostring(sub.Info and sub.Info.Type or "-") end)
    pcall(function() team=tostring(sub.TeamID) end)
    print("[HOSTILE_AE_STATE_SUB] name="..name.." type="..typ.." team="..team)
   end
  end)
 end,nil,false)
end)
'''
    p.write_text(s+"\n"+addon+"\n",encoding="utf-8")
    rp=pathlib.Path(a.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rp.write_text(json.dumps({"file":str(p),"command":"ae_raiders_testprepare","uses_real_unlock":True,"uses_public_map_select":True},indent=2),encoding="utf-8")
    print(rp.read_text())

if __name__=="__main__":
    main()
