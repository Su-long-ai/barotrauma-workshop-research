local ROOT="LocalMods/QYZ_OMEGA_R51_CLOUD_COMBINED/"
File.Write(ROOT.."boot.txt","loaded\n")

local L={}
local function add(k,v) L[#L+1]=k.."="..tostring(v) end
local function val(fn)
  local ok,v=pcall(fn)
  if not ok then return "ERR:"..tostring(v) end
  if v==nil then return "nil" end
  return tostring(v)
end
local function num(fn,d)
  local ok,v=pcall(fn)
  if not ok then return d or -999 end
  local n=tonumber(v)
  return n or d or -999
end
local function write()
  File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")
end
local function room(c)
  return val(function() return c.CurrentHull and c.CurrentHull.RoomName end)
end
local function findHull(sub,name)
  for h in Hull.HullList do
    if h.Submarine==sub and val(function()return h.RoomName end)==name then return h end
  end
  return nil
end
local function findWall(sub,id)
  for s in Structure.WallList do
    if s.Submarine==sub and tonumber(s.ID)==id then return s end
  end
  return nil
end
local function bots(sub)
  local a={}
  for c in Character.CharacterList do
    local ok=false
    pcall(function()
      ok=(c~=nil and not c.IsDead and c.Submarine==sub and c.AIController~=nil and c.TeamID==CharacterTeamType.Team1)
    end)
    if ok then a[#a+1]=c end
  end
  return a
end
local function orderFix(bs,h)
  local fix=OrderPrefab.Prefabs[Identifier("fixleaks")]
  local n=0
  if fix then
    for _,c in ipairs(bs) do
      local ok=pcall(function()
        c.SetOrder(Order(fix,h,nil,nil).WithManualPriority(3),true,false,true)
      end)
      if ok then n=n+1 end
    end
  end
  return n
end
local function botSnapshot(prefix,bs)
  for i,c in ipairs(bs) do
    add(prefix.."_bot"..i.."_name",val(function()return c.Name end))
    add(prefix.."_bot"..i.."_room",room(c))
    add(prefix.."_bot"..i.."_objective",val(function()return c.AIController.ObjectiveManager.CurrentObjective end))
    add(prefix.."_bot"..i.."_dead",val(function()return c.IsDead end))
  end
  write()
end
local function damage(wall,sec)
  wall.SetDamage(sec,math.max(28,wall.MaxHealth*0.25),nil,true,false,false,false)
end
local function waitRepair(label,wall,sec,bs,timeout,done)
  local t=0
  local function poll()
    t=t+0.5
    local dmg=num(function()return wall.SectionDamage(sec)end,999)
    local leak=val(function()return wall.SectionIsLeaking(sec)end)=="true"
    if (not leak or dmg<5) then
      add(label.."_repaired",true)
      add(label.."_elapsed",t)
      add(label.."_final_damage",dmg)
      add(label.."_final_leak",leak)
      botSnapshot(label.."_final",bs)
      done(true,t)
      return
    end
    if t>=timeout then
      add(label.."_repaired",false)
      add(label.."_elapsed",t)
      add(label.."_final_damage",dmg)
      add(label.."_final_leak",leak)
      botSnapshot(label.."_final",bs)
      done(false,t)
      return
    end
    if math.abs(t-5)<0.1 or math.abs(t-15)<0.1 or math.abs(t-30)<0.1 then
      add(label.."_t"..math.floor(t).."_damage",dmg)
      add(label.."_t"..math.floor(t).."_leak",leak)
      botSnapshot(label.."_t"..math.floor(t),bs)
    end
    Timer.Wait(poll,500)
  end
  Timer.Wait(poll,500)
end

Hook.Add("roundStart","qyz.r51.cloud.z3z4",function()
  File.Write(ROOT.."roundstart.txt","roundStart\n")
  Timer.Wait(function()
    local sub=Submarine.MainSub
    if not sub then add("error","no_sub");write();return end
    local z3=findHull(sub,"QYZ D1 Command / Medical Z3")
    local z4=findHull(sub,"QYZ D1 Command / Medical Z4")
    local w3=findWall(sub,1336)
    local w4=findWall(sub,1337)
    local bs=bots(sub)
    add("sub",val(function()return sub.Info.Name end))
    add("bots",#bs)
    add("z3",z3 and val(function()return z3.RoomName end) or "nil")
    add("z4",z4 and val(function()return z4.RoomName end) or "nil")
    add("w3",w3 and w3.ID or "nil")
    add("w4",w4 and w4.ID or "nil")
    if not z3 or not z4 or not w3 or not w4 or #bs==0 then
      add("error","setup_missing")
      botSnapshot("setup",bs)
      add("PASS",false);write();return
    end

    -- Z3 control: right-most section of the left lower shell segment.
    local s3=math.max(0,num(function()return w3.SectionCount end,1)-1)
    -- Z4 target: left-most section of the right lower shell segment.
    local s4=0
    add("z3_section",s3);add("z4_section",s4)
    damage(w3,s3)
    add("z3_initial_damage",num(function()return w3.SectionDamage(s3)end,-1))
    add("z3_initial_leak",val(function()return w3.SectionIsLeaking(s3)end))
    add("z3_ordered",orderFix(bs,z3))
    botSnapshot("z3_initial",bs)

    waitRepair("z3",w3,s3,bs,40,function(z3ok,z3t)
      Timer.Wait(function()
        damage(w4,s4)
        add("z4_initial_damage",num(function()return w4.SectionDamage(s4)end,-1))
        add("z4_initial_leak",val(function()return w4.SectionIsLeaking(s4)end))
        add("z4_ordered",orderFix(bs,z4))
        botSnapshot("z4_initial",bs)
        waitRepair("z4",w4,s4,bs,55,function(z4ok,z4t)
          local alive=0
          for _,c in ipairs(bs) do if not c.IsDead then alive=alive+1 end end
          add("alive",alive)
          add("Z3_PASS",z3ok)
          add("Z4_PASS",z4ok)
          add("PASS",z3ok and z4ok and alive==#bs)
          write()
        end)
      end,1500)
    end)
  end,10000)
end)
