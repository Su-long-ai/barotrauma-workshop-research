-- Adaptive Europa: raiders (Рейдеры). Server (and singleplayer host) only.
-- A pirate submarine that hunts you quietly and boards you.
--  * Spawning. Multiplayer cannot add a submarine in the middle of a round (clients get MISSING_ENTITY and
--    drop out), so the raiders come as a hidden campaign mission (Content/Missions/AE_Raiders.xml:
--    never shown in menus, no sonar labels, no start message). At an outpost the server unlocks it on some
--    of the routes; the campaign sync sends it to every client, and at the start of the next round on that
--    route the game itself loads the pirate submarine and its crew on every machine.
--  * Stealth. Their turrets never fire and they never ram while sneaking; the creatures of Europa do not
--    notice the raider submarine or its crew (so the pack does not eat them on the way).
--  * Approach. They hold position in the dark until you come near or stop, then steer to your side.
--  * Clamp. Next to your hull they clamp on (a rigid joint: both subs move together, yours gets heavier),
--    cut a hole in your hull and the boarders swim in. The captain and the rest stay on their submarine.
--  * If you start shooting their submarine before they reach you, the stealth is off and they fight like
--    ordinary pirates.
if not SERVER and not (AdaptiveEuropaSP and AdaptiveEuropaSP.active) then return end
local path=...
local raw=dofile(path.."/Lua/config.lua")
local function number(v,d,a,b)
 if type(v)~="number" or v~=v or v==math.huge or v==-math.huge then v=d end
 return math.max(a,math.min(b,v))
end
local rr=type(raw.raiders)=="table" and raw.raiders or {}
local cfg={enabled=raw.enabled~=false and rr.enabled~=false,
 chance=number(rr.chance,.3,0,1), boarders=number(rr.boarders,3,1,6), minDelay=number(rr.minDelaySeconds,45,0,1800),
 trigger=number(rr.triggerDistance,12000,3000,40000), stopTrigger=number(rr.stopTriggerDistance,25000,3000,60000),
 debug=rr.debug==true}
local R={}
AdaptiveEuropaRaiders=R
local PREFABS={"ae_raiders_small","ae_raiders_medium","ae_raiders_large"}
local function T(ru,en) if AdaptiveEuropaT then return AdaptiveEuropaT(ru,en) end return en end
local function memory() return AdaptiveEuropaMemory end
local function log(s) if cfg.debug then print("[AE Raiders] "..s) end end
local failed=false
local function fail(err)
 if AdaptiveEuropaSP and AdaptiveEuropaSP.TransientError and AdaptiveEuropaSP.TransientError(err) then
  if AdaptiveEuropaRuntime then AdaptiveEuropaRuntime.Error("Raiders",err) end
  return
 end
 failed=true
 if AdaptiveEuropaRuntime then AdaptiveEuropaRuntime.Error("Raiders",err) else print("[AE Raiders] FAILED: "..tostring(err)) end
end
local function guard(fn)
 return function(...)
  if not cfg.enabled or failed then return end
  local ok,err=pcall(fn,...)
  if not ok then fail(err) end
 end
end
local function static(n,ctor)
 pcall(function() LuaUserData.RegisterType(n) end)
 local r=nil; pcall(function() r=LuaUserData.CreateStatic(n,ctor==true) end)
 return r
end
local function enum(n) pcall(function() LuaUserData.RegisterType(n) end); local r=nil; pcall(function() r=LuaUserData.CreateEnumTable(n) end); return r end
for _,n in ipairs({"Barotrauma.ShipCommandManager","Barotrauma.Items.Components.Turret","Barotrauma.EnemyAIController","Barotrauma.HumanAIController",
 "Barotrauma.Items.Components.Steering","Barotrauma.AITarget","Barotrauma.Location","Barotrauma.LocationConnection","Barotrauma.Mission","Barotrauma.SubmarineEncounterMission",
 "Barotrauma.CampaignMode","Barotrauma.MultiPlayerCampaign","Barotrauma.Map","FarseerPhysics.Dynamics.Joints.WeldJoint","FarseerPhysics.Dynamics.Joints.Joint","FarseerPhysics.Dynamics.World","FarseerPhysics.Dynamics.Body"}) do
 pcall(function() LuaUserData.RegisterType(n) end)
end
local function now() return Timer.GetTime() end
local function main() return Submarine.MainSub end
local function dist(a,b) local dx,dy=a.X-b.X,a.Y-b.Y; return math.sqrt(dx*dx+dy*dy) end
local function chat(text) local m=memory(); if m and m.SendChat then m.SendChat(text,"warn") end end
local function tuning() return AdaptiveEuropaTuning end
local function boarderCount() local x=tuning(); return x and x.RaidBoarders and x.RaidBoarders(cfg.boarders) or cfg.boarders end
local function raidChance() local x=tuning(); return x and x.RaidChance and x.RaidChance(cfg.chance) or cfg.chance end
local function atOutpost(s)
 local at=false
 pcall(function() at=Level.IsLoadedOutpost==true end)
 if at then return true end
 pcall(function()
  for d in s.DockedTo do
   local kind=""; pcall(function() kind=tostring(d.Info.Type):lower() end)
   if kind:find("outpost") then at=true end
  end
 end)
 return at
end
local function alive(c) local ok=false; pcall(function() ok=c~=nil and not c.Removed and not c.IsDead and not c.IsIncapacitated end); return ok end
local function width(s) local w=1000; pcall(function() w=s.Borders.Width end); return w end
local function height(s) local h=600; pcall(function() h=s.Borders.Height end); return h end
local function speed(s) local v=0; pcall(function() v=s.Velocity.Length() end); return v end
local function idOf(x) local s=""; pcall(function() s=tostring(x.Prefab.Identifier) end); return s end
local function isOurs(m) return idOf(m):find("^ae_raiders")~=nil end
-- 1.15.30 renamed PirateMission to SubmarineEncounterMission. Pirate encounters use type="Pirate".
local function vanillaPirate(m)
 if m==nil or isOurs(m) then return false end
 local t=""
 pcall(function() t=tostring(m.Prefab.Type) end)
 if t=="" then pcall(function() t=tostring(m.Type) end) end
 if t=="Pirate" then return true end
 return tostring(m):find("PirateMission")~=nil
end

-- ---------- 1. unlocking the hidden mission on routes (at an outpost) ----------
local rolled={}
local function campaign() local c=nil; pcall(function() c=Game.GameSession.Campaign end); return c end
local function prefabById(id)
 local found=nil
 pcall(function()
  local MP=static("Barotrauma.MissionPrefab")
  for p in MP.Prefabs do if tostring(p.Identifier)==id then found=p end end
 end)
 return found
end
local function syncMap(camp)
 if not SERVER then return end
 pcall(function()
  local NF=enum("Barotrauma.MultiPlayerCampaign+NetFlags")
  camp.IncrementLastUpdateIdForFlag(NF.MapAndMissions)
 end)
end
-- Does this route already have a mission with its own enemy submarine (ours or a vanilla pirate one)?
local function routeTaken(loc,other)
 local taken=false
 pcall(function()
  for m in loc.AvailableMissions do
   local onRoute=false
   pcall(function() onRoute=m.Locations[1]==other or m.Locations[0]==other end)
   if onRoute and (isOurs(m) or vanillaPirate(m)) then taken=true end
  end
 end)
 return taken
end
local function usedPrefabs(loc)
 local used={}
 pcall(function() for m in loc.AvailableMissions do used[idOf(m)]=true end end)
 return used
end
function R.UnlockAround(force)
 local camp=campaign()
 if not camp then return 0,"no campaign" end
 local loc=nil; pcall(function() loc=camp.Map.CurrentLocation end)
 if not loc then return 0,"no location" end
 local key=tostring(loc)..tostring(loc.MapPosition)
 if rolled[key] and not force then return 0,"already rolled here" end
 local grace=false
 if not force then local x=tuning(); if x and x.InGrace and x.InGrace() then grace=true end end
 rolled[key]=true
 local added=0
 local conns={}
 pcall(function() for c in loc.Connections do conns[#conns+1]=c end end)
 for _,conn in ipairs(conns) do
  local other=nil; pcall(function() other=conn.OtherLocation(loc) end)
  local roll=raidChance()*(grace and 0.5 or 1)
  if other and not routeTaken(loc,other) and (force or math.random()<roll) then
   local diff=30; pcall(function() diff=conn.LevelData.Difficulty end)
   local want=diff<30 and 1 or (diff<60 and 2 or 3)
   if R.preset=="nightmare" then want=math.min(3,want+1) end
   local used=usedPrefabs(loc)
   local order={want,want==1 and 2 or want-1,want==3 and 1 or 3}
   for _,i in ipairs(order) do
    local id=PREFABS[i]
    if not used[id] then
     local p=prefabById(id)
     if p then
      local ok,err=pcall(function() loc.UnlockMission(p,conn) end)
      if ok then added=added+1; log("unlocked "..id.." on the route to "..tostring(other.DisplayName)) else log("unlock failed: "..tostring(err)) end
     end
     break
    end
   end
  end
 end
 if added>0 then syncMap(camp) end
 return added,"ok"
end

-- ---------- 2. the raid in the level ----------
local st={}
local function reset() st={phase="none",crew={},boarders={},ignore={},items={},lights={}} end
reset()
local function ourMission()
 local mine,other=nil,false
 pcall(function()
  for m in Game.GameSession.Missions do
   if isOurs(m) then mine=m elseif vanillaPirate(m) then other=true end
  end
 end)
 return mine,other
end
local function findSub(mission)
 local want=nil
 pcall(function() want=tostring(mission.EnemySubmarineInfo.Name) end)
 local s=nil
 pcall(function()
  for x in Submarine.Loaded do
   if x~=main() then
    local name,ty,team="","",""
    pcall(function() name=tostring(x.Info.Name); ty=tostring(x.Info.Type); team=tostring(x.TeamID) end)
    if not (team:find("Friendly") or team=="Team1") then
     if (want and name==want) or ty=="EnemySubmarine" or ty=="5" then s=x end
    end
   end
  end
 end)
 return s
end
function R.Owns(s) return st.sub~=nil and s==st.sub and st.phase~="none" end
function R.Phase() return st.phase end
local function steeringOf(s)
 if st.steering then return st.steering end
 pcall(function()
  for _,item in ipairs(AdaptiveEuropaSP.List(Item.ItemList)) do
   if item.Submarine==s then
    local comp=item.GetComponentString("Steering")
    if comp then st.steering=comp; return end
   end
  end
 end)
 return st.steering
end
local function collect()
 local s=st.sub
 st.crew={}; st.items={}; st.lights={}; st.ignore={}
 pcall(function()
  for _,c in ipairs(AdaptiveEuropaSP.List(Character.CharacterList)) do
   if c.IsHuman and c.Submarine==s and alive(c) then
    local captain=false; pcall(function() captain=c.AIController.ShipCommandManager~=nil end)
    st.crew[#st.crew+1]={c=c,captain=captain}
   end
  end
 end)
 pcall(function()
  for _,item in ipairs(AdaptiveEuropaSP.List(Item.ItemList)) do
   if item.Submarine==s then
    if item.AiTarget then st.items[#st.items+1]=item.AiTarget end
    local l=nil; pcall(function() l=item.GetComponentString("LightComponent") end)
    if l then st.lights[#st.lights+1]=l end
   end
  end
 end)
 pcall(function() if s.AiTarget then st.items[#st.items+1]=s.AiTarget end end)
 for _,t in ipairs(st.items) do st.ignore[t]=true end
 for _,e in ipairs(st.crew) do pcall(function() st.ignore[e.c.AiTarget]=true end) end
 log(string.format("raider sub %s: crew %d, ai targets %d, lights %d",tostring(s.Info.Name),#st.crew,#st.items,#st.lights))
end
local function hullDamage(s)
 local h=0
 pcall(function() for _,w in ipairs(AdaptiveEuropaSP.List(Structure.WallList)) do if w.Submarine==s then for i=0,w.SectionCount-1 do h=h+w.SectionDamage(i) end end end end)
 return h
end
-- the point beside our submarine where they want to be
local function sidePoint()
 local m,s=main(),st.sub
 local side=st.side or 1
 local gap=width(m)/2+width(s)/2+260
 return Vector2(m.WorldPosition.X+side*gap,m.WorldPosition.Y+(st.dy or 0))
end
local function gapTo()
 local m,s=main(),st.sub
 local dx=math.abs(s.WorldPosition.X-m.WorldPosition.X)-(width(m)+width(s))/2
 local dy=math.abs(s.WorldPosition.Y-m.WorldPosition.Y)-(height(m)+height(s))/2
 return math.max(dx,dy)
end
-- the last 150 m: the autopilot stops short of a moving target, so they glide in under our control
local function glide()
 local m,s=main(),st.sub
 if not m or not s then return end
 if dist(m.WorldPosition,s.WorldPosition)>15000 then return end
 pcall(function()
  local target=sidePoint()
  local dx,dy=(target.X-s.WorldPosition.X)/100,(target.Y-s.WorldPosition.Y)/100
  local l=math.sqrt(dx*dx+dy*dy)
  local sp=math.min(3.5,l*.35)
  local mv=m.PhysicsBody.LinearVelocity
  local want=Vector2(mv.X+(l>0 and dx/l*sp or 0),mv.Y+(l>0 and dy/l*sp or 0))
  local v=s.PhysicsBody.LinearVelocity
  s.PhysicsBody.LinearVelocity=Vector2(v.X+(want.X-v.X)*.08,v.Y+(want.Y-v.Y)*.08)
 end)
end
local function setPhase(p,why) if st.phase~=p then log("phase "..st.phase.." -> "..p..(why and (" ("..why..")") or "")); st.phase=p; st.phaseAt=now() end end

-- weld the two subs together (both move as one body); falls back to velocity matching
local function clampOn()
 local m,s=main(),st.sub
 local ok,err=pcall(function()
  local JF=static("FarseerPhysics.Dynamics.Joints.JointFactory")
  local GM=static("Barotrauma.GameMain")
  local a,b=m.PhysicsBody.FarseerBody,s.PhysicsBody.FarseerBody
  local mid=ConvertUnits.ToSimUnits(Vector2((m.WorldPosition.X+s.WorldPosition.X)/2,(m.WorldPosition.Y+s.WorldPosition.Y)/2))
  st.joint=JF.CreateWeldJoint(GM.World,a,b,mid,mid,true)
  pcall(function() st.joint.FrequencyHz=1.0 end)
  pcall(function() st.joint.CollideConnected=false end)
 end)
 if not ok then log("weld failed, following instead: "..tostring(err)); st.joint=nil end
 st.offset=Vector2(s.WorldPosition.X-m.WorldPosition.X,s.WorldPosition.Y-m.WorldPosition.Y)
end
local function unclamp()
 if st.joint then
  pcall(function() static("Barotrauma.GameMain").World.Remove(st.joint) end)
  st.joint=nil
 end
 st.offset=nil
end
local function wrecked(s)
 if not s or s.Removed then return true end
 local dead=false
 pcall(function()
  local ty=tostring(s.Info.Type):lower()
  if ty:find("wreck") then dead=true end
 end)
 pcall(function() if s.SubBody==nil then dead=true end end)
 return dead
end
local function anyRaiderAlive()
 local n=0
 pcall(function()
  for _,c in ipairs(AdaptiveEuropaSP.List(Character.CharacterList)) do
   if c.IsHuman and alive(c) and c.TeamID~=CharacterTeamType.Team1 then
    if st.boarders[c] or c.Submarine==st.sub then n=n+1 end
   end
  end
 end)
 for _,e in ipairs(st.crew or {}) do if alive(e.c) then n=n+1 end end
 return n>0
end
local function beginRetreat(why)
 if st.phase=="none" then unclamp(); return end
 if st.phase~="retreat" then
  chat(T("[Радио] ","[Radio] ")..T("Их лодка отцепляется…","Their submarine is letting go…"))
  setPhase("retreat",why or "beaten")
 end
 unclamp()
end
local function follow()
 if st.joint or not st.offset then return end
 pcall(function()
  local m,s=main(),st.sub
  local want=Vector2(m.WorldPosition.X+st.offset.X,m.WorldPosition.Y+st.offset.Y)
  local mv=m.PhysicsBody.LinearVelocity
  local ex,ey=(want.X-s.WorldPosition.X)/100,(want.Y-s.WorldPosition.Y)/100
  s.PhysicsBody.LinearVelocity=Vector2(mv.X+ex*.8,mv.Y+ey*.8)
 end)
end
-- cut a hole in our hull on the side where they clamped; returns the breach point and a point inside
local function breach()
 local m,s=main(),st.sub
 local best,bw,bi=1e12,nil,nil
 pcall(function()
  for _,w in ipairs(AdaptiveEuropaSP.List(Structure.WallList)) do
   if w.Submarine==m and w.HasBody and not w.IsPlatform then
    for i=0,w.SectionCount-1 do
     local p=w.SectionPosition(i,true)
     local d=dist(p,s.WorldPosition)
     if d<best then best,bw,bi=d,w,i end
    end
   end
  end
 end)
 if not bw then return nil end
 local p=bw.SectionPosition(bi,true)
 for _,i in ipairs({bi,bi-1,bi+1}) do
  if i>=0 and i<bw.SectionCount then pcall(function() bw.AddDamage(i,bw.MaxHealth*3,nil,true,false) end) end
 end
 local cx,cy=m.WorldPosition.X-p.X,m.WorldPosition.Y-p.Y
 local l=math.max(1,math.sqrt(cx*cx+cy*cy)); cx,cy=cx/l,cy/l
 st.breachAt=p
 st.outside=Vector2(p.X-cx*140,p.Y-cy*140)
 -- A fixed step toward the sub centre often lands inside the wall itself. Walk until a room is there.
 local inside=nil
 for step=120,1400,80 do
  local spot=Vector2(p.X+cx*step,p.Y+cy*step)
  local hull=nil
  pcall(function() hull=Hull.FindHull(spot,nil,true) end)
  if hull and hull.Submarine==m then inside=hull.WorldPosition; break end
 end
 st.inside=inside
 return p
end
-- A hole on the left or the right of our hull. Returns the water point, a room inside, and a stand-off point further out.
local function cutSide(side)
 local m=main(); if not m then return nil,nil,nil end
 local best,bw,bi=side>0 and -1e12 or 1e12,nil,nil
 pcall(function()
  for _,w in ipairs(AdaptiveEuropaSP.List(Structure.WallList)) do
   if w.Submarine==m and w.HasBody and not w.IsPlatform then
    for i=0,w.SectionCount-1 do
     local p=w.SectionPosition(i,true)
     if (side>0 and p.X>best) or (side<0 and p.X<best) then best,bw,bi=p.X,w,i end
    end
   end
  end
 end)
 if not bw then return nil,nil,nil end
 local p=bw.SectionPosition(bi,true)
 for _,i in ipairs({bi,bi-1,bi+1}) do
  if i>=0 and i<bw.SectionCount then pcall(function() bw.AddDamage(i,bw.MaxHealth*3,nil,true,false) end) end
 end
 local q=m.WorldPosition
 local cx,cy=p.X-q.X,p.Y-q.Y
 local l=math.max(1,math.sqrt(cx*cx+cy*cy)); cx,cy=cx/l,cy/l
 local inside=nil
 for step=120,1400,80 do
  local spot=Vector2(p.X-cx*step,p.Y-cy*step)
  local hull=nil
  pcall(function() hull=Hull.FindHull(spot,nil,true) end)
  if hull and hull.Submarine==m then inside=hull.WorldPosition; break end
 end
 local outside=Vector2(p.X+cx*160,p.Y+cy*160)
 local hold=Vector2(p.X+cx*780,p.Y+cy*780)
 return outside,inside,hold
end
local function armGrenade(c)
 pcall(function()
  local gun=ItemPrefab.GetItemPrefab("grenadelauncher")
  local ammo=ItemPrefab.GetItemPrefab("40mmgrenade")
  if not gun then return end
  Entity.Spawner.AddItemToSpawnQueue(gun,c.Inventory,nil,nil,function(it)
   pcall(function() c.Inventory.TryPutItem(it,c,{InvSlotType.RightHand}) end)
   if ammo then for _=1,4 do pcall(function() Entity.Spawner.AddItemToSpawnQueue(ammo,it.OwnInventory,nil,nil,function() end) end) end end
  end)
 end)
end
local function friendInWay(c,target)
 if not target then return false end
 local blocked=false
 pcall(function()
  local a,b=c.WorldPosition,target.WorldPosition
  local abx,aby=b.X-a.X,b.Y-a.Y
  local ab2=abx*abx+aby*aby
  for _,h in ipairs(AdaptiveEuropaSP.List(Character.CharacterList)) do
   if h~=c and h~=target and alive(h) and h.IsHuman and h.TeamID~=CharacterTeamType.Team1 then
    local p=h.WorldPosition
    if dist(p,b)<260 then blocked=true end
    if ab2>1 then
     local u=math.max(0,math.min(1,((p.X-a.X)*abx+(p.Y-a.Y)*aby)/ab2))
     local dx,dy=p.X-(a.X+abx*u),p.Y-(a.Y+aby*u)
     if dx*dx+dy*dy<200*200 and dist(p,a)>100 then blocked=true end
    end
   end
  end
 end)
 return blocked
end
local function perSide()
 if R.preset=="easy" then return 1 end
 return 2
end
local function giveSuit(c)
 pcall(function()
  local suitP=ItemPrefab.GetItemPrefab("divingsuit")
  local tankP=ItemPrefab.GetItemPrefab("oxygentank")
  Entity.Spawner.AddItemToSpawnQueue(suitP,c.Inventory,nil,nil,function(it)
   pcall(function() c.Inventory.TryPutItem(it,c,{InvSlotType.OuterClothes}) end)
   pcall(function() Entity.Spawner.AddItemToSpawnQueue(tankP,it.OwnInventory,nil,nil,function() end) end)
  end)
 end)
end
local function nearestCrew(c)
 local best,bd=nil,1e12
 pcall(function()
  for _,h in ipairs(AdaptiveEuropaSP.List(Character.CharacterList)) do
   if h.IsHuman and alive(h) and h.TeamID==CharacterTeamType.Team1 then
    local d=dist(h.WorldPosition,c.WorldPosition)
    if d<bd then best,bd=h,d end
   end
  end
 end)
 return best
end
local function attackCrew(c)
 local target=nearestCrew(c)
 if not target then return end
 pcall(function()
  local om=c.AIController.ObjectiveManager
  local mode=enum("Barotrauma.AIObjectiveCombat+CombatMode").Offensive
  local Ctor=static("Barotrauma.AIObjectiveCombat",true)
  om.AddObjective(Ctor(c,target,mode,om,10))
 end)
end
local function startBoarding()
 local list={}
 for _,e in ipairs(st.crew) do if not e.captain and alive(e.c) then list[#list+1]=e.c end end
 if #list==0 then log("no boarders"); setPhase("hold","no crew"); return end
 st.boarders={}
 local index=1
 local n=perSide()
 for _,side in ipairs({-1,1}) do
  local outside,inside,hold=cutSide(side)
  if outside and index<=#list then
   for k=1,n do
    local c=list[index]
    if not c then break end
    index=index+1
    giveSuit(c)
    local grenade=k==1
    local pos=grenade and (hold or outside) or outside
    pcall(function() c.TeleportTo(Vector2(pos.X,pos.Y+(k-1)*80)) end)
    st.boarders[c]={state=grenade and "range" or "cross",at=now(),inside=inside,hold=hold or outside,side=side}
    if grenade then armGrenade(c) end
   end
  end
 end
 if next(st.boarders)==nil then log("no wall to cut"); setPhase("hold","no wall"); return end
 chat(T("[Радио] ","[Radio] ")..T("Корпус режут с двух бортов. С дистанции бьют из гранатомётов, остальные лезут внутрь.","They are cutting both sides. Grenades from a distance, the rest are coming in."))
 setPhase("board","both sides")
end

-- ---------- 3. hooks ----------
local function activate()
 local mine,other=ourMission()
 if not mine or other then return false end
 local s=findSub(mine)
 if not s then return false end
 st.sub=s; st.mission=mine; st.home=s.WorldPosition; st.started=now()
 collect()
 if #st.crew==0 then return false end
 st.dmg=hullDamage(s)
 st.side=(s.WorldPosition.X>=main().WorldPosition.X) and 1 or -1
 for _,l in ipairs(st.lights) do pcall(function() l.IsOn=false end) end
 setPhase("lurk","round start")
 return true
end
Hook.Add("roundStart","AdaptiveEuropa.Raiders.Start",guard(function()
 reset(); st.scanUntil=now()+60
 local outpost=false; pcall(function() outpost=Level.IsLoadedOutpost==true end)
 if outpost and cfg.enabled then pcall(R.UnlockAround,false) end
end))
Hook.Add("roundEnd","AdaptiveEuropa.Raiders.End",function() pcall(unclamp); reset() end)

local nextTick=0
Hook.Add("think","AdaptiveEuropa.Raiders.Think",guard(function()
 local t=now()
 -- every frame: the creatures do not see the raiders
 if st.phase~="none" then
  for target in pairs(st.ignore) do pcall(function() target.InDetectable=true end) end
  if st.phase=="clamp" or st.phase=="board" or st.phase=="hold" then follow()
  elseif st.phase=="approach" then glide() end
 end
 if t<nextTick then return end
 nextTick=t+.5
 if st.phase=="none" then
  if st.scanUntil and t<st.scanUntil and not activate() then return end
  st.scanUntil=nil
  return
 end
 local m,s=main(),st.sub
 if not m then unclamp(); reset(); return end
 if not s or wrecked(s) then beginRetreat("sub gone"); reset(); return end
 if (st.phase=="clamp" or st.phase=="board" or st.phase=="hold" or st.phase=="fight") and not anyRaiderAlive() then
  beginRetreat("crew dead")
 end
 -- new crew members (respawned/spawned late) are hidden too
 for _,e in ipairs(st.crew) do pcall(function() st.ignore[e.c.AiTarget]=true end) end
 -- shot at before they arrived: stealth is over
 if not st.revealed and (st.phase=="lurk" or st.phase=="approach") then
  local h=hullDamage(s)
  if st.dmg and h>st.dmg+100 and st.playerShot and t-st.playerShot<5 then
   st.revealed=true
   chat(T("[Радио] ","[Radio] ")..T("Эта лодка в темноте — пираты! Они нас заметили!","That submarine in the dark — pirates! They have seen us!"))
   setPhase("fight","revealed")
  end
  st.dmg=math.min(h,st.dmg or h)
 end
 local d=dist(m.WorldPosition,s.WorldPosition)
 if st.phase=="lurk" then
  local x=tuning()
  local onlyStopped=x and x.RaidOnlyStopped and x.RaidOnlyStopped()
  local allowOutpost=not x or not x.RaidAtOutpost or x.RaidAtOutpost()
  local wait=math.min(cfg.minDelay,15)
  local coming=not onlyStopped or (speed(m)<1.2 and d<math.max(cfg.stopTrigger,40000))
  if t-st.started>=wait and coming and (allowOutpost or not atOutpost(m)) then
   st.side=(s.WorldPosition.X>=m.WorldPosition.X) and 1 or -1
   for _,l in ipairs(st.lights) do pcall(function() l.IsOn=true end) end
   pcall(function() if s.AiTarget then s.AiTarget.SonarLabel=T("чужая лодка","enemy sub") end end)
   chat(T("[Радио] ","[Radio] ")..T("Чужая лодка на сонаре. Идёт на нас и открывает огонь.","An enemy submarine on sonar. It is coming in and opening fire."))
   setPhase("approach",string.format("%.0fm away",d/100))
  end
 elseif st.phase=="approach" then
  if gapTo()<420 and dist(s.WorldPosition,sidePoint())<1600 then
   clampOn()
   chat(T("[Радио] ","[Radio] ")..T("Глухой удар по борту… Что-то вцепилось в корпус!","A heavy thud on the side… something has clamped onto the hull!"))
   setPhase("clamp","alongside")
  elseif t-st.phaseAt>300 and d>cfg.stopTrigger then
   setPhase("lurk","lost us")
  end
 elseif st.phase=="clamp" then
  if t-st.phaseAt>4 then startBoarding() end
 elseif st.phase=="board" then
  local left=0
  for c,b in pairs(st.boarders) do
   if alive(c) then
    left=left+1
    if b.state=="cross" then
     local goal=b.inside or st.inside
     local inside=false; pcall(function() inside=c.CurrentHull~=nil and c.CurrentHull.Submarine==m end)
     if inside then b.state="in"; attackCrew(c)
     elseif t-b.at>20 and goal then
      local hull=nil
      pcall(function() hull=Hull.FindHull(goal,nil,true) end)
      if hull and hull.Submarine==m then pcall(function() c.TeleportTo(goal) end); b.state="in"; attackCrew(c) end
     end
    elseif b.state=="range" then
     local target=nearestCrew(c)
     local tooClose=target and dist(c.WorldPosition,target.WorldPosition)<520
     if target and not tooClose and not friendInWay(c,target) and dist(c.WorldPosition,target.WorldPosition)<1400 then
      if t-(b.retarget or 0)>6 then b.retarget=t; attackCrew(c) end
     end
    elseif b.state=="in" and t-(b.retarget or 0)>15 then b.retarget=t; attackCrew(c) end
   end
  end
  if left==0 and (next(st.boarders)~=nil or not anyRaiderAlive()) then
   beginRetreat("boarders dead")
  end
 elseif st.phase=="retreat" then
  if st.joint or st.offset then unclamp() end
 end
end))

-- their autopilot: hold in the dark, then come alongside; never ram while sneaking
pcall(function()
 Hook.Patch("AdaptiveEuropa.Raiders.Navigation","Barotrauma.ShipCommandManager","UpdateNavigation",{"System.Single"},function(scm,p)
  if not cfg.enabled or failed or st.phase=="none" or st.phase=="fight" then return end
  local own=nil; pcall(function() own=scm.CommandedSubmarine end)
  if own~=st.sub then return end
  local steering=steeringOf(st.sub)
  if not steering then return end
  pcall(function() steering.AIRamTimer=0 end)
  local target=nil
  if st.phase=="lurk" then target=st.home
  elseif st.phase=="approach" then target=sidePoint()
  elseif st.phase=="retreat" then target=st.home end
  if target then
   pcall(function() steering.AITacticalTarget=target end)
   pcall(function() steering.PosToMaintain=target; steering.MaintainPos=true; steering.AutoPilot=true end)
  end
 end,Hook.HookMethodType.After)
end)
-- their turrets stay silent unless the stealth is over
pcall(function()
 Hook.Patch("AdaptiveEuropa.Raiders.Turrets","Barotrauma.Items.Components.Turret","TryLaunch",function(instance,ptable)
  if st.phase=="none" or not st.sub then return end
  local own=nil; pcall(function() own=instance.Item.Submarine end)
  if own==main() then st.playerShot=now(); return end
  if st.phase=="lurk" and own==st.sub then ptable.PreventExecution=true; return false end
 end,Hook.HookMethodType.Before)
end)
-- the creatures never pick the raiders as a target
pcall(function()
 Hook.Patch("AdaptiveEuropa.Raiders.Unseen","Barotrauma.EnemyAIController","SelectTarget",{"Barotrauma.AITarget","System.Single"},function(ai,ptable)
  if st.phase=="none" then return end
  local target=ptable["target"]
  if target~=nil and st.ignore[target] then ptable.PreventExecution=true end
 end,Hook.HookMethodType.Before)
end)
-- boarders swim from the gap between the hulls into the breach
pcall(function()
 Hook.Patch("AdaptiveEuropa.Raiders.Swim","Barotrauma.HumanAIController","Update",{"System.Single"},function(ai,p)
  if st.phase~="board" then return end
  local c=ai.Character
  local b=st.boarders[c]
  if not b then return end
  local goal=nil
  if b.state=="cross" then goal=b.inside or st.inside
  elseif b.state=="range" then
   local target=nearestCrew(c)
   local tooClose=target and dist(c.WorldPosition,target.WorldPosition)<560
   if not target or tooClose or friendInWay(c,target) then goal=b.hold end
  end
  if not goal then return end
  local dx,dy=goal.X-c.WorldPosition.X,goal.Y-c.WorldPosition.Y
  local l=math.max(1,math.sqrt(dx*dx+dy*dy))
  pcall(function() c.AnimController.TargetMovement=Vector2(dx/l*2.5,dy/l*2.5) end)
 end,Hook.HookMethodType.After)
end)

-- ---------- 4. settings / console ----------
R.Get=function(k) if k=="raiders" then return cfg.enabled end end
R.Set=function(k,v) if k~="raiders" then return false end; cfg.enabled=v==true; if not cfg.enabled then pcall(unclamp); reset() end; return true end
R.Tune=function(preset)
 R.preset=preset
 cfg.chance=number(rr.chance,.3,0,1); cfg.boarders=number(rr.boarders,3,1,6)
 if preset=="easy" then cfg.chance=0.4; cfg.boarders=2
 elseif preset=="hard" then cfg.chance=0.85; cfg.boarders=math.min(6,cfg.boarders+1)
 elseif preset=="nightmare" then cfg.chance=0.95; cfg.boarders=math.min(6,cfg.boarders+2)
 else cfg.chance=0.75 end
 return true
end
function R.Status()
 local alive_=0; for _,e in ipairs(st.crew or {}) do if alive(e.c) then alive_=alive_+1 end end
 local d="-"; pcall(function() d=string.format("%.0fm",dist(main().WorldPosition,st.sub.WorldPosition)/100) end)
 return string.format("enabled=%s failed=%s phase=%s sub=%s dist=%s crew=%d chance=%.2f boarders=%d joint=%s",
  tostring(cfg.enabled),tostring(failed),st.phase,st.sub and tostring(st.sub.Info.Name) or "-",d,alive_,cfg.chance,cfg.boarders,tostring(st.joint~=nil))
end
local function run(args)
 local a=nil; pcall(function() a=args[1] end); if a==nil then pcall(function() a=args[0] end) end
 a=a and tostring(a):lower() or ""
 if a=="unlock" then local n,why=R.UnlockAround(true); return "unlocked on "..tostring(n).." route(s): "..tostring(why)
 elseif a=="go" then if st.sub then st.started=-1e9; setPhase("approach","console") end
 elseif a=="clamp" then if st.sub then clampOn(); setPhase("clamp","console") end
 elseif a=="board" then if st.sub then if not st.offset then clampOn() end; startBoarding() end
 elseif a=="release" then unclamp(); setPhase("retreat","console")
 elseif a=="scan" then reset(); st.scanUntil=now()+60
 elseif a=="debug" then cfg.debug=not cfg.debug end
 return R.Status()
end
R.Run=run
pcall(function()
 Game.RemoveCommand("ae_raiders")
 Game.AddCommand("ae_raiders","Adaptive Europa: raiders (ae_raiders [unlock|scan|go|clamp|board|release|debug])",function(args) print("[AE Raiders] "..tostring(run(args))) end,nil,false)
 if AdaptiveEuropaSP and AdaptiveEuropaSP.AssignExec then AdaptiveEuropaSP.AssignExec("ae_raiders",function(client,cursor,args) print("[AE Raiders] "..tostring(run(args))) end) end
end)
R.Snapshot=function() return {enabled=cfg.enabled,failed=failed} end
