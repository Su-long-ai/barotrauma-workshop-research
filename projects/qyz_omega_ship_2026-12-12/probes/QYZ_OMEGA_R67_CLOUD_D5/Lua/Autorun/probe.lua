local ROOT="LocalMods/QYZ_OMEGA_R67_CLOUD_D5/"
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
local function num(fn,d)
    local ok,v=pcall(fn)
    if not ok then return d or -999 end
    return tonumber(v) or d or -999
end
local function ident(x) return val(function() return x.Prefab.Identifier.Value end) end

local function roomName(h)
    if not h then return "" end
    return val(function() return h.RoomName end)
end

local function hullByName(sub,n)
    for h in Hull.HullList do
        if h.Submarine==sub and roomName(h)==n then return h end
    end
end

local function pathWp(sub,h,pos)
    local best=nil
    local bd=1e99
    for wp in WayPoint.WayPointList do
        local ok=false
        pcall(function()
            ok=(wp.Submarine==sub and wp.CurrentHull==h and wp.SpawnType==SpawnType.Path)
        end)
        if ok then
            local dx=wp.WorldPosition.X-pos.X
            local dy=wp.WorldPosition.Y-pos.Y
            local d=dx*dx+dy*dy
            if d<bd then best=wp;bd=d end
        end
    end
    return best,bd
end

local function spawnMechanic(sub,wp)
    local jp=JobPrefab.Prefabs[Identifier("mechanic")]
    local ci=nil
    pcall(function()
        ci=CharacterInfo(CharacterPrefab.HumanSpeciesName,"","",jp,0)
        ci.TeamID=CharacterTeamType.Team1
    end)
    local c=nil
    if ci and wp then
        pcall(function()
            c=Character.Create(ci,wp.WorldPosition,"qyz-r67-cloud-d5",0,false,true,nil,false)
        end)
    end
    if c then
        pcall(function()
            c.TeamID=CharacterTeamType.Team1
            c.TeleportTo(wp.WorldPosition)
        end)
        local hw=nil
        pcall(function() hw=WayPoint.GetRandom(SpawnType.Human,jp,sub,false,nil,false) end)
        if hw then
            pcall(function()
                c.GiveJobItems(false,hw)
                c.GiveIdCardTags(hw,true)
            end)
        end
        pcall(function() c.Info.StartItemsGiven=true end)
    end
    return c
end

local function equipSuit(sub,c)
    local preferred={"combatdivingsuit","abyssdivingsuit","divingsuit"}
    for _,pid in ipairs(preferred) do
        for it in Item.ItemList do
            if it.Submarine==sub and ident(it)==pid then
                local idx=-1
                pcall(function() idx=c.Inventory.FindLimbSlot(InvSlotType.OuterClothes) end)
                if idx>=0 then
                    local ok,res=pcall(function()
                        return c.Inventory.TryPutItem(it,idx,true,false,c,true,false,true,false,false)
                    end)
                    if ok and res==true then return true,pid end
                end
            end
        end
    end
    return false,"none"
end

local function hasWrench(c)
    local yes=false
    pcall(function()
        for it in c.Inventory.AllItems do
            if it.HasTag(Identifier("wrench")) or ident(it)=="wrench" then yes=true;break end
        end
    end)
    return yes
end

local function orderRepair(c,it)
    local o=nil
    local ok,err=pcall(function()
        local m=c.AIController.ObjectiveManager
        o=AIObjectiveRepairItem(c,it,m,1,true)
        m.SetForcedOrder(o)
    end)
    return ok,o,err
end

local function isRepairing(c,it)
    local x=false
    pcall(function() x=AIObjectiveRepairItem.IsRepairing(c,it) end)
    return x
end

Hook.Add("roundStart","qyz.r67.cloud.d5",function()
    L={}
    File.Write(ROOT.."roundstart.txt","roundStart\n")
    Timer.Wait(function()
        local sub=Submarine.MainSub
        if not sub then add("error","no_main_sub");add("PASS",false);add("DONE",true);write();return end

        local targets={}
        for it in Item.ItemList do
            local h=nil
            pcall(function() h=it.CurrentHull end)
            local rn=roomName(h)
            if it.Submarine==sub and h and string.match(rn,"^QYZ D5 Ballast / Service Z[1-5]$")
               and ident(it)=="descendantpump" and not it.Indestructible and not it.InvulnerableToDamage then
                targets[#targets+1]={item=it,hull=h,room=rn}
            end
        end
        table.sort(targets,function(a,b) return a.item.ID<b.item.ID end)
        add("target_count",#targets)
        if #targets<4 then
            add("error","too_few_d5_pumps")
            add("PASS",false);add("DONE",true);write();return
        end

        local first=targets[1]
        local srcName=string.gsub(first.room,"QYZ D5 Ballast / Service","QYZ D4 Weapons / Propulsion")
        local src=hullByName(sub,srcName)
        local swp=src and pathWp(sub,src,first.item.WorldPosition) or nil
        local c=swp and spawnMechanic(sub,swp) or nil
        if not c then
            add("error","spawn_failed");add("PASS",false);add("DONE",true);write();return
        end

        local suit,suitid=equipSuit(sub,c)
        add("suit",suit);add("suit_id",suitid);add("has_wrench",hasWrench(c));write()

        local passed=0
        local function runOne(i)
            if i>#targets then
                add("tested",#targets)
                add("passed",passed)
                add("PASS",(passed==#targets and #targets>=4))
                add("DONE",true)
                write()
                return
            end

            local rec=targets[i]
            local target=rec.item
            local srcRoom=string.gsub(rec.room,"QYZ D5 Ballast / Service","QYZ D4 Weapons / Propulsion")
            local sh=hullByName(sub,srcRoom)
            local wp,d2=sh and pathWp(sub,sh,target.WorldPosition) or nil,nil
            if sh then wp,d2=pathWp(sub,sh,target.WorldPosition) end
            add("p"..i.."_id",target.ID)
            add("p"..i.."_room",rec.room)
            add("p"..i.."_src",srcRoom)
            add("p"..i.."_src_wp",wp and wp.ID or -1)
            add("p"..i.."_src_wp_d2",d2 or -1)
            if not wp then
                add("p"..i.."_success",false)
                write()
                Timer.Wait(function() runOne(i+1) end,250)
                return
            end

            pcall(function() c.TeleportTo(wp.WorldPosition) end)
            target.Condition=target.MaxCondition*0.25
            local ok,o,err=orderRepair(c,target)
            add("p"..i.."_order",ok)
            if not ok then add("p"..i.."_order_error",err) end
            write()

            local elapsed=0
            local everSelected=false
            local everRepairing=false
            local reachedHull=false
            local everInteract=false
            local minDist=1e99
            local function poll()
                local dx=num(function() return c.WorldPosition.X-target.WorldPosition.X end,-999)
                local dy=num(function() return c.WorldPosition.Y-target.WorldPosition.Y end,-999)
                local dist=math.sqrt(dx*dx+dy*dy)
                if dist<minDist then minDist=dist end
                local selected=(val(function() return c.SelectedItem==target end)=="true")
                local repairing=isRepairing(c,target)
                local ci=(val(function() return c.CanInteractWith(target) end)=="true")
                if selected then everSelected=true end
                if repairing then everRepairing=true end
                if ci then everInteract=true end
                if c.CurrentHull==rec.hull then reachedHull=true end

                if elapsed==0 or elapsed==5000 or elapsed==10000 or elapsed>=14000 then
                    add("p"..i.."_t"..elapsed.."_hull",roomName(c.CurrentHull))
                    add("p"..i.."_t"..elapsed.."_dist",dist)
                    add("p"..i.."_t"..elapsed.."_interact",ci)
                    add("p"..i.."_t"..elapsed.."_selected",selected)
                    add("p"..i.."_t"..elapsed.."_repairing",repairing)
                    add("p"..i.."_t"..elapsed.."_pct",num(function() return target.Condition*100/target.MaxCondition end,-1))
                    write()
                end

                if elapsed>=14000 then
                    local pct=num(function() return target.Condition*100/target.MaxCondition end,-1)
                    local success=(pct>=80 and everRepairing and reachedHull)
                    add("p"..i.."_min_dist",minDist)
                    add("p"..i.."_reached_hull",reachedHull)
                    add("p"..i.."_ever_interact",everInteract)
                    add("p"..i.."_ever_selected",everSelected)
                    add("p"..i.."_ever_repairing",everRepairing)
                    add("p"..i.."_final_pct",pct)
                    add("p"..i.."_success",success)
                    if success then passed=passed+1 end
                    target.Condition=target.MaxCondition
                    write()
                    Timer.Wait(function() runOne(i+1) end,350)
                    return
                end
                elapsed=elapsed+500
                Timer.Wait(poll,500)
            end
            poll()
        end
        runOne(1)
    end,8000)
end)
