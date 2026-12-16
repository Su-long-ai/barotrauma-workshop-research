local ROOT="LocalMods/QYZ_OMEGA_R68_SHOULDER_AI/"
File.Write(ROOT.."boot.txt","loaded\n")

local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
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
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end
local function room(h)
    if not h then return "" end
    return val(function()return h.RoomName end)
end

local function hullByName(sub,n)
    for h in Hull.HullList do
        if h.Submarine==sub and room(h)==n then return h end
    end
end

local function uniqueShoulderPump(sub,hull)
    -- A .sub entity ID is serialized in its own namespace; the server can
    -- remap it on load. Match exactly one stock pump in the target hull.
    local found=nil;local count=0
    if not hull then return nil,0 end
    for it in Item.ItemList do
        local match=false
        pcall(function()
            match=(it.Submarine==sub and it.CurrentHull==hull
                and ident(it)=="descendantsmallpump")
        end)
        if match then found=it;count=count+1 end
    end
    if count~=1 then return nil,count end
    return found,count
end

local function pathWpNear(sub,h,pos)
    local best=nil;local bd=1e99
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

local function spawnMechanic(sub,wp,label)
    local jp=JobPrefab.Prefabs[Identifier("mechanic")]
    local ci=nil
    pcall(function()
        ci=CharacterInfo(CharacterPrefab.HumanSpeciesName,"","",jp,0)
        ci.TeamID=CharacterTeamType.Team1
    end)
    local c=nil
    if ci and wp then
        pcall(function()
            c=Character.Create(ci,wp.WorldPosition,label,0,false,true,nil,false)
        end)
    end
    if c then
        pcall(function()
            c.TeamID=CharacterTeamType.Team1
            c.TeleportTo(wp.WorldPosition)
        end)
        local hw=nil
        pcall(function()hw=WayPoint.GetRandom(SpawnType.Human,jp,sub,false,nil,false)end)
        if hw then
            pcall(function()
                c.GiveJobItems(false,hw)
                c.GiveIdCardTags(hw,true)
            end)
        end
        pcall(function()c.Info.StartItemsGiven=true end)
    end
    return c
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

local function repairing(c,it)
    local x=false
    pcall(function()x=AIObjectiveRepairItem.IsRepairing(c,it)end)
    return x
end

local function snap(prefix,c,target,o)
    local dx=num(function()return c.WorldPosition.X-target.WorldPosition.X end,-999)
    local dy=num(function()return c.WorldPosition.Y-target.WorldPosition.Y end,-999)
    add(prefix.."_hull",room(c.CurrentHull))
    add(prefix.."_dx",dx)
    add(prefix.."_dy",dy)
    add(prefix.."_dist",math.sqrt(dx*dx+dy*dy))
    add(prefix.."_interact",val(function()return c.CanInteractWith(target)end))
    add(prefix.."_selected",val(function()return c.SelectedItem==target end))
    add(prefix.."_repairing",repairing(c,target))
    add(prefix.."_pct",num(function()return target.Condition*100/target.MaxCondition end,-1))
    add(prefix.."_objective",val(function()return c.AIController.ObjectiveManager.CurrentObjective end))
    add(prefix.."_abandon",val(function()return o and o.Abandon end))
    write()
end

Hook.Add("roundStart","qyz.r68.shoulder.ai",function()
    L={}
    File.Write(ROOT.."roundstart.txt","roundStart\n")
    Timer.Wait(function()
        local sub=Submarine.MainSub
        if not sub then add("error","no_main_sub");add("PASS",false);add("DONE",true);write();return end

        local cases={
            {side="left",id=2298,src="QYZ D1 Command / Medical Z1",dst="QYZ LEFT D1 SHOULDER"},
            {side="right",id=2322,src="QYZ D1 Command / Medical Z5",dst="QYZ RIGHT D1 SHOULDER"}
        }
        local passed=0

        local function runCase(i)
            if i>#cases then
                add("tested",#cases)
                add("passed",passed)
                add("PASS",passed==#cases)
                add("DONE",true)
                write()
                return
            end

            local spec=cases[i]
            local src=hullByName(sub,spec.src)
            local dst=hullByName(sub,spec.dst)
            local target,matches=uniqueShoulderPump(sub,dst)
            add("case"..i.."_serialized_id",spec.id)
            add("case"..i.."_target_candidates",matches)
            if not target or not src or not dst then
                add("case"..i.."_error","setup")
                add("case"..i.."_target",target~=nil)
                add("case"..i.."_src",src~=nil)
                add("case"..i.."_dst",dst~=nil)
                add("case"..i.."_success",false)
                write()
                Timer.Wait(function()runCase(i+1)end,250)
                return
            end

            local wp,d2=pathWpNear(sub,src,src.WorldPosition)
            if not wp then
                add("case"..i.."_error","no_source_path")
                add("case"..i.."_success",false)
                write()
                Timer.Wait(function()runCase(i+1)end,250)
                return
            end

            local c=spawnMechanic(sub,wp,"qyz-r68-shoulder-"..spec.side)
            if not c then
                add("case"..i.."_error","spawn")
                add("case"..i.."_success",false)
                write()
                Timer.Wait(function()runCase(i+1)end,250)
                return
            end

            add("case"..i.."_side",spec.side)
            add("case"..i.."_target_id",target.ID)
            add("case"..i.."_target_identifier",ident(target))
            add("case"..i.."_src_room",spec.src)
            add("case"..i.."_dst_room",spec.dst)
            add("case"..i.."_source_wp",wp.ID)
            add("case"..i.."_source_wp_d2",d2)
            add("case"..i.."_has_wrench",hasWrench(c))

            target.Condition=target.MaxCondition*0.25
            local ok,o,err=orderRepair(c,target)
            add("case"..i.."_order",ok)
            if not ok then add("case"..i.."_order_error",err) end
            write()

            local elapsed=0
            local everDst=false
            local everInteract=false
            local everSelected=false
            local everRepairing=false
            local minDist=1e99

            local function poll()
                local dx=num(function()return c.WorldPosition.X-target.WorldPosition.X end,-999)
                local dy=num(function()return c.WorldPosition.Y-target.WorldPosition.Y end,-999)
                local d=math.sqrt(dx*dx+dy*dy)
                if d<minDist then minDist=d end
                if c.CurrentHull==dst then everDst=true end
                if val(function()return c.CanInteractWith(target)end)=="true" then everInteract=true end
                if val(function()return c.SelectedItem==target end)=="true" then everSelected=true end
                if repairing(c,target) then everRepairing=true end

                if elapsed==0 or elapsed==2500 or elapsed==5000 or elapsed==10000 or elapsed==15000 or elapsed>=20000 then
                    snap("case"..i.."_t"..elapsed,c,target,o)
                end

                if elapsed>=20000 then
                    local pct=num(function()return target.Condition*100/target.MaxCondition end,-1)
                    local success=(pct>=80 and everDst and everInteract and everRepairing)
                    add("case"..i.."_min_dist",minDist)
                    add("case"..i.."_ever_dst_hull",everDst)
                    add("case"..i.."_ever_interact",everInteract)
                    add("case"..i.."_ever_selected",everSelected)
                    add("case"..i.."_ever_repairing",everRepairing)
                    add("case"..i.."_final_pct",pct)
                    add("case"..i.."_success",success)
                    if success then passed=passed+1 end
                    target.Condition=target.MaxCondition
                    write()
                    pcall(function()c.Remove()end)
                    Timer.Wait(function()runCase(i+1)end,600)
                    return
                end
                elapsed=elapsed+500
                Timer.Wait(poll,500)
            end
            poll()
        end

        runCase(1)
    end,8000)
end)
