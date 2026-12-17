-- Disposable Dedicated Server probe: never load this in the player's campaign.
-- Exercise native charge and fire cadence; do not alter turret timing/power/ammo.
-- A direct native trigger is not verification of a player's periscope/wiring.
if not Game.IsDedicated then return end
local root="LocalMods/QYZ_OMEGA_R68_WEAPON16/"
local lines={}
local active,activeIndex,passed,last= nil,0,0,0
local targets={}
local hardpoints={}
local finished=false
local function add(k,v) lines[#lines+1]=k.."="..tostring(v) end
local function write() File.Write(root.."RESULT.txt",table.concat(lines,"\n").."\n") end
local function wrap(fn,default)
    local ok,v=pcall(fn)
    if ok and v~=nil then return v end
    return default
end
local function label(i,k) return "weapon"..i.."_"..k end
local function stop()
    finished=true
    active=nil
    Hook.Remove("think","qyz.r68.weapon16.native.cadence")
end
local function runNext()
    if finished or not Game.RoundStarted then return end
    activeIndex=activeIndex+1
    if activeIndex>#targets then
        add("tested",last);add("passed",passed);add("PASS",last==15 and passed==15 and #hardpoints==1);add("DONE",true)
        write();stop();return
    end
    local i=activeIndex
    local x=targets[i]
    local initial=wrap(function()return x.t.LastFiredTime end,-1)
    local setup={t=x.t,when=initial,attempt=0,errors=0,idx=i}
    active=setup
    add(label(i,"power_initial"),wrap(function()return x.t.HasPowerToShoot()end,"unknown"))
    add(label(i,"max_charge"),wrap(function()return x.t.CurrentMaxChargeTime end,-1))
    write()
    Timer.Wait(function()
        if active~=setup or finished then return end
        active=nil
        add(label(i,"attempts"),setup.attempt);add(label(i,"use_errors"),setup.errors)
        add(label(i,"first_error"),setup.firstError or "none")
        add(label(i,"post_last_fired"),wrap(function()return x.t.LastFiredTime end,-1))
        add(label(i,"power_final"),wrap(function()return x.t.HasPowerToShoot()end,"unknown"))
        add(label(i,"success"),false)
        last=i;write();Timer.Wait(runNext,125)
    end,4800)
end
local function round()
    lines={};targets={};hardpoints={};active=nil;activeIndex=0;passed=0;last=0;finished=false
    File.Write(root.."roundstart.txt","roundStart\n")
    Timer.Wait(function()
        if not Game.RoundStarted then return end
        local sub=Submarine.MainSub
        if sub then
            for it in Item.ItemList do
                local ident=wrap(function()return it.Prefab.Identifier.Value end,"unknown")
                if it.Submarine==sub and ident~="plasmathruster" then
                    local t=wrap(function()return it.GetComponentString("Turret")end,nil)
                    if t and (ident=="turrethardpoint" or ident=="largeturrethardpoint") then
                        hardpoints[#hardpoints+1]={it=it,ident=ident}
                    elseif t then
                        targets[#targets+1]={it=it,t=t,ident=ident}
                    end
                end
            end
        end
        table.sort(targets,function(a,b)return a.it.ID<b.it.ID end)
        add("probe","native-tick-direct-trigger")
        add("mounted_weapons",#targets)
        add("unarmed_hardpoints",#hardpoints)
        for i,x in ipairs(hardpoints) do
            add("hardpoint"..i.."_id",x.it.ID);add("hardpoint"..i.."_identifier",x.ident)
        end
        if #targets~=15 or #hardpoints~=1 then
            add("error","unexpected_canonical_armament");add("PASS",false);add("DONE",true);write();stop();return
        end
        for i,x in ipairs(targets) do add(label(i,"id"),x.it.ID);add(label(i,"identifier"),x.ident) end
        Hook.Add("think","qyz.r68.weapon16.native.cadence",function()
            local s=active
            if finished or not s or not Game.RoundStarted then return end
            s.attempt=s.attempt+1
            local ok,err=pcall(function()return s.t.Use(1/60,nil)end)
            if not ok then s.errors=s.errors+1;if not s.firstError then s.firstError=tostring(err) end end
            local post=wrap(function()return s.t.LastFiredTime end,-1)
            if s.when>=0 and post>s.when+0.0001 then
                active=nil
                add(label(s.idx,"attempts"),s.attempt);add(label(s.idx,"use_errors"),s.errors)
                add(label(s.idx,"post_last_fired"),post);add(label(s.idx,"success"),true)
                passed=passed+1;last=s.idx;write();Timer.Wait(runNext,125)
            end
        end)
        runNext()
    end,8000)
end
File.Write(root.."boot.txt","loaded\n")
Hook.Add("roundStart","qyz.r68.weapon16.native.start",round)
Hook.Add("roundEnd","qyz.r68.weapon16.native.end",stop)
