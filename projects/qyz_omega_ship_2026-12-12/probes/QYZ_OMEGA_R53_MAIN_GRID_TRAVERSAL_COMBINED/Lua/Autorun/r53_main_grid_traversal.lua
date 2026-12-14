local ROOT="LocalMods/QYZ_OMEGA_R53_MAIN_GRID_TRAVERSAL_COMBINED/"
File.Write(ROOT.."boot.txt","r53-main-grid-traversal-v1\n")

local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function room(c)return val(function()return c.CurrentHull and c.CurrentHull.RoomName end)end
local function rel(a,b)local ok,p=pcall(function()return a.WorldPosition-b.WorldPosition end);if not ok then return nil,nil end;return p.X,p.Y end

local function findHull(sub,name)
  for h in Hull.HullList do
    if h.Submarine==sub and val(function()return h.RoomName end)==name then return h end
  end
end

local function bots(sub)
  local a={}
  for c in Character.CharacterList do
    local ok=false
    pcall(function()ok=(c and not c.IsDead and c.Submarine==sub and c.AIController~=nil and c.TeamID==CharacterTeamType.Team1)end)
    if ok then a[#a+1]=c end
  end
  return a
end

local function pickBoundaryWaypoint(sub,source,target)
  local best=nil
  local bd=1e30
  for wp in WayPoint.WayPointList do
    local ok=false
    pcall(function()ok=(wp.Submarine==sub and wp.CurrentHull==source)end)
    if ok then
      local dx,dy=rel(wp,target)
      if dx then
        local d=dx*dx+dy*dy
        if d<bd then bd=d;best=wp end
      end
    end
  end
  return best,bd
end

local function pathInfo(c)
  local node="nil";local nxt="nil";local unr="nil"
  pcall(function()
    local p=c.AIController.PathSteering.CurrentPath
    if p then
      node=p.CurrentNode and tostring(p.CurrentNode.ID) or "nil"
      nxt=p.NextNode and tostring(p.NextNode.ID) or "nil"
      unr=tostring(p.Unreachable)
    end
  end)
  return node,nxt,unr
end

local decks={
  {"QYZ D1 Command / Medical Z1","QYZ D1 Command / Medical Z2","QYZ D1 Command / Medical Z3","QYZ D1 Command / Medical Z4","QYZ D1 Command / Medical Z5"},
  {"QYZ D2 Logistics / Cargo Z1","QYZ D2 Logistics / Cargo Z2","QYZ D2 Logistics / Cargo Z3","QYZ D2 Logistics / Cargo Z4","QYZ D2 Logistics / Cargo Z5"},
  {"QYZ D3 Engineering / Power Z1","QYZ D3 Engineering / Power Z2","QYZ D3 Engineering / Power Z3","QYZ D3 Engineering / Power Z4","QYZ D3 Engineering / Power Z5"},
  {"QYZ D4 Weapons / Propulsion Z1","QYZ D4 Weapons / Propulsion Z2","QYZ D4 Weapons / Propulsion Z3","QYZ D4 Weapons / Propulsion Z4","QYZ D4 Weapons / Propulsion Z5"},
  {"QYZ D5 Ballast / Service Z1","QYZ D5 Ballast / Service Z2","QYZ D5 Ballast / Service Z3","QYZ D5 Ballast / Service Z4","QYZ D5 Ballast / Service Z5"},
}

local cases={}
for d=1,#decks do
  for z=1,4 do
    cases[#cases+1]={d=d,z=z,dir="LR",src=decks[d][z],dst=decks[d][z+1]}
    cases[#cases+1]={d=d,z=z,dir="RL",src=decks[d][z+1],dst=decks[d][z]}
  end
end

Hook.Add("roundStart","qyz.r53.main.grid.traversal",function()
  File.Write(ROOT.."roundstart.txt","roundStart\n")
  Timer.Wait(function()
    local ok,err=pcall(function()
      local sub=Submarine.MainSub
      local bs=sub and bots(sub) or {}
      add("sub",sub and sub.Info.Name or "nil")
      add("bots",#bs)
      add("cases",#cases)
      if not sub or #bs==0 then add("error","setup_missing");add("PASS",false);write();return end
      local c=bs[1]
      add("chosen",val(function()return c.Name end))
      for i=2,#bs do
        pcall(function()
          local h=bs[i].CurrentHull
          local o=Order(OrderPrefab.Prefabs[Identifier("wait")],h,nil,nil).WithManualPriority(3)
          local x=bs[i].AIController.SetForcedOrder(o)
          if x then x.Priority=1000 end
        end)
      end

      local idx=0
      local passed=0
      local function nextCase()
        idx=idx+1
        if idx>#cases then
          add("passed",passed)
          add("total",#cases)
          add("PASS",passed==#cases)
          write()
          return
        end

        local t=cases[idx]
        local sh=findHull(sub,t.src)
        local dh=findHull(sub,t.dst)
        local prefix=string.format("c%02d_d%d_z%d_%s",idx,t.d,t.z,t.dir)
        add(prefix.."_src",t.src)
        add(prefix.."_dst",t.dst)
        if not sh or not dh then
          add(prefix.."_error","missing_hull")
          write()
          Timer.Wait(nextCase,200)
          return
        end

        local swp,sd=pickBoundaryWaypoint(sub,sh,dh)
        add(prefix.."_start_wp",swp and swp.ID or "nil")
        add(prefix.."_start_dist",sd)
        if not swp then
          add(prefix.."_error","no_source_waypoint")
          write()
          Timer.Wait(nextCase,200)
          return
        end

        pcall(function()c.AIController.ClearForcedOrder()end)
        c.TeleportTo(swp.WorldPosition)
        Timer.Wait(function()
          add(prefix.."_start_room",room(c))
          local mgr=c.AIController.ObjectiveManager
          local okobj,obj=pcall(function()
            return AIObjectiveGoTo(dh,c,mgr,false,false,1000,10)
          end)
          add(prefix.."_objective_create",okobj)
          if not okobj or not obj then
            add(prefix.."_error","goto_create_failed:"..tostring(obj))
            write()
            Timer.Wait(nextCase,200)
            return
          end
          local okforce,forceerr=pcall(function()
            mgr.SetForcedOrder(obj)
            obj.Priority=1000
          end)
          add(prefix.."_force",okforce)
          if not okforce then
            add(prefix.."_error","force_failed:"..tostring(forceerr))
            write()
            Timer.Wait(nextCase,200)
            return
          end

          local elapsed=0
          local reached=false
          local function poll()
            elapsed=elapsed+0.25
            if room(c)==t.dst then reached=true end
            if reached or elapsed>=12 then
              local node,nxt,unr=pathInfo(c)
              add(prefix.."_elapsed",elapsed)
              add(prefix.."_reached",reached)
              add(prefix.."_final_room",room(c))
              add(prefix.."_node",node)
              add(prefix.."_next",nxt)
              add(prefix.."_unreachable",unr)
              if reached then passed=passed+1 end
              pcall(function()mgr.ClearForcedOrder()end)
              write()
              Timer.Wait(nextCase,250)
              return
            end
            Timer.Wait(poll,250)
          end
          Timer.Wait(poll,250)
        end,500)
      end
      nextCase()
    end)
    if not ok then add("driver_exception",err);add("PASS",false);write()end
  end,8000)
end)
