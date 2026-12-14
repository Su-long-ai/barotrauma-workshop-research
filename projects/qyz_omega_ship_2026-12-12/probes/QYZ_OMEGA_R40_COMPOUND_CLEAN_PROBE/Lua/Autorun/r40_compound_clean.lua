local ROOT="LocalMods/QYZ_OMEGA_R40_COMPOUND_CLEAN_PROBE/"
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function num(fn,d)local ok,v=pcall(fn);if not ok then return d or -999 end;local n=tonumber(v);return n or d or -999 end
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function rel(a,b)local ok,p=pcall(function()return a.WorldPosition-b.WorldPosition end);if not ok then return nil,nil end;return p.X,p.Y end
local function water(h)local v=num(function()return h.Volume end,0);local q=num(function()return h.WaterVolume end,0);return v>0 and q*100/v or num(function()return h.WaterPercentage end,0)end
local function mainHulls(sub)
 local a={}
 for h in Hull.HullList do if h.Submarine==sub then local n=val(function()return h.RoomName end);if string.match(n,"^QYZ D[1-4] ") then a[#a+1]=h end end end
 table.sort(a,function(x,y)return x.ID<y.ID end);return a
end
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
   if sc>0 then local h,d=nearestHull(sub,s);local rn=h and val(function()return h.RoomName end)or"";if string.find(rn,"QYZ D1 ",1,true)==1 and d<bd then best=s;bh=h;bd=d end end
  end
 end
 return best,bh,bd
end
local function bots(sub)local a={};for c in Character.CharacterList do local ok=false;pcall(function()ok=(c~=nil and not c.IsDead and c.Submarine==sub and c.AIController~=nil and c.TeamID==CharacterTeamType.Team1)end);if ok then a[#a+1]=c end end;return a end
local function stabilizerMin(sub)local m=1e9;for it in Item.ItemList do if it.Submarine==sub and ident(it)=="singularityreactorstabilizer1" then local c=num(function()return it.Condition end,-1);if c>=0 and c<m then m=c end end end;return m==1e9 and -1 or m end
local function snap(label,sub,hulls,wall,sec,bs)
 local sum=0;local mx=0;local over10=0;local minox=1000
 for _,h in ipairs(hulls)do local w=water(h);sum=sum+w;if w>mx then mx=w end;if w>10 then over10=over10+1 end;local o=num(function()return h.OxygenPercentage end,-1);if o>=0 and o<minox then minox=o end end
 local alive=0;local eq=0
 for _,c in ipairs(bs)do if not c.IsDead then alive=alive+1 end;local it=nil;pcall(function()it=c.Inventory.FindItemByTag(Identifier("deepdiving"),true)end);if it and val(function()return c.HasEquippedItem(it)end)=="true" then eq=eq+1 end end
 add(label.."_water_avg",string.format("%.3f",#hulls>0 and sum/#hulls or 0));add(label.."_water_max",string.format("%.3f",mx));add(label.."_over10",over10);add(label.."_oxygen_min",minox)
 add(label.."_damage",num(function()return wall.SectionDamage(sec)end,-1));add(label.."_leak",val(function()return wall.SectionIsLeaking(sec)end));add(label.."_alive",alive);add(label.."_equipped",eq);add(label.."_stabilizer_min",stabilizerMin(sub));write()
end
Hook.Add("roundStart","qyz.r40.compound.clean",function()
 File.Write(ROOT.."roundstart.txt","roundStart\n")
 Timer.Wait(function()
  local sub=Submarine.MainSub;if not sub then add("error","no_sub");write();return end
  pcall(function()sub.EnableMaintainPosition()end)
  local hulls=mainHulls(sub);local wall,th,dist=pickD1Wall(sub);local bs=bots(sub)
  add("sub",sub.Info.Name);add("main_hulls",#hulls);add("bots",#bs);add("wall",wall and wall.ID or"nil");add("room",th and val(function()return th.RoomName end)or"nil");add("wall_dist",dist)
  if not wall or not th or #hulls<20 or #bs==0 then add("error","setup_missing");write();return end
  local sec=math.min(4,math.max(0,num(function()return wall.SectionCount end,1)-1));add("section",sec)
  for _,h in ipairs(hulls)do pcall(function()h.WaterVolume=h.Volume*0.35 end)end
  wall.SetDamage(sec,wall.MaxHealth*0.20,nil,true,false,false,false)
  local fix=OrderPrefab.Prefabs[Identifier("fixleaks")];local ordered=0
  if fix then for _,c in ipairs(bs)do local ok=pcall(function()c.SetOrder(Order(fix,th,nil,nil).WithManualPriority(3),true,false,true)end);if ok then ordered=ordered+1 end end end
  add("ordered",ordered);add("water_injected_pct",35);snap("t0",sub,hulls,wall,sec,bs)
  for _,m in ipairs({{15,15000},{30,30000},{60,60000},{90,90000},{120,120000}})do local lab="t"..m[1];Timer.Wait(function()snap(lab,sub,hulls,wall,sec,bs)end,m[2])end
  Timer.Wait(function()
   snap("final",sub,hulls,wall,sec,bs)
   local over10=0;local mx=0;for _,h in ipairs(hulls)do local w=water(h);if w>10 then over10=over10+1 end;if w>mx then mx=w end end
   local leak=val(function()return wall.SectionIsLeaking(sec)end)=="true"
   add("final_over10",over10);add("final_max_water",mx);add("final_leak",leak);add("PASS",over10==0 and mx<10 and not leak and stabilizerMin(sub)>=95);write()
  end,122000)
 end,8000)
end)
