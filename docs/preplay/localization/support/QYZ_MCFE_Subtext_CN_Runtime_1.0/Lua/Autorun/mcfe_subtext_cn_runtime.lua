-- QYZ MCFE Subtext CN Runtime 1.0
-- Exact submarine name + exact source text only; no root .sub override.

local TARGETS = {
    ["Ambulance Mongolian (Beacon)"] = {
        ["Good Luck"] = "祝你好运",
        ["Toggle signal in"] = "切换输入信号",
    },
    ["Ambulance_Mongolian"] = {
        ["Toggle signal in"] = "切换输入信号",
    },
    ["Bandit Station #7"] = {
        ["On/Off"] = "开/关",
    },
    ["Bandit Station #8"] = {
        ["Automatic Cannon System"] = "自动火炮系统",
    },
    ["Black Jackson Revenge_Wrecked"] = {
        ["Diving Suits"] = "潜水服",
    },
    ["Black_Jackson_Revenge"] = {
        ["Diving Suits"] = "潜水服",
        ["Monster Detector"] = "怪物探测器",
        ["Reactor Fuel"] = "反应堆燃料",
    },
    ["Black_Jackson_Revenge_Sep"] = {
        ["Diving Suits"] = "潜水服",
        ["Monster Detector"] = "怪物探测器",
        ["Reactor Fuel"] = "反应堆燃料",
    },
    ["Blue-Tang_A1"] = {
        ["Condition :"] = "状态：",
        ["Speed :"] = "速度：",
    },
    ["Blue-Tang_A1_Wrecked"] = {
        ["Condition :"] = "状态：",
        ["Speed :"] = "速度：",
    },
    ["Coalition_ArmoredBarsuk_01"] = {
        ["Automatic Turrets"] = "自动炮塔",
    },
    ["Coalition_Dugong_01"] = {
        ["Automatic Turrets"] = "自动炮塔",
    },
    ["Coalition_Humpback_01"] = {
        ["Automatic Coilgun"] = "自动线圈炮",
    },
    ["Coalition_Kastrull"] = {
        ["Automatic Defense"] = "自动防御",
    },
    ["Coalition_LargeMongolian"] = {
        ["Armas del Submarino"] = "潜艇武器",
        ["Automatic Defense"] = "自动防御",
        ["Bobina Inferior"] = "下部放电线圈",
        ["Bobina Superior"] = "上部放电线圈",
        ["Bombas de Lastre"] = "压载泵",
        ["Carga de Profundidad"] = "深水炸弹",
        ["Desconstructor , Fabricador y Oxigeno"] = "解构机、制造机与氧气",
        ["Fabricador Medico y Escotillas de Atraque"] = "医疗制造机与对接口",
        ["Iluminación y Recarga de Oxigeno"] = "照明与氧气补充",
        ["Sala de Comando"] = "指挥室",
    },
    ["Coalition_Mongolian_01"] = {
        ["Automatic Defense"] = "自动防御",
        ["Toggle signal in"] = "切换输入信号",
    },
    ["Coalition_SardineMongolian"] = {
        ["Speed"] = "速度",
    },
    ["Coalition_Typhon_01"] = {
        ["Automatic Turrets"] = "自动炮塔",
    },
    ["DockingModuleMongolian_01"] = {
        ["AUTHORIZED PERSONNEL ONLY"] = "仅限授权人员",
    },
    ["DockingModuleMongolian_01 Aban"] = {
        ["AUTHORIZED PERSONNEL ONLY"] = "仅限授权人员",
    },
    ["DockingModuleMongolian_03"] = {
        ["Security Room"] = "安保室",
    },
    ["DockingModuleMongolian_03 Aban"] = {
        ["Security Room"] = "安保室",
    },
    ["El_Mongolian"] = {
        ["Toggle signal in"] = "切换输入信号",
    },
    ["EngineeringModMongolian_04 Aba"] = {
        ["Fuel"] = "燃料",
    },
    ["EngineeringModMongolian_05 Aba"] = {
        ["Reactor Condition"] = "反应堆状态",
        ["Reactor Fuel"] = "反应堆燃料",
    },
    ["EngineeringModMongolian_06 Aba"] = {
        ["Reactor Condition"] = "反应堆状态",
        ["Reactor Fuel"] = "反应堆燃料",
    },
    ["EngineeringModMongolian_07 Aba"] = {
        ["Reactor Condition"] = "反应堆状态",
        ["Reactor Fuel"] = "反应堆燃料",
    },
    ["EngineeringModuleMongolian_04"] = {
        ["Fuel"] = "燃料",
    },
    ["EngineeringModuleMongolian_05"] = {
        ["Reactor Condition"] = "反应堆状态",
        ["Reactor Fuel"] = "反应堆燃料",
    },
    ["EngineeringModuleMongolian_06"] = {
        ["Reactor Condition"] = "反应堆状态",
        ["Reactor Fuel"] = "反应堆燃料",
    },
    ["EngineeringModuleMongolian_07"] = {
        ["Reactor Condition"] = "反应堆状态",
        ["Reactor Fuel"] = "反应堆燃料",
    },
    ["Hospital Mongolian #3"] = {
        ["Good Luck"] = "祝你好运",
        ["Toggle signal in"] = "切换输入信号",
    },
    ["Large Mongolian Wreck"] = {
        ["Armas del Submarino"] = "潜艇武器",
        ["Bateria de Emergencia"] = "应急电池",
        ["Bobina Inferior"] = "下部放电线圈",
        ["Bobina Superior"] = "上部放电线圈",
        ["Bombas de Lastre"] = "压载泵",
        ["Carga de Profundidad"] = "深水炸弹",
        ["Desconstructor , Fabricador y Oxigeno"] = "解构机、制造机与氧气",
        ["Fabricador Medico"] = "医疗制造机",
        ["Iluminación y Recarga de Oxigeno"] = "照明与氧气补充",
        ["Sala de Comando"] = "指挥室",
    },
    ["Large_Mongolian"] = {
        ["Armas del Submarino"] = "潜艇武器",
        ["Bobina Inferior"] = "下部放电线圈",
        ["Bobina Superior"] = "上部放电线圈",
        ["Bombas de Lastre"] = "压载泵",
        ["Carga de Profundidad"] = "深水炸弹",
        ["Desconstructor , Fabricador y Oxigeno"] = "解构机、制造机与氧气",
        ["Fabricador Medico y Escotillas de Atraque"] = "医疗制造机与对接口",
        ["Iluminación y Recarga de Oxigeno"] = "照明与氧气补充",
        ["Sala de Comando"] = "指挥室",
    },
    ["Large_Mongolian-Separatist"] = {
        ["Armas del Submarino"] = "潜艇武器",
        ["Bobina Inferior"] = "下部放电线圈",
        ["Bobina Superior"] = "上部放电线圈",
        ["Bombas de Lastre"] = "压载泵",
        ["Carga de Profundidad"] = "深水炸弹",
        ["Desconstructor , Fabricador y Oxigeno"] = "解构机、制造机与氧气",
        ["Fabricador Medico y Escotillas de Atraque"] = "医疗制造机与对接口",
        ["Iluminación y Recarga de Oxigeno"] = "照明与氧气补充",
        ["Sala de Comando"] = "指挥室",
    },
    ["Mongolian_Classic Wreck"] = {
        ["Baterias de Emergencia"] = "应急电池",
        ["Toggle signal in"] = "切换输入信号",
    },
    ["R-30_Mongolian"] = {
        ["Automatic Turret"] = "自动炮塔",
        ["Drone Repairs / Reparaciones de dron"] = "无人艇维修",
        ["Energy / Energia"] = "能源",
        ["Factory / Fabrica"] = "工厂",
        ["Jail / Prision"] = "监狱",
        ["Monitores de Estado"] = "状态监视器",
        ["Sala Medica"] = "医务室",
    },
    ["R-30_Mongolian_Drone"] = {
        ["Automatic Turret"] = "自动炮塔",
    },
    ["Sardine_Mongolian"] = {
        ["Speed"] = "速度",
    },
    ["Scrap Submarine Wreck"] = {
        ["Security Turret"] = "安保炮塔",
        ["Toggle signal in"] = "切换输入信号",
    },
    ["Scrap_Submarine"] = {
        ["Condition"] = "状态",
        ["Security Turret"] = "安保炮塔",
        ["Speed"] = "速度",
        ["Toggle signal in"] = "切换输入信号",
    },
    ["Separatists_ClassicMongolian"] = {
        ["Toggle signal in"] = "切换输入信号",
    },
    ["Separatists_LargeMongolian"] = {
        ["Bateria de Emergencia"] = "应急电池",
        ["Bobina Inferior"] = "下部放电线圈",
        ["Bobina Superior"] = "上部放电线圈",
        ["Carga de Profundidad"] = "深水炸弹",
    },
    ["Separatists_Orca2"] = {
        ["Ballast Level"] = "压载舱水位",
    },
    ["Separatists_WinterHalter"] = {
        ["Research"] = "研究",
    },
    ["Tactick Mongolian Wreck"] = {
        ["Bateria de Emergencia"] = "应急电池",
        ["Descontructor"] = "解构机",
        ["Fabricator"] = "制造机",
    },
    ["Templar_Admin_01"] = {
        ["Admin"] = "行政",
    },
    ["The Great Mongolian Wreck"] = {
        ["Bateria de Emergencia"] = "应急电池",
    },
    ["Watchtower Beacon #1"] = {
        ["Automatic Cannon System"] = "自动火炮系统",
    },
    ["Watchtower Beacon #2"] = {
        ["Automatic Cannon System"] = "自动火炮系统",
    },
    ["Watchtower Beacon #3"] = {
        ["Automatic Cannon System"] = "自动火炮系统",
    },
}

local TOTAL_PATCHED = 0

local function subName(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return nil end
    return tostring(item.Submarine.Info.Name)
end

local function patchItem(item)
    local name = subName(item)
    local map = name and TARGETS[name] or nil
    if map == nil then return false end
    local label = item:GetComponentString("ItemLabel")
    if label == nil then return false end
    local src = tostring(label.Text)
    local dst = map[src]
    if dst == nil or dst == src then return false end
    label.Text = dst
    TOTAL_PATCHED = TOTAL_PATCHED + 1
    return true
end

local function auditTargets()
    local observed, residual = 0, 0
    local samples = {}
    for _, item in pairs(Item.ItemList) do
        local name = subName(item)
        local map = name and TARGETS[name] or nil
        if map ~= nil then
            local label = item:GetComponentString("ItemLabel")
            if label ~= nil then
                local src = tostring(label.Text)
                if map[src] ~= nil then
                    observed = observed + 1
                    residual = residual + 1
                    if #samples < 12 then table.insert(samples, name .. ":" .. src) end
                end
            end
        end
    end
    print("[QYZ MCFE CN] target labels observed=" .. tostring(observed) .. " residual=" .. tostring(residual) .. " cumulative=" .. tostring(TOTAL_PATCHED))
    if #samples > 0 then print("[QYZ MCFE CN] residual samples=" .. table.concat(samples, " || ")) end
end

local function patchAll(audit)
    local changed = 0
    for _, item in pairs(Item.ItemList) do if patchItem(item) then changed = changed + 1 end end
    print("[QYZ MCFE CN] patched ItemLabel count=" .. tostring(changed) .. " cumulative=" .. tostring(TOTAL_PATCHED))
    if audit then auditTargets() end
end

print("[QYZ MCFE CN] runtime support loaded v1.0")
Hook.Add("roundStart", "qyz.mcfe.cn.roundstart", function()
    Timer.Wait(function() patchAll(false) end, 250)
    Timer.Wait(function() patchAll(false) end, 1500)
    Timer.Wait(function() patchAll(false) end, 4000)
    Timer.Wait(function() patchAll(false) end, 7000)
    Timer.Wait(function() patchAll(true) end, 10000)
end)
Hook.Add("item.created", "qyz.mcfe.cn.itemcreated", function(item) Timer.Wait(function() patchItem(item) end, 1) end)
Hook.Add("signalReceived", "qyz.mcfe.cn.signal", function(signal, connection)
    if connection == nil or connection.Item == nil or tostring(connection.Name) ~= "set_text" then return end
    Timer.Wait(function() patchItem(connection.Item) end, 1)
end)
