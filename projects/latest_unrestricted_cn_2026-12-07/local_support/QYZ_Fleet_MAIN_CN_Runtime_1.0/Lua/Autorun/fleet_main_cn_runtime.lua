local LABELS = {
    ["双鱼座~Pisces"] = {
        ["Undocking"] = "脱离对接",
        ["Docking"] = "对接",
        ["Close Hatch"] = "关闭舱门",
        ["Open Hatch"] = "打开舱门"
    },
    ["【TSM】重型火力支援舰 '关外'"] = {
        ["[AMMUNITION]"] = "[弹药]",
        ["battery indicator"] = "电池指示",
        ["Large Turrets"] = "大型炮塔"
    },
    ["Typhoon-Is-C -100th-"] = {
        ["Main Electrical"] = "主电力",
        ["Ballast"] = "压载舱",
        ["Ballast C"] = "C号压载舱",
        ["Flora Mode"] = "菌群模式",
        ["Ballast B"] = "B号压载舱",
        ["Ballast A"] = "A号压载舱",
        ["Welcome aboard"] = "欢迎登舰",
        ["Hatch Lock"] = "舱门锁",
        ["ESCAPE POD"] = "逃生舱",
        ["BE ADVISED!"] = "请注意！",
        ["The Esacpe Pod has no control system and will constantly float upwards."] = "逃生舱没有控制系统，会持续向上漂浮。",
        ["Personnel inside should activate the beacon and wait for rescue."] = "舱内人员应启动信标并等待救援。",
        ["Once the Pod is detached, it can only be open when docked with rescue ships or with brute force."] = "逃生舱脱离后，只能在与救援船对接时打开，或用蛮力强行开启。",
        ["Alarm Bell"] = "警报铃",
        ["Escape into the cold Europa ocean is not a good idea, but when the shit hits the fan, you ganna do what you ganna do."] = "跳进欧罗巴冰冷海水绝非明智之举，但真到了生死关头，也只能放手一搏。"
    }
}

local TOTALS = {}

local function patchItem(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return false end
    local subName = tostring(item.Submarine.Info.Name)
    local byText = LABELS[subName]
    if byText == nil then return false end

    local label = item:GetComponentString("ItemLabel")
    if label == nil then return false end

    local old = tostring(label.Text)
    local replacement = byText[old]
    if replacement == nil then return false end

    label.Text = replacement
    TOTALS[subName] = (TOTALS[subName] or 0) + 1
    print("[QYZ Fleet MAIN CN] patched " .. subName .. " :: " .. old)
    return true
end

local function patchAll()
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        if patchItem(item) then changed = changed + 1 end
    end
    for subName, _ in pairs(LABELS) do
        print("[QYZ Fleet MAIN CN] summary " .. subName .. " changed_now=" .. tostring(changed) .. " cumulative=" .. tostring(TOTALS[subName] or 0))
    end
end

print("[QYZ Fleet MAIN CN] runtime support loaded")
Hook.Add("roundStart", "qyz.fleet.main.cn.roundstart", patchAll)
Hook.Add("item.created", "qyz.fleet.main.cn.itemcreated", function(item)
    patchItem(item)
end)
