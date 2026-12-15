local ROOT="__ROOT__/"
local ROUTE_INDEX=__ROUTE_INDEX__
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil" end;return tostring(v)end
local routes={
 {"QYZ D1 Command / Medical Z1","QYZ D4 Weapons / Propulsion Z5"},
 {"QYZ D1 Command / Medical Z2","QYZ D4 Weapons / Propulsion Z4"},
 {"QYZ D1 Command / Medical Z3","QYZ D4 Weapons / Propulsion Z3"},
 {"QYZ D1 Command / Medical Z4","QYZ D4 Weapons / Propulsion Z2"},
 {"QYZ D1 Command / Medical Z5","QYZ D4 Weapons / Propulsion Z1"},
 {"QYZ D2 Logistics / Cargo Z1","QYZ D3 Engineering / Power Z5"},
 {"QYZ D2 Logistics / Cargo Z2","QYZ D3 Engineering / Power Z4"},
 {"QYZ D2 Logistics / Cargo Z3","QYZ D3 Engineering / Power Z3"},
 {"QYZ D2 Logistics / Cargo Z4","QYZ D3 Engineering / Power Z2"},
 {"QYZ D2 Logistics / Cargo Z5","QYZ D3 Engineering / Power Z1"},
 {"QYZ D3 Engineering / Power Z1","QYZ D2 Logistics / Cargo Z5"},
 {"QYZ D3 Engineering / Power Z2","QYZ D2 Logistics / Cargo Z4"},
 {"QYZ D3 Engineering / Power Z3","QYZ D2 Logistics / Cargo Z3"},
 {"QYZ D3 Engineering / Power Z4","QYZ D2 Logistics / Cargo Z2"},
 {"QYZ D3 Engineering / Power Z5","QYZ D2 Logistics / Cargo Z1"},
 {"QYZ D4 Weapons / Propulsion Z1","QYZ D1 Command / Medical Z5"}
}
local function hullByName(sub,n)
 for h in Hull.HullList do if h.Submarine==sub and val(function()return h.RoomName end)==n then return h end end
end
local function pathWp(sub,h)
 local best=nil;local bd=1e99
 for wp in WayPoint.WayPointList do
  local ok=false;pcall(function()ok=(wp.Submarine==sub and wp.CurrentHull==h and wp.SpawnType==SpawnType.Path)end)
  if ok then
   local dx=wp.WorldPosition.X-h.WorldPosition.X;local dy=wp.WorldPosition.Y-h.WorldPosition.Y
   local d=dx*dx+dy*dy;if d<bd then best=wp;bd=d end
  end
 end
 return best
end
local function spawnMechanic(sub,wp)
 local jp=JobPrefab.Prefabs[Identifier("mechanic")];local ci=nil
 pcall(function()ci=CharacterInfo(CharacterPrefab.HumanSpeciesName,"","",jp,0);ci.TeamID=CharacterTeamType.Team1 end)
 local c=nil;if ci and wp then pcall(function()c=Character.Create(ci,wp.WorldPosition,"qyz-route-"..ROUTE_INDEX,0,false,true,nil,false)end)end
 if c then
  pcall(function()c.TeamID=CharacterTeamType.Team1;c.TeleportTo(wp.WorldPosition)end)
  local hw=nil;pcall(function()hw=WayPoint.GetRandom(SpawnType.Human,jp,sub,false,nil,false)end)
  if hw then pcall(function()c.GiveJobItems(false,hw);c.GiveIdCardTags(hw,true)end)end
  pcall(function()c.Info.StartItemsGiven=true end)
 end
 return c
end
Hook.Add("roundStart","qyz.r61.route.fresh."..ROUTE_INDEX,function()
 L={};File.Write(ROOT.."roundstart.txt","roundStart\n")
 Timer.Wait(function()
  local sub=Submarine.MainSub
  local spec=routes[ROUTE_INDEX]
  if not sub or not spec then add("error","setup");add("PASS",false);add("DONE",true);write();return end
  local src=hullByName(sub,spec[1]);local dst=hullByName(sub,spec[2])
  add("route_index",ROUTE_INDEX);add("src",spec[1]);add("dst",spec[2])
  if not src or not dst then add("error","hull");add("PASS",false);add("DONE",true);write();return end
  local wp=pathWp(sub,src)
  if not wp then add("error","wp");add("PASS",false);add("DONE",true);write();return end
  local c=spawnMechanic(sub,wp)
  if not c then add("error","spawn");add("PASS",false);add("DONE",true);write();return end
  local o=nil
  local ok,err=pcall(function()
   local m=c.AIController.ObjectiveManager
   o=AIObjectiveGoTo(dst,c,m,false,true,1,50)
   o.SpeakIfFails=false;o.AllowGoingOutside=false
   m.SetForcedOrder(o)
  end)
  add("order",ok);if not ok then add("order_error",err);add("PASS",false);add("DONE",true);write();return end
  local elapsed=0;local reached=false;local first=-1
  local function poll()
   if (not reached) and c.CurrentHull==dst then reached=true;first=elapsed end
   if elapsed%5000==0 or reached then
    add("t"..elapsed.."_hull",val(function()return c.CurrentHull and c.CurrentHull.RoomName end))
    add("t"..elapsed.."_abandon",val(function()return o.Abandon end));write()
   end
   if reached or c.IsDead or elapsed>=90000 then
    add("first_reached_ms",first);add("alive",not c.IsDead);add("abandon",val(function()return o.Abandon end))
    add("PASS",reached and not c.IsDead);add("DONE",true);write();return
   end
   elapsed=elapsed+250;Timer.Wait(poll,250)
  end
  poll()
 end,8000)
end)
