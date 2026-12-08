local TARGET_SUB = "【TSM】重型火力支援舰 '关外'"
local LABELS = {
    ["[AMMUNITION]"] = "【弹药】",
    ["battery indicator"] = "电池指示器",
    ["Large Turrets"] = "大型炮塔",
}

local function patchItem(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return false end
    if tostring(item.Submarine.Info.Name) ~= TARGET_SUB then return false end
    local label = item:GetComponentString("ItemLabel")
    if label == nil then return false end
    local old = tostring(label.Text)
    local replacement = LABELS[old]
    if replacement == nil then return false end
    label.Text = replacement
    return true
end

local function patchAll()
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        if patchItem(item) then changed = changed + 1 end
    end
    print("[QYZ Fleet CN][2852411866] patched ItemLabel count=" .. tostring(changed))
end

print("[QYZ Fleet CN][2852411866] runtime support loaded for " .. TARGET_SUB)
Hook.Add("roundStart", "qyz.fleetcn.2852411866.roundstart", patchAll)
Hook.Add("item.created", "qyz.fleetcn.2852411866.itemcreated", function(item)
    patchItem(item)
end)
