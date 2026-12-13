local ROOT="LocalMods/QYZ_OMEGA_R38_NATIVE_AI_PROBE/"
File.Write(ROOT.."boot.txt","loaded\n")

local L={}
local function add(k,v) L[#L+1]=k.."="..tostring(v) end
local function write() File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n") end
local function val(fn)
  local ok,v=pcall(fn)
  if not ok then return "ERR:"..tostring(v) end
  if v==nil then return "nil" end
  return tostring(v)
end
local function ident(x) return val(function() return x.Prefab.Identifier.Value end) end
local function rel(a,b)
  local ok,p=pcall(function() return a.WorldPosition-b.WorldPosition end)
  if not ok then return nil,nil end
  return p.X,p.Y
end

local function pickTarget(sub)
  local best=nil
  local bs=1e30
  for s in Structure.WallList do
    if s.Submarine==sub and ident(s)=="dlcshellcurve1" then
      local x,y=rel(s,sub)
      local sc=tonumber(val(function() return s.SectionCount end)) or 0
      if x and y and sc>0 and y>500 then
        local score=math.abs(x)+math.abs(y-620)
        if score<bs then bs=score;best=s end
      end
    end
  end
  if best then
    local x,y=rel(best,sub)
    add("target_rel_x",x);add("target_rel_y",y);add("target_score",bs)
  end
  return best
end

local function nearestHull(sub,target)
  local best=nil;local bd=1e30
  for h in Hull.HullList do
    if h.Submarine==sub then
      local dx,dy=rel(h,target)
      if dx then
        local d=dx*dx+dy*dy
        if d<bd then bd=d;best=h end
      end
    end
  end
  return best
end

local function nativeBots(sub)
  local out={}
  for c in Character.CharacterList do
    local ok=false
    pcall(function()
      ok=(c~=nil and not c.IsDead and c.Submarine==sub and c.AIController~=nil and c.TeamID==CharacterTeamType.Team1)
    end)
    if ok then out[#out+1]=c end
  end
  return out
end

local function hasWelder(c)
  local wt=nil
  pcall(function() wt=c.Inventory.FindItemByTag(Identifier("weldingequipment"),true) end)
  return wt~=nil
end

local function gapOpen(target)
  local best=0
  for g in Gap.GapList do
    if g.ConnectedWall==target then
      local o=tonumber(val(function() return g.Open end)) or 0
      if o>best then best=o end
    end
  end
  return best
end

Hook.Add("roundStart","qyz.r38.native.ai",function()
  File.Write(ROOT.."roundstart.txt","roundStart\n")
  Timer.Wait(function()
    local sub=Submarine.MainSub
    add("sub",sub and sub.Info.Name or "nil")
    if not sub then add("error","no_sub");write();return end

    local target=pickTarget(sub)
    local th=target and nearestHull(sub,target) or nil
    add("target",target and ident(target) or "nil")
    add("target_hull",th and val(function() return th.RoomName end) or "nil")
    if not target or not th then add("error","no_target");write();return end

    local sec=math.min(4,(tonumber(val(function() return target.SectionCount end)) or 1)-1)
    add("target_section",sec)

    local bots=nativeBots(sub)
    add("native_bots",#bots)
    for i,c in ipairs(bots) do
      add("bot"..i.."_name",val(function() return c.Name end))
      add("bot"..i.."_job",val(function() return c.Info.Job.Prefab.Identifier.Value end))
      add("bot"..i.."_hull_pre",val(function() return c.CurrentHull.RoomName end))
      add("bot"..i.."_welder_pre",hasWelder(c))
    end
    write()

    target.SetDamage(sec,target.MaxHealth*0.20,nil,true,false,false,false)
    Timer.Wait(function()
      add("initial_damage",val(function() return target.SectionDamage(sec) end))
      add("initial_leak",val(function() return target.SectionIsLeaking(sec) end))
      add("initial_gap_open",gapOpen(target))

      local p=OrderPrefab.Prefabs[Identifier("fixleaks")]
      add("fix_prefab",p~=nil)
      bots=nativeBots(sub)
      local ordered=0
      if p then
        for i,c in ipairs(bots) do
          local ok,err=pcall(function()
            local o=Order(p,th,nil,nil).WithManualPriority(3)
            c.SetOrder(o,true,false,true)
          end)
          if ok then ordered=ordered+1 end
          add("order"..i,ok)
          if not ok then add("order"..i.."_err",err) end
        end
      end
      add("ordered",ordered)
      write()

      local elapsed=0
      local reached={}
      local minDamage=tonumber(val(function() return target.SectionDamage(sec) end)) or 1e9
      local function poll()
        elapsed=elapsed+0.5
        bots=nativeBots(sub)
        for i,c in ipairs(bots) do
          local rn=val(function() return c.CurrentHull.RoomName end)
          if rn=="QYZ D1 Command / Medical Z3" then reached[i]=true end
        end
        local dmg=tonumber(val(function() return target.SectionDamage(sec) end)) or 1e9
        if dmg<minDamage then minDamage=dmg end
        local leak=(val(function() return target.SectionIsLeaking(sec) end)=="true")
        local repaired=(not leak) or dmg < 5
        if repaired or elapsed>=45 then
          add("elapsed_seconds",elapsed)
          add("final_damage",dmg)
          add("min_damage",minDamage)
          add("final_leak",leak)
          add("final_gap_open",gapOpen(target))
          local reachedCount=0
          for i,c in ipairs(bots) do
            if reached[i] then reachedCount=reachedCount+1 end
            add("bot"..i.."_reached_d1",reached[i] or false)
            add("bot"..i.."_hull_final",val(function() return c.CurrentHull.RoomName end))
            add("bot"..i.."_objective",val(function() return c.AIController.ObjectiveManager.CurrentObjective end))
            add("bot"..i.."_welder_final",hasWelder(c))
          end
          add("reached_d1_count",reachedCount)
          add("PASS",repaired and ordered>=1 and reachedCount>=1)
          write()
          return
        end
        Timer.Wait(poll,500)
      end
      Timer.Wait(poll,500)
    end,3000)
  end,8000)
end)
