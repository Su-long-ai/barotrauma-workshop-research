local LABELS = {
    ["CRUX  欧若拉号  MK-X"] = {
        ["CRUX"] = "南十字座",
        ["AUROA"] = "欧若拉"
    },
    ["[LRSS] D-15歼星舰"] = {
        ["SEEDS"] = "种子"
    },
    ["【TSM】重型火力支援舰 '关外'"] = {
        ["[AMMUNITION]"] = "[弹药]",
        ["battery indicator"] = "电池指示",
        ["Large Turrets"] = "大型炮塔",
        ["Deconstructor"] = "解构仪",
        ["Turrets"] = "炮塔",
        ["weapon"] = "武器"
    },
    ["Remora Plus"] = {
        ["Nah"] = "无",
        ["ENERGY SUPPLY"] = "能源供应"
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
    print("[QYZ Fleet NEXT CN] patched " .. subName .. " :: " .. old .. " -> " .. replacement)
    return true
end

local function patchAll()
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        if patchItem(item) then changed = changed + 1 end
    end
    for subName, _ in pairs(LABELS) do
        print("[QYZ Fleet NEXT CN] summary " .. subName .. " changed_now=" .. tostring(changed) .. " cumulative=" .. tostring(TOTALS[subName] or 0))
    end
end

print("[QYZ Fleet NEXT CN] runtime support loaded")
Hook.Add("roundStart", "qyz.fleet.next.cn.roundstart", patchAll)
Hook.Add("item.created", "qyz.fleet.next.cn.itemcreated", function(item)
    patchItem(item)
end)
