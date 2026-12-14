local ROOT="LocalMods/QYZ_OMEGA_R40_AI_GEAR_EMERGENCY_PROBE/"
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function num(fn,d)local ok,v=pcall(fn);if not ok then return d or -999 end;local n=tonumber(v);return n or d or -999 end
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function rel(a,b)local ok,p=pcall(function()return a.WorldPosition-b.WorldPosition end);if not ok then return nil,nil end;return p.X,p.Y end
local function nearestHull(sub,target)
 local best=nil;local bd=1e30
 for h in Hull.HullList do if h.Submarine==sub then local dx,dy=rel(h,target);if dx then local d=dx*dx+dy*dy;if d<bd then bd=d;best=h end end end end
 return best,bd
end
local function pickD1Wall(sub)
 local best=nil;local bh=nil;local bd=1e30
 for s in Structure.WallList do
  if s.Submarine==sub and ident(s)=="dlcshellcurve1" then
   local sc=num(function()return s.SectionCount end,0)
   if sc>0 then
    local h,d=nearestHull(sub,s);local rn=h and val(function()return h.RoomName end) or ""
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
local function deep(c)local it=nil;pcall(function()it=c.Inventory.FindItemByTag(Identifier("deepdiving"),true)end);return it end
local function snap(label,bs,wall,sec)
 add(label.."_damage",num(function()return wall.SectionDamage(sec)end,-1))
 add(label.."_leak",val(function()return wall.SectionIsLeaking(sec)end))
 local eq=0;local alive=0
 for i,c in ipairs(bs)do
  local it=deep(c);if not c.IsDead then alive=alive+1 end
  local equipped=it and val(function()return c.HasEquippedItem(it)end)=="true"
  if equipped then eq=eq+1 end
  add(label.."_bot"..i.."_name",val(function()return c.Name end))
  add(label.."_bot"..i.."_job",val(function()return c.Info.Job.Prefab.Identifier.Value end))
  add(label.."_bot"..i.."_dead",val(function()return c.IsDead end))
  add(label.."_bot"..i.."_hull",val(function()return c.CurrentHull and c.CurrentHull.RoomName end))
  add(label.."_bot"..i.."_objective",val(function()return c.AIController.ObjectiveManager.CurrentObjective end))
  add(label.."_bot"..i.."_deep",it and ident(it) or "nil")
  add(label.."_bot"..i.."_equipped",equipped)
 end
 add(label.."_equipped",eq);add(label.."_alive",alive);write()
end
Hook.Add("roundStart","qyz.r40.ai.gear.emergency",function()
 File.Write(ROOT.."roundstart.txt","roundStart\n")
 Timer.Wait(function()
  local sub=Submarine.MainSub;if not sub then add("error","no_sub");write();return end
  pcall(function()sub.EnableMaintainPosition()end)
  local wall,th,dist=pickD1Wall(sub);local bs=bots(sub)
  add("sub",sub.Info.Name);add("bots",#bs);add("room",th and val(function()return th.RoomName end)or"nil");add("wall",wall and wall.ID or"nil");add("wall_dist",dist)
  local suits=0
  for it in Item.ItemList do if it.Submarine==sub and it.HasTag(Identifier("deepdiving"))==true then suits=suits+1 end end
  add("deep_suits",suits)
  if not wall or not th or #bs==0 then add("error","setup_missing");write();return end
  local sec=math.min(4,math.max(0,num(function()return wall.SectionCount end,1)-1));add("section",sec)
  pcall(function()th.WaterVolume=th.Volume end)
  wall.SetDamage(sec,wall.MaxHealth*0.95,nil,true,false,false,false)
  local fix=OrderPrefab.Prefabs[Identifier("fixleaks")];local ordered=0
  if fix then for _,c in ipairs(bs)do local ok=pcall(function()c.SetOrder(Order(fix,th,nil,nil).WithManualPriority(3),true,false,true)end);if ok then ordered=ordered+1 end end end
  add("ordered",ordered);snap("t0",bs,wall,sec)
  for _,m in ipairs({{5,5000},{10,10000},{20,20000},{30,30000},{45,45000},{60,60000}})do
   local lab="t"..m[1];Timer.Wait(function()snap(lab,bs,wall,sec)end,m[2])
  end
  Timer.Wait(function()
   snap("final",bs,wall,sec)
   local eq=0;local alive=0
   for _,c in ipairs(bs)do if not c.IsDead then alive=alive+1 end;local it=deep(c);if it and val(function()return c.HasEquippedItem(it)end)=="true" then eq=eq+1 end end
   local leak=val(function()return wall.SectionIsLeaking(sec)end)=="true"
   add("final_equipped",eq);add("final_alive",alive);add("final_damage",num(function()return wall.SectionDamage(sec)end,-1));add("final_leak",leak)
   add("PASS",eq>=1 and not leak and alive>=1);write()
  end,62000)
 end,8000)
end)
