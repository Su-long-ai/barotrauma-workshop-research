local ROOT="LocalMods/QYZ_OMEGA_R68_WEAPON16/"
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function num(fn,d)local ok,v=pcall(fn);if not ok then return d or -999 end;return tonumber(v) or d or -999 end
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end

local function turrets(sub)
  local a={}
  for it in Item.ItemList do
    if it.Submarine==sub and ident(it)~="plasmathruster" then
      local t=nil;pcall(function()t=it.GetComponentString("Turret")end)
      if t then a[#a+1]={it=it,t=t}end
    end
  end
  table.sort(a,function(x,y)return x.it.ID<y.it.ID end)
  return a
end

Hook.Add("roundStart","qyz.r68.weapon16",function()
  File.Write(ROOT.."roundstart.txt","roundStart\n")
  Timer.Wait(function()
    local sub=Submarine.MainSub
    if not sub then add("error","no_sub");add("PASS",false);write();return end
    local ts=turrets(sub)
    add("sub",sub.Info.Name);add("turrets",#ts)
    for i,x in ipairs(ts)do
      add("weapon"..i.."_id",x.it.ID)
      add("weapon"..i.."_identifier",ident(x.it))
      add("weapon"..i.."_name",val(function()return x.it.Name end))
    end
    if #ts~=16 then add("error","turret_count");add("PASS",false);write();return end
    write()

    local passed=0
    local function runOne(i)
      if i>#ts then
        add("tested",#ts);add("passed",passed);add("PASS",passed==#ts);write();return
      end
      local x=ts[i]
      local pre=num(function()return x.t.LastFiredTime end,-999)
      add("weapon"..i.."_pre_last_fired",pre)
      add("weapon"..i.."_power_initial",val(function()return x.t.HasPowerToShoot()end))
      add("weapon"..i.."_charge_initial",num(function()return x.t.CurrentChargeTime end,-1))
      add("weapon"..i.."_max_charge",num(function()return x.t.CurrentMaxChargeTime end,-1))
      write()

      local attempts=0
      local elapsed=0
      local fired=false
      local firstTrue=-1
      local function pulse()
        attempts=attempts+1
        local ok,res=pcall(function()return x.t.Use(0.10,nil)end)
        if ok and res==true then fired=true;firstTrue=elapsed end
        local post=num(function()return x.t.LastFiredTime end,-999)
        if post>pre+0.0001 then fired=true end

        if fired or elapsed>=15 then
          add("weapon"..i.."_attempts",attempts)
          add("weapon"..i.."_elapsed",elapsed)
          add("weapon"..i.."_use_true_at",firstTrue)
          add("weapon"..i.."_post_last_fired",post)
          add("weapon"..i.."_power_final",val(function()return x.t.HasPowerToShoot()end))
          add("weapon"..i.."_charge_final",num(function()return x.t.CurrentChargeTime end,-1))
          add("weapon"..i.."_success",fired)
          if fired then passed=passed+1 end
          write()
          Timer.Wait(function()runOne(i+1)end,250)
          return
        end
        elapsed=elapsed+0.10
        Timer.Wait(pulse,100)
      end
      pulse()
    end
    runOne(1)
  end,8000)
end)
