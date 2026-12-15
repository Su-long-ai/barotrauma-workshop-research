local ROOT="LocalMods/QYZ_OMEGA_R68_DRAINAGE90/"
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function num(fn,d)local ok,v=pcall(fn);if not ok then return d or -999 end;return tonumber(v) or d or -999 end
local function water(h)local v=num(function()return h.Volume end,0);local q=num(function()return h.WaterVolume end,0);return v>0 and q*100/v or num(function()return h.WaterPercentage end,0)end
local function mainHulls(sub)
 local a={}
 for h in Hull.HullList do if h.Submarine==sub then local n=val(function()return h.RoomName end);if string.match(n,"^QYZ D[1-4] [^/]+ / [^/]+ Z[1-5]$") then a[#a+1]=h end end end
 table.sort(a,function(x,y)return x.ID<y.ID end);return a
end
local initialAvg=0;local last={}
local function snap(label,hs)
 local sum=0;local mx=0;local mn=1e9;local over10=0
 for _,h in ipairs(hs)do local w=water(h);sum=sum+w;if w>mx then mx=w end;if w<mn then mn=w end;if w>10 then over10=over10+1 end end
 local avg=#hs>0 and sum/#hs or 0;if mn==1e9 then mn=0 end
 last={avg=avg,mx=mx,mn=mn,over10=over10}
 add(label.."_avg_water",avg);add(label.."_max_water",mx);add(label.."_min_water",mn);add(label.."_over10",over10);write()
end
Hook.Add("roundStart","qyz.r68.drainage90",function()
 File.Write(ROOT.."roundstart.txt","roundStart\n")
 Timer.Wait(function()
  local sub=Submarine.MainSub;if not sub then add("error","no_sub");add("PASS",false);add("DONE",true);write();return end
  pcall(function()sub.EnableMaintainPosition()end)
  local hs=mainHulls(sub);add("sub",sub.Info.Name);add("target_hulls",#hs)
  if #hs~=20 then add("error","expected_20_main_hulls");add("PASS",false);add("DONE",true);write();return end
  for _,h in ipairs(hs)do pcall(function()h.WaterVolume=h.Volume*0.35 end)end
  Timer.Wait(function()snap("t0",hs);initialAvg=last.avg end,500)
  Timer.Wait(function()snap("t30",hs)end,30000)
  Timer.Wait(function()snap("t60",hs)end,60000)
  Timer.Wait(function()
   snap("t90",hs)
   local reduction=initialAvg>0 and (initialAvg-last.avg)/initialAvg or 0
   add("reduction_fraction",reduction);add("PASS",last.over10==0 and last.mx<10 and reduction>=0.75);add("DONE",true);write()
  end,90000)
 end,8000)
end)
