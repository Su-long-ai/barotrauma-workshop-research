local ROOT="LocalMods/QYZ_OMEGA_R52_MINIMAL_DENSE_COMBINED/"
File.Write(ROOT.."boot.txt","r52-minimal-dense-z3-z4-v1\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function num(fn,d)local ok,v=pcall(fn);if not ok then return d or -999 end;local n=tonumber(v);return n or d or -999 end
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end
local function rel(a,b)local ok,p=pcall(function()return a.WorldPosition-b.WorldPosition end);if not ok then return nil,nil end;return p.X,p.Y end
local function findHull(sub,name)for h in Hull.HullList do if h.Submarine==sub and val(function()return h.RoomName end)==name then return h end end end
local function nearestHull(sub,target)local best=nil;local bd=1e30;for h in Hull.HullList do if h.Submarine==sub then local dx,dy=rel(h,target);if dx then local d=dx*dx+dy*dy;if d<bd then bd=d;best=h end end end end;return best,bd end
local function targetWall(sub,z4)
 local best=nil;local bd=1e30;local n=0
 for s in Structure.WallList do
  if s.Submarine==sub and ident(s)=="dlcshellcurve1" then
   local h,d=nearestHull(sub,s);local rn=h and val(function()return h.RoomName end) or "nil"
   if rn=="QYZ D1 Command / Medical Z4" then
    n=n+1; local x,y=rel(s,sub);add("z4wall_candidate"..n.."_id",s.ID);add("z4wall_candidate"..n.."_dist",d);add("z4wall_candidate"..n.."_relx",x);add("z4wall_candidate"..n.."_rely",y);add("z4wall_candidate"..n.."_sections",num(function()return s.SectionCount end,0))
    if d<bd then bd=d;best=s end
   end
  end
 end
 add("z4wall_candidates",n);return best,bd
end
local function bots(sub)local a={};for c in Character.CharacterList do local ok=false;pcall(function()ok=(c and not c.IsDead and c.Submarine==sub and c.AIController~=nil and c.TeamID==CharacterTeamType.Team1)end);if ok then a[#a+1]=c end end;return a end
local function room(c)return val(function()return c.CurrentHull and c.CurrentHull.RoomName end)end
local function hasWelder(c)local it=nil;pcall(function()it=c.Inventory.FindItemByTag(Identifier("weldingequipment"),true)end);return it~=nil end
local function itemIdent(it)return val(function()return it.Prefab.Identifier.Value end)end
local function findSuit(sub)for it in Item.ItemList do local ok=false;pcall(function()ok=(it.Submarine==sub and it.HasTag(Identifier("deepdiving"))==true)end);if ok then return it end end end
local function equipSuit(c,suit)
 if not suit then return false,"nil_suit",-1 end
 local slot=-1;local cap=num(function()return c.Inventory.Capacity end,0)
 for i=0,cap-1 do local ok,st=pcall(function()return c.Inventory.SlotTypes[i]end);if ok and st==InvSlotType.OuterClothes then slot=i;break end end
 if slot<0 then return false,"no_outer_slot",slot end
 local ok,res=pcall(function()return c.Inventory.TryPutItem(suit,slot,true,false,c,true,false,true,false,false)end);pcall(function()suit.Equip(c)end)
 local eq=false;pcall(function()eq=c.HasEquippedItem(suit)end);return ok and eq,(ok and tostring(res) or tostring(res)),slot
end
local function suitTank(suit)local found=nil;pcall(function()for it in suit.ContainedItems do if itemIdent(it)=="oxygentank" and num(function()return it.Condition end,0)>0 then found=it;break end end end);return found end
local function ensureOxygen(sub,suit)
 local cur=suitTank(suit);if cur then return true,cur,"already" end
 local tank=nil;for it in Item.ItemList do local ok=false;pcall(function()ok=(it.Submarine==sub and itemIdent(it)=="oxygentank" and it.Condition>0)end);if ok then tank=it;break end end
 if not tank then return false,nil,"no_tank" end
 local inv=nil;pcall(function()inv=suit.OwnInventory end);if not inv then pcall(function()local ic=suit.GetComponentString("ItemContainer");inv=ic and ic.Inventory or nil end)end;if not inv then return false,tank,"no_suit_inventory" end
 local ok,res=pcall(function()return inv.TryPutItem(tank,0,true,false,nil,true,false,true,false,false)end);return ok and suitTank(suit)~=nil,tank,(ok and tostring(res)or tostring(res))
end
local function pickZ3BoundaryWaypoint(sub,z3,z4)
 local best=nil;local bd=1e30
 for wp in WayPoint.WayPointList do
  local ok=false;pcall(function()ok=(wp.Submarine==sub and wp.CurrentHull==z3)end)
  if ok then local dx,dy=rel(wp,z4);if dx then local d=dx*dx+dy*dy;if d<bd then bd=d;best=wp end end end
 end
 return best,bd
end
local function pathval(c,fn)return val(function()local p=c.AIController.PathSteering.CurrentPath;if not p then return nil end;return fn(p)end)end
local function gapInfo(prefix,c)
 local function one(node)
  if not node or not node.ConnectedGap then return "nil","nil","nil" end
  local g=node.ConnectedGap;local x,y=rel(g,Submarine.MainSub);return tostring(g.ID),tostring(x),tostring(y)
 end
 local cid,cx,cy=pathval(c,function(p)local a,b,d=one(p.CurrentNode);return a..","..b..","..d end):match("([^,]+),([^,]+),([^,]+)")
 local nid,nx,ny=pathval(c,function(p)local a,b,d=one(p.NextNode);return a..","..b..","..d end):match("([^,]+),([^,]+),([^,]+)")
 add(prefix.."_cgap",cid or "nil");add(prefix.."_cgap_x",cx or "nil");add(prefix.."_cgap_y",cy or "nil");add(prefix.."_ngap",nid or "nil");add(prefix.."_ngap_x",nx or "nil");add(prefix.."_ngap_y",ny or "nil")
end
local function snap(label,c,w,sec)
 add(label.."_room",room(c));add(label.."_current",val(function()return c.AIController.ObjectiveManager.CurrentObjective end));add(label.."_active",val(function()return c.AIController.ObjectiveManager.GetActiveObjective()end));add(label.."_forced",val(function()return c.AIController.ObjectiveManager.ForcedOrder end));add(label.."_damage",num(function()return w.SectionDamage(sec)end,-1));add(label.."_leak",val(function()return w.SectionIsLeaking(sec)end))
 add(label.."_node",pathval(c,function(p)return p.CurrentNode and p.CurrentNode.ID end));add(label.."_next",pathval(c,function(p)return p.NextNode and p.NextNode.ID end));add(label.."_node_hull",pathval(c,function(p)return p.CurrentNode and p.CurrentNode.CurrentHull and p.CurrentNode.CurrentHull.RoomName end));add(label.."_next_hull",pathval(c,function(p)return p.NextNode and p.NextNode.CurrentHull and p.NextNode.CurrentHull.RoomName end));gapInfo(label,c);write()
end
Hook.Add("roundStart","qyz.r52.minimal.dense.z3z4",function()
 File.Write(ROOT.."roundstart.txt","roundStart\n")
 Timer.Wait(function()
  local ok,err=pcall(function()
   local sub=Submarine.MainSub;local z3=sub and findHull(sub,"QYZ D1 Command / Medical Z3")or nil;local z4=sub and findHull(sub,"QYZ D1 Command / Medical Z4")or nil;local bs=sub and bots(sub)or{}
   add("sub",sub and sub.Info.Name or"nil");add("z3_runtime_id",z3 and z3.ID or"nil");add("z4_runtime_id",z4 and z4.ID or"nil");add("bots",#bs)
   if not sub or not z3 or not z4 or #bs==0 then add("error","setup_missing");add("PASS",false);write();return end
   local w,wd=targetWall(sub,z4);add("target_wall_runtime_id",w and w.ID or"nil");add("target_wall_dist",wd);if not w then add("error","no_z4_wall");add("PASS",false);write();return end
   local chosen=nil;for _,c in ipairs(bs)do if hasWelder(c)then chosen=c;break end end;if not chosen then chosen=bs[1]end;add("chosen",val(function()return chosen.Name end));add("chosen_welder",hasWelder(chosen))
   local suit=findSuit(sub);local sok,sres,sslot=equipSuit(chosen,suit);add("suit_ident",suit and itemIdent(suit)or"nil");add("suit_equip_ok",sok);add("suit_slot",sslot);if not sok then add("error","suit_equip_failed:"..sres);add("PASS",false);write();return end
   local ook,oxy,ores=ensureOxygen(sub,suit);add("oxygen_ok",ook);add("oxygen_ident",oxy and itemIdent(oxy)or"nil");add("oxygen_res",ores);if not ook then add("error","oxygen_failed");add("PASS",false);write();return end
   for _,c in ipairs(bs)do if c~=chosen then pcall(function()local h=c.CurrentHull or z3;local o=Order(OrderPrefab.Prefabs[Identifier("wait")],h,nil,nil).WithManualPriority(3);local x=c.AIController.SetForcedOrder(o);if x then x.Priority=1000 end end)end end
   local swp,swd=pickZ3BoundaryWaypoint(sub,z3,z4);add("start_wp_runtime_id",swp and swp.ID or "nil");add("start_wp_dist",swd);if swp then local sx,sy=rel(swp,sub);add("start_wp_relx",sx);add("start_wp_rely",sy)end
   if not swp then add("error","no_z3_boundary_waypoint");add("PASS",false);write();return end
   chosen.TeleportTo(swp.WorldPosition)
   Timer.Wait(function()
    add("pre_damage_room",room(chosen));if room(chosen)~="QYZ D1 Command / Medical Z3" then add("error","start_not_z3");add("PASS",false);write();return end
    local sec=0;add("target_sections",num(function()return w.SectionCount end,0));w.SetDamage(sec,math.max(35,w.MaxHealth*0.25),nil,true,false,false,false);add("initial_damage",num(function()return w.SectionDamage(sec)end,-1));add("initial_leak",val(function()return w.SectionIsLeaking(sec)end));add("start_room",room(chosen))
    local ok2,obj=pcall(function()local o=Order(OrderPrefab.Prefabs[Identifier("fixleaks")],z4,nil,nil).WithManualPriority(3);local x=chosen.AIController.SetForcedOrder(o);if x then x.Priority=1000 end;return x end);add("force_ok",ok2);add("force_ret",obj and tostring(obj)or"nil");if not ok2 or not obj then add("PASS",false);write();return end
    local tick=0;local reached=false;local repaired=false;local minDamage=1e9
    local function poll()
     tick=tick+1;pcall(function()if chosen.AIController.ObjectiveManager.ForcedOrder then chosen.AIController.ObjectiveManager.ForcedOrder.Priority=1000 end end);for _,c in ipairs(bs)do if c~=chosen then pcall(function()if c.AIController.ObjectiveManager.ForcedOrder then c.AIController.ObjectiveManager.ForcedOrder.Priority=1000 end end)end end
     if room(chosen)=="QYZ D1 Command / Medical Z4"then reached=true end;local dmg=num(function()return w.SectionDamage(sec)end,999);if dmg<minDamage then minDamage=dmg end;local leak=(val(function()return w.SectionIsLeaking(sec)end)=="true");if (not leak)or dmg<5 then repaired=true end
     if tick<=100 then snap("t"..tick,chosen,w,sec)end
     if repaired or tick>=100 then add("reached_z4",reached);add("repaired",repaired);add("elapsed",tick*0.5);add("min_damage",minDamage);add("final_damage",dmg);add("final_leak",leak);add("PASS",repaired and reached);snap("final",chosen,w,sec);write();return end
     Timer.Wait(poll,500)
    end;Timer.Wait(poll,500)
   end,700)
  end);if not ok then add("driver_exception",err);add("PASS",false);write()end
 end,8000)
end)
