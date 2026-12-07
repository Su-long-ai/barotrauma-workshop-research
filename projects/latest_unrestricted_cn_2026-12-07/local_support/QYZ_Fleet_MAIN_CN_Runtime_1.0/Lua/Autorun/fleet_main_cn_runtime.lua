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
    ["Humpback Großreinigung"] = {
        ["Total session"] = "总航行时间",
        ["Railgun loader"] = "轨道炮装填器",
        ["Emergency Exit | Аварийный выход"] = "紧急出口",
        ["Lights control"] = "灯光控制",
        ["Undocking by pressing LMB"] = "按鼠标左键脱离对接",
        ["Delay to detonation from creature detect"] = "探测到生物后的引爆延迟",
        ["Delay to activation of sensors after launch"] = "发射后的传感器启用延迟",
        ["Ballast control"] = "压载舱控制",
        ["Engine control"] = "引擎控制",
        ["ID label control"] = "ID标签控制",
        ["Calculating frequencies from ID"] = "根据ID计算频率",
        ["Default ID to control (changes to ID of dock when docked to torpedo dock)"] = "默认控制ID（与鱼雷坞对接时切换为对接端ID）",
        ["Visualization of time before detonate"] = "引爆倒计时显示",
        ["Detector light"] = "探测器指示灯",
        ["Detonation control"] = "引爆控制",
        ["Camera block after detonation"] = "引爆后摄像头锁定"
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

local PREFIX_LABELS = {
    ["Humpback Großreinigung"] = {
        {
            prefix = "[Campaign ver. Less starting items] Modernization of the Humpback",
            replacement = "【战役版·减少初始物资】座头鲸现代化改装版：保留原潜艇主要节点布局，并面向小型船员组优化。"
        },
        {
            prefix = "\"Bargedod\" shuttle created by uninstalling \"e-tech\" power core",
            replacement = "“Bargedod”穿梭艇由其前身“Bargedoth”拆除“e-tech”动力核心后改造而成，仍具备可靠电源和足够自卫火力。"
        }
    }
}

local TOTALS = {}

local function replacementFor(subName, old)
    local byText = LABELS[subName]
    if byText ~= nil and byText[old] ~= nil then
        return byText[old]
    end
    local prefixes = PREFIX_LABELS[subName]
    if prefixes ~= nil then
        for _, rule in ipairs(prefixes) do
            if string.sub(old, 1, string.len(rule.prefix)) == rule.prefix then
                return rule.replacement
            end
        end
    end
    return nil
end

local function patchItem(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return false end
    local subName = tostring(item.Submarine.Info.Name)
    if LABELS[subName] == nil and PREFIX_LABELS[subName] == nil then return false end

    local label = item:GetComponentString("ItemLabel")
    if label == nil then return false end

    local old = tostring(label.Text)
    local replacement = replacementFor(subName, old)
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
