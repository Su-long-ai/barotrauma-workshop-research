local ROOT="LocalMods/QYZ_OMEGA_R68_COOLING90/"
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function num(fn,d)local ok,v=pcall(fn);if not ok then return d or -999 end;return tonumber(v) or d or -999 end
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end
local function water(h)if not h then return -1 end;local v=num(function()return h.Volume end,0);local q=num(function()return h.WaterVolume end,0);return v>0 and q*100/v or num(function()return h.WaterPercentage end,-1)end
local function stabilizers(sub)local a={};for it in Item.ItemList do if it.Submarine==sub and ident(it)=="singularityreactorstabilizer1" then a[#a+1]=it end end;table.sort(a,function(x,y)return x.ID<y.ID end);return a end
local last={}
local function snap(label,sub,ss)
 local minc=1e9;local minw=1e9;local maxw=-1;local inwater=true
 for i,it in ipairs(ss)do
  local c=num(function()return it.Condition end,-1);local w=water(it.CurrentHull)
  if c<minc then minc=c end;if w<minw then minw=w end;if w>maxw then maxw=w end;if w<80 then inwater=false end
  add(label.."_s"..i.."_id",it.ID);add(label.."_s"..i.."_condition",c);add(label.."_s"..i.."_water",w)
 end
 if minc==1e9 then minc=-1 end;if minw==1e9 then minw=-1 end
 last={minc=minc,minw=minw,maxw=maxw,inwater=inwater}
 add(label.."_count",#ss);add(label.."_min_condition",minc);add(label.."_min_water",minw);add(label.."_max_water",maxw);add(label.."_all_in_water",inwater);write()
end
Hook.Add("roundStart","qyz.r68.cooling90",function()
 File.Write(ROOT.."roundstart.txt","roundStart\n")
 Timer.Wait(function()
  local sub=Submarine.MainSub;if not sub then add("error","no_sub");add("PASS",false);add("DONE",true);write();return end
  local ss=stabilizers(sub);add("sub",sub.Info.Name);add("stabilizers",#ss);write()
  snap("t5",sub,ss)
  Timer.Wait(function()snap("t30",sub,ss)end,25000)
  Timer.Wait(function()snap("t60",sub,ss)end,55000)
  Timer.Wait(function()
   snap("t90",sub,ss)
   add("PASS",#ss==3 and last.minc>=95 and last.minw>=80 and last.inwater)
   add("DONE",true);write()
  end,85000)
 end,5000)
end)
