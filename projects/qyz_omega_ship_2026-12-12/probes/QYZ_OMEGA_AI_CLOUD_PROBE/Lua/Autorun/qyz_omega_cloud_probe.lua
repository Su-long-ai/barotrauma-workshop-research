local ROOT="LocalMods/QYZ_OMEGA_AI_CLOUD_PROBE/"
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function snapshot(label,sub)
 local stabs={}
 for it in Item.ItemList do
  if it.Submarine==sub and ident(it)=="singularityreactorstabilizer1" then stabs[#stabs+1]=it end
 end
 add(label.."_stabilizers",#stabs)
 local hull=nil
 if #stabs>0 then pcall(function()hull=stabs[1].CurrentHull end) end
 if hull~=nil then
  add(label.."_coolant_room",val(function()return hull.RoomName end))
  add(label.."_coolant_waterpct",val(function()return hull.WaterPercentage end))
  add(label.."_coolant_water",val(function()return hull.WaterVolume end))
 end
 local minc=1000
 for i,it in ipairs(stabs) do
  local c=tonumber(val(function()return it.ConditionPercentage end)) or -1
  if c<minc then minc=c end
  add(label.."_stab"..i.."_condition",c)
  add(label.."_stab"..i.."_inwater",val(function()return it.InWater end))
 end
 add(label.."_min_condition",minc==1000 and -1 or minc)
 write()
 return #stabs,minc,hull
end
Hook.Add("roundStart","qyz.omega.cloud.cooling",function()
 File.Write(ROOT.."roundstart.txt","roundStart\n")
 Timer.Wait(function()
  local sub=Submarine.MainSub
  add("sub",sub and sub.Info.Name or "nil")
  if sub==nil then add("PASS",false);add("error","no_sub");write();return end
  local n0,c0,h0=snapshot("t5",sub)
  Timer.Wait(function()snapshot("t30",sub)end,25000)
  Timer.Wait(function()snapshot("t60",sub)end,55000)
  Timer.Wait(function()
   local n,c,h=snapshot("t90",sub)
   local wp=-1
   if h~=nil then wp=tonumber(val(function()return h.WaterPercentage end)) or -1 end
   add("PASS",n==3 and c>=95 and wp>=40)
   write()
  end,85000)
 end,5000)
end)
