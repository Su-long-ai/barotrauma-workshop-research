local ROOT="LocalMods/QYZ_OMEGA_R41_SEVERE_BREACH_AI_PROBE/"
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function num(fn,d)local ok,v=pcall(fn);if not ok then return d or -999 end;local n=tonumber(v);return n or d or -999 end
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function rel(a,b)local ok,p=pcall(function()return a.WorldPosition-b.WorldPosition end);if not ok then return nil,nil end;return p.X,p.Y end
local function water(h)local v=num(function()return h.Volume end,0);local q=num(function()return h.WaterVolume end,0);return v>0 and q*100/v or num(function()return h.WaterPercentage end,0)end
local function nearestHull(sub,target)
 local best=nil;local bd=1e30
 for h in Hull.HullList do
  if h.Submarine==sub then
   local dx,dy=rel(h,target)
   if dx then local d=dx*dx+dy*dy;if d<bd then bd=d;best=h end end
  end
 end
 return best,bd
end
local function pickD1Wall(sub)
 local best=nil;local bh=nil;local bd=1e30
 for s in Structure.WallList do
  if s.Submarine==sub and ident(s)=="dlcshellcurve1" then
   local sc=num(function()return s.SectionCount end,0)
   if sc>0 then
    local h,d=nearestHull(sub,s);local rn=h and val(function()return h.RoomName end)or""
    if string.find(rn,"QYZ D1 ",1,true)==1 and d<bd then best=s;bh=h;bd=d end
   end
  end
 end
 return best,bh,bd
end
local function bots(sub)
 local a={}
 for c in Character.CharacterList do
  local ok=false
  pcall(function()ok=(c~=nil and not c.IsDead and c.Submarine==sub and c.AIController~=nil and c.TeamID==CharacterTeamType.Team1)end)
  if ok then a[#a+1]=c end
 end
 return a
end
local function pumps(sub,h)
 local a={}
 for it in Item.ItemList do
  if it.Submarine==sub and it.CurrentHull==h then
   local p=nil;pcall(function()p=it.GetComponentString("Pump")end)
   if p then a[#a+1]={it=it,p=p}end
  end
 end
 return a
end
local peakWater=0
local repairElapsed=nil
local function snap(label,h,wall,sec,bs,ps,elapsed)
 local w=water(h);if w>peakWater then peakWater=w end
 add(label.."_water",w);add(label.."_damage",num(function()return wall.SectionDamage(sec)end,-1));add(label.."_leak",val(function()return wall.SectionIsLeaking(sec)end))
 local flow=0;local powered=0
 for i,x in ipairs(ps)do
  local f=num(function()return x.p.CurrFlow end,0);flow=flow+math.abs(f)
  local v=num(function()return x.p.Voltage end,-1);if v>=0.3 then powered=powered+1 end
  add(label.."_pump"..i.."_id",x.it.ID);add(label.."_pump"..i.."_flow",f);add(label.."_pump"..i.."_voltage",v);add(label.."_pump"..i.."_on",val(function()return x.p.IsOn end))
 end
 add(label.."_pump_flow_total",flow);add(label.."_pumps_powered",powered)
 local alive=0;local equipped=0;local d1=0
 for i,c in ipairs(bs)do
  if not c.IsDead then alive=alive+1 end
  local di=nil;pcall(function()di=c.Inventory.FindItemByTag(Identifier("deepdiving"),true)end)
  if di and val(function()return c.HasEquippedItem(di)end)=="true" then equipped=equipped+1 end
  local room=val(function()return c.CurrentHull and c.CurrentHull.RoomName end)
  if string.find(room,"QYZ D1 ",1,true)==1 then d1=d1+1 end
  add(label.."_bot"..i.."_name",val(function()return c.Name end));add(label.."_bot"..i.."_job",val(function()return c.Info.Job.Prefab.Identifier.Value end));add(label.."_bot"..i.."_dead",val(function()return c.IsDead end));add(label.."_bot"..i.."_hull",room);add(label.."_bot"..i.."_objective",val(function()return c.AIController.ObjectiveManager.CurrentObjective end));add(label.."_bot"..i.."_deep_equipped",di and val(function()return c.HasEquippedItem(di)end) or "false")
 end
 add(label.."_alive",alive);add(label.."_deep_equipped",equipped);add(label.."_bots_in_d1",d1);add(label.."_elapsed",elapsed);write()
end
Hook.Add("roundStart","qyz.r41.severe.breach.ai",function()
 File.Write(ROOT.."roundstart.txt","roundStart\n")
 Timer.Wait(function()
  local sub=Submarine.MainSub;if not sub then add("error","no_sub");write();return end
  pcall(function()sub.EnableMaintainPosition()end)
  local wall,h,dist=pickD1Wall(sub);local bs=bots(sub)
  if not wall or not h or #bs==0 then add("error","setup_missing");write();return end
  local sec=math.min(4,math.max(0,num(function()return wall.SectionCount end,1)-1));local ps=pumps(sub,h)
  add("sub",sub.Info.Name);add("room",val(function()return h.RoomName end));add("wall",wall.ID);add("section",sec);add("wall_dist",dist);add("bots",#bs);add("pumps",#ps)
  pcall(function()h.WaterVolume=0 end)
  wall.SetDamage(sec,wall.MaxHealth*0.95,nil,true,false,false,false)
  local fix=OrderPrefab.Prefabs[Identifier("fixleaks")];local ordered=0
  if fix then for _,c in ipairs(bs)do local ok=pcall(function()c.SetOrder(Order(fix,h,nil,nil).WithManualPriority(3),true,false,true)end);if ok then ordered=ordered+1 end end end
  add("ordered",ordered);snap("t0",h,wall,sec,bs,ps,0)
  local elapsed=0
  local done=false
  local function poll()
   if done then return end
   elapsed=elapsed+0.5
   local damage=num(function()return wall.SectionDamage(sec)end,999)
   local leak=val(function()return wall.SectionIsLeaking(sec)end)=="true"
   local w=water(h);if w>peakWater then peakWater=w end
   if (not leak or damage<5) and not repairElapsed then repairElapsed=elapsed end
   if elapsed>=60 then
    done=true
    snap("final",h,wall,sec,bs,ps,elapsed)
    local alive=0;for _,c in ipairs(bs)do if not c.IsDead then alive=alive+1 end end
    local finalDamage=num(function()return wall.SectionDamage(sec)end,999);local finalLeak=val(function()return wall.SectionIsLeaking(sec)end)=="true"
    add("repair_elapsed",repairElapsed or -1);add("peak_water",peakWater);add("final_damage",finalDamage);add("final_leak",finalLeak);add("final_alive",alive)
    add("PASS",#ps>=3 and repairElapsed~=nil and repairElapsed<=45 and peakWater<50 and not finalLeak and finalDamage<5 and alive==#bs);write();return
   end
   Timer.Wait(poll,500)
  end
  for _,m in ipairs({{5,5000},{10,10000},{15,15000},{20,20000},{30,30000},{45,45000}})do local lab="t"..m[1];Timer.Wait(function()snap(lab,h,wall,sec,bs,ps,m[1])end,m[2])end
  Timer.Wait(poll,500)
 end,8000)
end)
