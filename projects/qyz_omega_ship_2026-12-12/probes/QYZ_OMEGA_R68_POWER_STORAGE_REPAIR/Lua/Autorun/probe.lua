local ROOT="LocalMods/QYZ_OMEGA_R68_POWER_STORAGE_REPAIR/"
File.Write(ROOT.."boot.txt","loaded\n")
local L={}
local function add(k,v)L[#L+1]=k.."="..tostring(v)end
local function write()File.Write(ROOT.."RESULT.txt",table.concat(L,"\n").."\n")end
local function val(fn)local ok,v=pcall(fn);if not ok then return "ERR:"..tostring(v)end;if v==nil then return "nil"end;return tostring(v)end
local function num(fn,d)local ok,v=pcall(fn);if not ok then return d or -999 end;return tonumber(v) or d or -999 end
local function ident(x)return val(function()return x.Prefab.Identifier.Value end)end
local function roomName(h)if not h then return "" end;return val(function()return h.RoomName end)end

local function pathWp(sub,h,pos)
  local best=nil;local bd=1e99
  for wp in WayPoint.WayPointList do
    local ok=false
    pcall(function()ok=(wp.Submarine==sub and wp.CurrentHull==h and wp.SpawnType==SpawnType.Path)end)
    if ok then
      local dx=wp.WorldPosition.X-pos.X;local dy=wp.WorldPosition.Y-pos.Y;local d=dx*dx+dy*dy
      if d<bd then best=wp;bd=d end
    end
  end
  return best,bd
end

local function spawnMechanic(sub,wp)
  local jp=JobPrefab.Prefabs[Identifier("mechanic")]
  local ci=nil
  pcall(function()ci=CharacterInfo(CharacterPrefab.HumanSpeciesName,"","",jp,0);ci.TeamID=CharacterTeamType.Team1 end)
  local c=nil
  if ci and wp then pcall(function()c=Character.Create(ci,wp.WorldPosition,"qyz-r68-power-storage",0,false,true,nil,false)end)end
  if c then
    pcall(function()c.TeamID=CharacterTeamType.Team1;c.TeleportTo(wp.WorldPosition)end)
    local hw=nil;pcall(function()hw=WayPoint.GetRandom(SpawnType.Human,jp,sub,false,nil,false)end)
    if hw then pcall(function()c.GiveJobItems(false,hw);c.GiveIdCardTags(hw,true)end)end
    pcall(function()c.Info.StartItemsGiven=true end)
  end
  return c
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
local function isRepairing(c,it)local x=false;pcall(function()x=AIObjectiveRepairItem.IsRepairing(c,it)end);return x end

Hook.Add("roundStart","qyz.r68.power.storage.repair",function()
  L={};File.Write(ROOT.."roundstart.txt","roundStart\n")
  Timer.Wait(function()
    local sub=Submarine.MainSub
    if not sub then add("error","no_main_sub");add("PASS",false);add("DONE",true);write();return end

    local targets={}
    for it in Item.ItemList do
      local id=ident(it);local h=nil;pcall(function()h=it.CurrentHull end)
      if it.Submarine==sub and h and (id=="descendantbattery" or id=="descendantsupercapacitor")
         and not it.Indestructible and not it.InvulnerableToDamage then
        local wp,d2=pathWp(sub,h,it.WorldPosition)
        if wp then
          targets[#targets+1]={item=it,hull=h,room=roomName(h),wp=wp,d=math.sqrt(d2)}
        end
      end
    end
    table.sort(targets,function(a,b)
      if math.abs(a.d-b.d)>0.1 then return a.d>b.d end
      return a.item.ID<b.item.ID
    end)
    add("target_count",#targets)
    if #targets<4 then add("error","too_few_power_storage_targets");add("PASS",false);add("DONE",true);write();return end

    -- The four farthest same-hull power-storage devices are exactly the static >186 px leads.
    local selected={}
    for i=1,math.min(4,#targets) do selected[#selected+1]=targets[i] end
    local c=spawnMechanic(sub,selected[1].wp)
    if not c then add("error","spawn_failed");add("PASS",false);add("DONE",true);write();return end

    local passed=0
    local function runOne(i)
      if i>#selected then
        add("tested",#selected);add("passed",passed);add("PASS",passed==#selected);add("DONE",true);write();return
      end
      local rec=selected[i];local target=rec.item
      add("p"..i.."_runtime_id",target.ID);add("p"..i.."_identifier",ident(target));add("p"..i.."_room",rec.room)
      add("p"..i.."_static_like_distance",rec.d);add("p"..i.."_nearest_wp",rec.wp.ID)
      pcall(function()c.TeleportTo(rec.wp.WorldPosition)end)
      target.Condition=target.MaxCondition*0.25
      local ok,o,err=orderRepair(c,target);add("p"..i.."_order",ok);if not ok then add("p"..i.."_order_error",err)end;write()

      local elapsed=0;local everRepairing=false;local everInteract=false;local everSelected=false;local minDist=1e99
      local function poll()
        local dx=num(function()return c.WorldPosition.X-target.WorldPosition.X end,-999)
        local dy=num(function()return c.WorldPosition.Y-target.WorldPosition.Y end,-999)
        local dist=math.sqrt(dx*dx+dy*dy);if dist<minDist then minDist=dist end
        local selectedNow=(val(function()return c.SelectedItem==target end)=="true")
        local repairing=isRepairing(c,target);local interact=(val(function()return c.CanInteractWith(target)end)=="true")
        if selectedNow then everSelected=true end;if repairing then everRepairing=true end;if interact then everInteract=true end
        if elapsed==0 or elapsed==5000 or elapsed==10000 or elapsed>=16000 then
          add("p"..i.."_t"..elapsed.."_dist",dist);add("p"..i.."_t"..elapsed.."_interact",interact)
          add("p"..i.."_t"..elapsed.."_selected",selectedNow);add("p"..i.."_t"..elapsed.."_repairing",repairing)
          add("p"..i.."_t"..elapsed.."_pct",num(function()return target.Condition*100/target.MaxCondition end,-1));write()
        end
        if elapsed>=16000 then
          local pct=num(function()return target.Condition*100/target.MaxCondition end,-1)
          local success=(pct>=80 and everRepairing)
          add("p"..i.."_min_dist",minDist);add("p"..i.."_ever_interact",everInteract)
          add("p"..i.."_ever_selected",everSelected);add("p"..i.."_ever_repairing",everRepairing)
          add("p"..i.."_final_pct",pct);add("p"..i.."_success",success)
          if success then passed=passed+1 end
          target.Condition=target.MaxCondition;write()
          Timer.Wait(function()runOne(i+1)end,400);return
        end
        elapsed=elapsed+500;Timer.Wait(poll,500)
      end
      poll()
    end
    runOne(1)
  end,8000)
end)
