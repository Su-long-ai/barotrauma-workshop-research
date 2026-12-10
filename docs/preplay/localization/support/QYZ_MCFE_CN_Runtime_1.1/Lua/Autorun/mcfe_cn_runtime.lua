local MCFE_ID = "3696204435"

local EXACT = {
    ["On/Off"] = "开/关",
    ["Automatic Cannon System"] = "自动火炮系统",
    ["Toggle signal in"] = "切换信号输入",
    ["Good Luck"] = "祝好运",
    ["Automatic Turrets"] = "自动炮塔",
    ["Automatic Coilgun"] = "自动线圈炮",
    ["Automatic Defense"] = "自动防御",
    ["Bobina Superior"] = "上部线圈炮",
    ["Bobina Inferior"] = "下部线圈炮",
    ["Carga de Profundidad"] = "深水炸弹",
    ["Principal"] = "主控",
    ["Fabricador Medico y Escotillas de Atraque"] = "医疗制造台与对接舱口",
    ["Desconstructor , Fabricador y Oxigeno"] = "拆解机、制造台与氧气",
    ["Bombas de Lastre"] = "压载舱泵",
    ["Sala de Comando"] = "指挥室",
    ["Iluminación y Recarga de Oxigeno"] = "照明与氧气补充",
    ["Armas del Submarino"] = "潜艇武器",
    ["  Speed"] = "  速度",
    ["mname.centralaccesspassage"] = "中央通道",
    ["Bateria de Emergencia"] = "应急电池",
    ["Ballast Level"] = "压载水位",
    ["AUTHORIZED PERSONNEL ONLY"] = "仅限授权人员",
    ["Security Room"] = "安保室",
    ["Fuel"] = "燃料",
    ["Reactor Fuel"] = "反应堆燃料",
    ["Reactor Condition"] = "反应堆状态",
    ["Cell Control"] = "牢房控制",
    ["Admin"] = "管理区",
    ["Research"] = "研究",
    ["Monster Detector"] = "怪物探测器",
    ["Diving Suits"] = "潜水服",
    ["Condition :"] = "状态：",
    ["Speed :"] = "速度：",
    ["  Jail / Prision"] = "  牢房",
    ["Monitores de Estado"] = "状态监视器",
    ["Factory / Fabrica"] = "工厂",
    ["Sala Medica"] = "医疗室",
    ["Energy / Energia"] = "能源",
    ["Drone Repairs / Reparaciones de dron"] = "无人机维修",
    ["Automatic Turret"] = "自动炮塔",
    ["Security Turret"] = "安保炮塔",
    ["Speed"] = "速度",
    ["Condition"] = "状态",
    ["Fabricador Medico"] = "医疗制造台",
    ["Baterias de Emergencia"] = "应急电池",
    ["No Mueras Mongol"] = "蒙古号，别死啊",
    ["Fabricator"] = "制造台",
    ["Descontructor"] = "拆解机",
    ["No te mueras"] = "别死啊"
}

local patchedTotal = 0

local function normalize(value)
    local v = tostring(value or "")
    v = string.gsub(v, "\r", " ")
    v = string.gsub(v, "\n", " ")
    v = string.gsub(v, "\194\160", " ")
    v = string.gsub(v, "\226\128\139", "")
    v = string.gsub(v, "^%s+", "")
    v = string.gsub(v, "%s+$", "")
    v = string.gsub(v, "%s+", " ")
    return v
end

local NORMALIZED = {}
for source, replacement in pairs(EXACT) do
    NORMALIZED[normalize(source)] = replacement
end

local function isMCFE(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return false end
    local p = tostring(item.Submarine.Info.FilePath or "")
    return string.find(p, MCFE_ID, 1, true) ~= nil
end

local function translate(value)
    if value == nil then return nil end
    local raw = tostring(value)
    return EXACT[raw] or NORMALIZED[normalize(raw)]
end

local function patchItem(item)
    if not isMCFE(item) then return false end
    local label = item:GetComponentString("ItemLabel")
    if label == nil then return false end
    local replacement = translate(label.Text)
    if replacement == nil or replacement == tostring(label.Text) then return false end
    label.Text = replacement
    patchedTotal = patchedTotal + 1
    return true
end

local function auditKnown()
    local pending = 0
    local samples = {}
    for _, item in pairs(Item.ItemList) do
        if isMCFE(item) then
            local label = item:GetComponentString("ItemLabel")
            if label ~= nil and translate(label.Text) ~= nil then
                pending = pending + 1
                if #samples < 12 then table.insert(samples, normalize(label.Text)) end
            end
        end
    end
    print("[QYZ MCFE CN] pending known hardcoded labels=" .. tostring(pending))
    if #samples > 0 then print("[QYZ MCFE CN] pending samples=" .. table.concat(samples, " || ")) end
    return pending
end

local function patchAll(audit)
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        if patchItem(item) then changed = changed + 1 end
    end
    print("[QYZ MCFE CN] patched=" .. tostring(changed) .. " cumulative=" .. tostring(patchedTotal))
    if audit then auditKnown() end
end

print("[QYZ MCFE CN] runtime support loaded v1.1")
Hook.Add("roundStart", "qyz.mcfe.cn.roundstart", function()
    Timer.Wait(function() patchAll(false) end, 250)
    Timer.Wait(function() patchAll(false) end, 1500)
    Timer.Wait(function() patchAll(false) end, 4000)
    Timer.Wait(function() patchAll(false) end, 7000)
    Timer.Wait(function() patchAll(true) end, 10000)
end)
Hook.Add("item.created", "qyz.mcfe.cn.itemcreated", function(item)
    Timer.Wait(function() patchItem(item) end, 1)
end)
Hook.Add("signalReceived", "qyz.mcfe.cn.signal", function(signal, connection)
    if connection == nil or connection.Item == nil then return end
    if tostring(connection.Name) ~= "set_text" then return end
    Timer.Wait(function() patchItem(connection.Item) end, 1)
end)
