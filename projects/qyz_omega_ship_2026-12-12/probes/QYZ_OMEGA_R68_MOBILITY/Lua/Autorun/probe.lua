local ROOT="LocalMods/QYZ_OMEGA_R68_MOBILITY/"
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function num(fn,d)local ok,v=pcall(fn);if not ok then return d or -999 end;return tonumber(v) or d or -999 end
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end

local function findSteering(sub)
  local fallback=nil
  for it in Item.ItemList do
    if it.Submarine==sub then
      local s=nil;pcall(function()s=it.GetComponentString("Steering")end)
      if s then
        fallback=fallback or {it=it,s=s}
        local tagged=false
        pcall(function()tagged=it.HasTag(Identifier("primarynavterminal"))end)
        if tagged then return it,s end
      end
    end
  end
  return fallback and fallback.it or nil,fallback and fallback.s or nil
end

local function mainEngines(sub)
  local a={}
  for it in Item.ItemList do
    if it.Submarine==sub then
      local e=nil;pcall(function()e=it.GetComponentString("Engine")end)
      if e then
        local id=ident(it)
        if id=="descendantengine2" or id=="descendantengine3" or id=="descendantengine4" then
          a[#a+1]={it=it,e=e}
        end
      end
    end
  end
  table.sort(a,function(x,y)return x.it.ID<y.it.ID end)
  return a
end

local function forces(es)
  local a={}
  local min=1e30;local max=-1e30
  for i,x in ipairs(es)do
    local f=num(function()return x.e.Force end,-999)
    a[i]=f;if f<min then min=f end;if f>max then max=f end
  end
  return a,min,max
end

Hook.Add("roundStart","qyz.r68.mobility",function()
  File.Write(ROOT.."roundstart.txt","roundStart\n")
  Timer.Wait(function()
    local sub=Submarine.MainSub
    if not sub then add("error","no_sub");add("PASS",false);write();return end
    local it,steer=findSteering(sub)
    local es=mainEngines(sub)
    add("sub",sub.Info.Name);add("steering_item",it and it.ID or -1);add("engines",#es)
    for i,x in ipairs(es)do add("engine"..i.."_id",x.it.ID);add("engine"..i.."_identifier",ident(x.it))end
    if not steer or #es~=3 then add("error","setup");add("PASS",false);write();return end

    pcall(function()sub.DisableMaintainPosition()end)
    pcall(function()steer.AutoPilot=false end)
    pcall(function()steer.MaintainPos=false end)
    pcall(function()steer.PosToMaintain=nil end)

    local x0=num(function()return sub.WorldPosition.X end,0)
    add("x0",x0)
    local ok,err=pcall(function()
      steer.SteeringInput=Vector2(100,0)
      steer.TargetVelocity=Vector2(100,0)
    end)
    add("forward_command",ok);if not ok then add("forward_command_error",err)end;write()
    if not ok then add("PASS",false);write();return end

    local fwdMaxV=-1e30;local fwdMaxForce=-1e30
    local t=0
    local function forwardPoll()
      local vx=num(function()return sub.Velocity.X end,0)
      if vx>fwdMaxV then fwdMaxV=vx end
      local fs,_,mx=forces(es);if mx>fwdMaxForce then fwdMaxForce=mx end
      if t==0 or t==5 or t==10 or t==20 or t>=25 then
        add("fwd_t"..t.."_vx",vx);add("fwd_t"..t.."_x",num(function()return sub.WorldPosition.X end,0))
        for i,f in ipairs(fs)do add("fwd_t"..t.."_engine"..i.."_force",f)end
        write()
      end
      if t>=25 then
        local xf=num(function()return sub.WorldPosition.X end,0)
        add("forward_max_vx",fwdMaxV);add("forward_max_force",fwdMaxForce);add("forward_dx",xf-x0)
        local ok2,err2=pcall(function()
          steer.SteeringInput=Vector2(-100,0)
          steer.TargetVelocity=Vector2(-100,0)
        end)
        add("reverse_command",ok2);if not ok2 then add("reverse_command_error",err2)end;write()
        if not ok2 then add("PASS",false);write();return end

        local revMinV=1e30;local revMinForce=1e30;local rt=0;local xr0=xf
        local function reversePoll()
          local vx2=num(function()return sub.Velocity.X end,0)
          if vx2<revMinV then revMinV=vx2 end
          local fs2,mn,_=forces(es);if mn<revMinForce then revMinForce=mn end
          if rt==0 or rt==5 or rt==10 or rt==20 or rt>=30 then
            add("rev_t"..rt.."_vx",vx2);add("rev_t"..rt.."_x",num(function()return sub.WorldPosition.X end,0))
            for i,f in ipairs(fs2)do add("rev_t"..rt.."_engine"..i.."_force",f)end
            write()
          end
          if rt>=30 then
            local xr=num(function()return sub.WorldPosition.X end,0)
            pcall(function()
              steer.SteeringInput=Vector2(0,0);steer.TargetVelocity=Vector2(0,0)
            end)
            add("reverse_min_vx",revMinV);add("reverse_min_force",revMinForce);add("reverse_dx",xr-xr0)
            local pass=(fwdMaxV>0.5 and fwdMaxForce>20 and revMinV< -0.5 and revMinForce< -20 and (xf-x0)>20 and (xr-xr0)< -20)
            add("PASS",pass);write();return
          end
          rt=rt+0.5;Timer.Wait(reversePoll,500)
        end
        Timer.Wait(reversePoll,500)
        return
      end
      t=t+0.5;Timer.Wait(forwardPoll,500)
    end
    Timer.Wait(forwardPoll,500)
  end,8000)
end)
