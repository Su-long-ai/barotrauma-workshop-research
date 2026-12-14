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


local MCFE_CIRCUITBOX_SUBS = {
  ["Bandit Station #3"] = true,
  ["Bandit Station #7"] = true,
  ["Bandit Station #8"] = true,
  ["Bandits Selkie"] = true,
  ["BanditShip_01"] = true,
  ["BanditShip_02"] = true,
  ["BanditShip_03"] = true,
  ["BanditShip_04"] = true,
  ["BanditShip_04_Wrecked"] = true,
  ["Black Jackson Revenge_Wrecked"] = true,
  ["Black_Jackson_Revenge"] = true,
  ["Black_Jackson_Revenge_Sep"] = true,
  ["Blue-Tang_A1"] = true,
  ["Blue-Tang_A1_Wrecked"] = true,
  ["ClownShip_01"] = true,
  ["ClownShip_02"] = true,
  ["ClownShip_03"] = true,
  ["ClownShip_03_Wrecked"] = true,
  ["Coalition_ArmoredBarsuk_01"] = true,
  ["Coalition_Dory"] = true,
  ["Coalition_Humpback_01"] = true,
  ["Coalition_Interceptor_01"] = true,
  ["Crawler Errante"] = true,
  ["Dugong_Definite_Drone"] = true,
  ["Dugong_Definitive"] = true,
  ["ElevatorObservatoryMongolian#3"] = true,
  ["Fuel Beacon Station #1"] = true,
  ["Fuel Beacon Station #2"] = true,
  ["Fuel Beacon Station #3"] = true,
  ["Golden_FIsh_Mongolian"] = true,
  ["Good_Fish_Molly"] = true,
  ["Good_Fish_Molly_Wrecked"] = true,
  ["Halibut"] = true,
  ["Hospital Mongolian #2"] = true,
  ["Hospital Mongolian #3"] = true,
  ["Hospital Mongolian #4"] = true,
  ["HuskCultistShip_01"] = true,
  ["HuskCultistShip_02"] = true,
  ["HuskCultistShip_03"] = true,
  ["HuskCultistShip_03_Wrecked"] = true,
  ["Iron_Harpoon"] = true,
  ["Little_Jackson"] = true,
  ["Little_Launch"] = true,
  ["LittleTruck_K-42"] = true,
  ["LittleTruck_K-42_Wrecked"] = true,
  ["Mechanics Beacon Station #3"] = true,
  ["Military Beacon Station #1"] = true,
  ["Military Beacon Station #1 Ban"] = true,
  ["Mining Station Mongolian #1"] = true,
  ["Mining Station Mongolian #2"] = true,
  ["Mongolian Station #4"] = true,
  ["Mongolian Station #5"] = true,
  ["Mongolian Station #5 Drone"] = true,
  ["Mongolian Station #8"] = true,
  ["Mongolian Station #8 Shuttle"] = true,
  ["Observatory Mongolian #3"] = true,
  ["Observatory Mongolian #3Bandit"] = true,
  ["Ocean_Hunter"] = true,
  ["Royal_Honk_1"] = true,
  ["Royal_Honk_2"] = true,
  ["Royal_Honk_2_Wrecked"] = true,
  ["Store Beacon Station #1"] = true,
  ["Store Beacon Station #2"] = true,
  ["TemplarShip_01"] = true,
  ["TemplarShip_02"] = true,
  ["TemplarShip_03"] = true,
  ["The_Epiphany"] = true,
  ["The_Hive"] = true,
  ["The_Infestor"] = true,
  ["The_Infestor_Wrecked"] = true,
  ["The_Luxx"] = true,
  ["The_Luxx-Separatist"] = true,
  ["The_Luxx_Wrecked"] = true,
  ["The_Opera"] = true,
  ["Thunnus-Mongolian"] = true,
  ["Wallaby_Wrecked"] = true,
  ["Whalehead"] = true,
  ["ZealotShip_01"] = true,
  ["ZealotShip_02"] = true,
  ["ZealotShip_03"] = true,
}

local CIRCUIT_HEADER = {
  ["SIGNAL_IN_1"] = "信号输入 1",
  ["SIGNAL_IN_2"] = "信号输入 2",
  ["SIGNAL_IN_3"] = "信号输入 3",
  ["SIGNAL_IN_4"] = "信号输入 4",
  ["SIGNAL_IN_5"] = "信号输入 5",
  ["SIGNAL_OUT_1"] = "信号输出 1",
  ["SIGNAL_OUT_2"] = "信号输出 2",
  ["Undocking"] = "解除对接",
  ["Docking"] = "对接",
  ["Close Hatch"] = "关闭舱门",
  ["Open Hatch"] = "打开舱门",
  ["Pump target levels"] = "水泵目标水位",
  ["Pump state"] = "水泵状态",
  ["States"] = "状态",
  ["Outputs"] = "输出",
  ["Wants to go down, docked top"] = "请求下行，上方已对接",
  ["Wants to go up, docked at bottom"] = "请求上行，下方已对接",
  ["Going up, Check top proximity"] = "上行：检查上方接近状态",
  ["Going down, check bottom proximity"] = "下行：检查下方接近状态",
  ["pass correct state to memory"] = "将正确状态写入存储器",
  ["Set color of the battery indicators"] = "设置电池指示灯颜色",
}

local CIRCUIT_BODY = {
  ["ON_DOCK"] = "已对接信号",
  ["ON_UNDOCK"] = "解除对接信号",
  ["1 (sink, top component),  0 (go up, bottom component)"] = "1（下沉，上方组件），0（上行，下方组件）",
  ["1 (go down), 0 (go up)"] = "1（下行），0（上行）",
  ["SIGNAL_IN_1 = Call to the top, \nSIGNAL_IN_2  = Call to the bottom. \nSIGNAL_IN_3 = ON_DOCK (either hatch). \nSIGNAL_IN_5 = Top hatch docked? (1 = docked), \nSIGNAL_IN_6 = Top hatch proximity. \nSIGNAL_IN_7 = Bottom hatch docked?\nSIGNAL_IN_8 = Bot hatch prox"] =
    "SIGNAL_IN_1 = 呼叫上层\nSIGNAL_IN_2 = 呼叫下层\nSIGNAL_IN_3 = 已对接（任一舱门）\nSIGNAL_IN_5 = 上舱门已对接？（1=是）\nSIGNAL_IN_6 = 上方接近信号\nSIGNAL_IN_7 = 下舱门已对接？\nSIGNAL_IN_8 = 下方接近信号",
  ["SIGNAL_OUT_1 = Ballast water level, \nSIGNAL_OUT_2 = Sink relay state, \nSIGNAL_OUT_3 = Go up relay state, \nSIGNAL_OUT_8 = Toggle docking"] =
    "SIGNAL_OUT_1 = 压载舱水位\nSIGNAL_OUT_2 = 下沉继电器状态\nSIGNAL_OUT_3 = 上行继电器状态\nSIGNAL_OUT_8 = 切换对接",
}

local NetLimitedString = LuaUserData.CreateStatic("Barotrauma.NetLimitedString", true)
local TOTAL_CIRCUIT_PATCHED = 0

local function isCircuitScoped(item)
  if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return false end
  return MCFE_CIRCUITBOX_SUBS[tostring(item.Submarine.Info.Name)] == true
end

local function patchCircuitBox(item)
  if not isCircuitScoped(item) then return 0 end
  local box = item:GetComponentString("CircuitBox")
  if box == nil or box.Labels == nil then return 0 end
  local changed = 0
  for label in box.Labels do
    local header = tostring(label.HeaderText.Value or "")
    local body = tostring(label.BodyText.Value or "")
    local newHeader = CIRCUIT_HEADER[header] or header
    local newBody = CIRCUIT_BODY[body] or body
    if newHeader ~= header or newBody ~= body then
      label:EditText(NetLimitedString(newHeader), NetLimitedString(newBody))
      changed = changed + 1
      TOTAL_CIRCUIT_PATCHED = TOTAL_CIRCUIT_PATCHED + 1
    end
  end
  return changed
end

local function auditCircuitBoxes()
  local residual = 0
  local samples = {}
  for _, item in pairs(Item.ItemList) do
    if isCircuitScoped(item) then
      local box = item:GetComponentString("CircuitBox")
      if box ~= nil and box.Labels ~= nil then
        for label in box.Labels do
          local header = tostring(label.HeaderText.Value or "")
          local body = tostring(label.BodyText.Value or "")
          if CIRCUIT_HEADER[header] ~= nil or CIRCUIT_BODY[body] ~= nil then
            residual = residual + 1
            if #samples < 12 then
              table.insert(samples, tostring(item.Submarine.Info.Name) .. ":" .. header .. "|" .. body)
            end
          end
        end
      end
    end
  end
  print("[QYZ MCFE CN] residual targeted CircuitBox labels=" .. tostring(residual) .. " cumulative=" .. tostring(TOTAL_CIRCUIT_PATCHED))
  if #samples > 0 then print("[QYZ MCFE CN] circuit residual samples=" .. table.concat(samples, " || ")) end
  return residual
end

local function patchAllCircuitBoxes(doAudit)
  local changed = 0
  for _, item in pairs(Item.ItemList) do
    changed = changed + patchCircuitBox(item)
  end
  print("[QYZ MCFE CN] patched CircuitBox labels=" .. tostring(changed) .. " cumulative=" .. tostring(TOTAL_CIRCUIT_PATCHED))
  if doAudit then auditCircuitBoxes() end
end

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
  Timer.Wait(function() patchAllCircuitBoxes(false) end,500)
  Timer.Wait(function() patchAllCircuitBoxes(false) end,2500)
  Timer.Wait(function() patchAllCircuitBoxes(true) end,9000)
  Timer.Wait(function() patchAll(false) end,250)
  Timer.Wait(function() patchAll(false) end,1500)
  Timer.Wait(function() patchAll(false) end,4000)
  Timer.Wait(function() patchAll(false) end,7000)
  Timer.Wait(function() patchAll(true) end,10000)
end)
Hook.Add("item.created","qyz.mcfe.cn.itemcreated",function(item)
  -- Do not enqueue LuaCs timers while StartRound is constructing items.
  if scoped(item) then patchItem(item) end
  if isCircuitScoped(item) then patchCircuitBox(item) end
end)
Hook.Add("signalReceived","qyz.mcfe.cn.signal",function(signal,connection)
  if connection == nil or connection.Item == nil then return end
  if tostring(connection.Name) ~= "set_text" then return end
  Timer.Wait(function() patchItem(connection.Item) end,1)
end)
