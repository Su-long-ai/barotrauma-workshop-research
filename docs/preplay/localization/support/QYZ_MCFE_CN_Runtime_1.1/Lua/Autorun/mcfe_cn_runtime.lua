-- QYZ More Content for Europa CN Runtime 1.1
-- Narrow runtime layer for direct .sub ItemLabel literals.
-- Scope: exact MCFE submarine names observed in Workshop tree
-- d178fda3208c5d3afbf8121b304fc7d1b76fd0811156a945b74a9948d0e64949.
-- Intentional corrupted/error-display strings are preserved for atmosphere.

local MCFE_SUBS = {
  ["Bandit Station #7"]=true, ["Bandit Station #8"]=true,
  ["Hospital Mongolian #3"]=true,
  ["Watchtower Beacon #1"]=true, ["Watchtower Beacon #2"]=true, ["Watchtower Beacon #3"]=true,
  ["Coalition_ArmoredBarsuk_01"]=true, ["Coalition_Dugong_01"]=true, ["Coalition_Humpback_01"]=true,
  ["Coalition_Kastrull"]=true, ["Coalition_LargeMongolian"]=true, ["Coalition_Mongolian_01"]=true,
  ["Coalition_SardineMongolian"]=true, ["Coalition_Typhon_01"]=true,
  ["Separatists_ClassicMongolian"]=true, ["Separatists_LargeMongolian"]=true,
  ["Separatists_Orca2"]=true, ["Separatists_WinterHalter"]=true,
  ["TemplarShip_03"]=true,
  ["DockingModuleMongolian_01 Aban"]=true, ["DockingModuleMongolian_01"]=true,
  ["DockingModuleMongolian_03 Aban"]=true, ["DockingModuleMongolian_03"]=true,
  ["EngineeringModMongolian_04 Aba"]=true, ["EngineeringModMongolian_05 Aba"]=true,
  ["EngineeringModMongolian_06 Aba"]=true, ["EngineeringModMongolian_07 Aba"]=true,
  ["EngineeringModuleMongolian_04"]=true, ["EngineeringModuleMongolian_05"]=true,
  ["EngineeringModuleMongolian_06"]=true, ["EngineeringModuleMongolian_07"]=true,
  ["Rebel_AdminModule"]=true, ["Rebel_MeetingRoom"]=true, ["SecurityModuleMongolian_5"]=true,
  ["Templar_Admin_01"]=true,
  ["Ambulance Mongolian (Beacon)"]=true, ["Ambulance_Mongolian"]=true,
  ["Black_Jackson_Revenge"]=true, ["Black_Jackson_Revenge_Sep"]=true,
  ["Blue-Tang_A1"]=true, ["El_Mongolian"]=true,
  ["Large_Mongolian-Separatist"]=true, ["Large_Mongolian"]=true,
  ["R-30_Mongolian"]=true, ["R-30_Mongolian_Drone"]=true,
  ["Sardine_Mongolian"]=true, ["Scrap_Submarine"]=true,
  ["Black Jackson Revenge_Wrecked"]=true, ["Blue-Tang_A1_Wrecked"]=true,
  ["Golden FIsh Mongolian_Wrecked"]=true, ["Large Mongolian Wreck"]=true,
  ["Mongolian_Classic Wreck"]=true, ["Sardine Mongolian Wreck"]=true,
  ["Scrap Submarine Wreck"]=true, ["Tactick Mongolian Wreck"]=true,
  ["The Great Mongolian Wreck"]=true, ["The_Luxx_Wrecked"]=true,
  ["Troublemaker_Wrecked"]=true,
}

local EXACT = {
  ["On/Off"]="开/关",
  ["Automatic Cannon System"]="自动火炮系统",
  ["Toggle signal in"]="切换输入信号",
  ["Good Luck"]="祝好运",
  ["Automatic Turrets"]="自动炮塔",
  ["Automatic Coilgun"]="自动线圈炮",
  ["Automatic Defense"]="自动防御系统",
  ["Bobina Superior"]="上部放电线圈",
  ["Bobina Inferior"]="下部放电线圈",
  ["Carga de Profundidad"]="深水炸弹",
  ["Principal"]="主系统",
  ["Fabricador Medico y Escotillas de Atraque"]="医疗制造机与对接舱口",
  ["Desconstructor , Fabricador y Oxigeno"]="拆解机、制造机与制氧机",
  ["Bombas de Lastre"]="压载泵",
  ["Sala de Comando"]="指挥室",
  ["Iluminación y Recarga de Oxigeno"]="照明与氧气补给",
  ["Armas del Submarino"]="潜艇武器",
  ["Speed"]="速度",
  ["Bateria de Emergencia"]="应急电池",
  ["Ballast Level"]="压载舱水位",
  ["Research"]="研究",
  ["Alpha Spark"]="阿尔法火花",
  ["AUTHORIZED PERSONNEL ONLY"]="仅限授权人员",
  ["Security Room"]="安保室",
  ["Fuel"]="燃料",
  ["Reactor Fuel"]="反应堆燃料",
  ["Reactor Condition"]="反应堆状态",
  ["RebelBase_meetingroom"]="叛军基地会议室",
  ["Cell Control"]="牢房控制",
  ["Admin"]="管理",
  ["Monster Detector"]="怪物探测器",
  ["Diving Suits"]="潜水服",
  ["Condition :"]="状态：",
  ["Speed :"]="速度：",
  ["Jail / Prision"]="禁闭室",
  ["Monitores de Estado"]="状态监视器",
  ["Factory / Fabrica"]="制造区",
  ["Sala Medica"]="医疗室",
  ["Energy / Energia"]="能源",
  ["Drone Repairs / Reparaciones de dron"]="无人机维修",
  ["Automatic Turret"]="自动炮塔",
  ["Security Turret"]="安保炮塔",
  ["Condition"]="状态",
  ["Fabricador Medico"]="医疗制造机",
  ["Baterias de Emergencia"]="应急电池",
  ["No Mueras Mongol"]="蒙古人，别死",
  ["Fabricator"]="制造机",
  ["Descontructor"]="拆解机",
  ["No te mueras"]="别死",
}

local TOTAL_PATCHED = 0

local function scoped(item)
  if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return false end
  return MCFE_SUBS[tostring(item.Submarine.Info.Name)] == true
end

local function patchItem(item)
  if not scoped(item) then return false end
  local label = item:GetComponentString("ItemLabel")
  if label == nil then return false end
  local src = tostring(label.Text or "")
  local dst = EXACT[src]
  if dst == nil or dst == src then return false end
  label.Text = dst
  TOTAL_PATCHED = TOTAL_PATCHED + 1
  return true
end

local function audit()
  local residual = 0
  local samples = {}
  for _, item in pairs(Item.ItemList) do
    if scoped(item) then
      local label = item:GetComponentString("ItemLabel")
      if label ~= nil then
        local src = tostring(label.Text or "")
        if EXACT[src] ~= nil then
          residual = residual + 1
          if #samples < 12 then table.insert(samples, tostring(item.Submarine.Info.Name)..":"..src) end
        end
      end
    end
  end
  print("[QYZ MCFE CN] residual targeted ItemLabels="..tostring(residual).." cumulative="..tostring(TOTAL_PATCHED))
  if #samples > 0 then print("[QYZ MCFE CN] residual samples="..table.concat(samples," || ")) end
  return residual
end

local function patchAll(doAudit)
  local changed = 0
  for _, item in pairs(Item.ItemList) do
    if patchItem(item) then changed = changed + 1 end
  end
  print("[QYZ MCFE CN] patched ItemLabels="..tostring(changed).." cumulative="..tostring(TOTAL_PATCHED))
  if doAudit then audit() end
end

print("[QYZ MCFE CN] runtime support loaded v1.1")
Hook.Add("roundStart","qyz.mcfe.cn.roundstart",function()
  Timer.Wait(function() patchAll(false) end,250)
  Timer.Wait(function() patchAll(false) end,1500)
  Timer.Wait(function() patchAll(false) end,4000)
  Timer.Wait(function() patchAll(false) end,7000)
  Timer.Wait(function() patchAll(true) end,10000)
end)
Hook.Add("item.created","qyz.mcfe.cn.itemcreated",function(item)
  Timer.Wait(function() patchItem(item) end,1)
end)
Hook.Add("signalReceived","qyz.mcfe.cn.signal",function(signal,connection)
  if connection == nil or connection.Item == nil then return end
  if tostring(connection.Name) ~= "set_text" then return end
  Timer.Wait(function() patchItem(connection.Item) end,1)
end)
