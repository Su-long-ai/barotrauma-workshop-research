local TARGET_SUB = "君王不朽号"
local LABELS = {
    ["research station     medical fabricator"] = "研究台     医疗制造台",
    ["AMMUNITION RACK"] = "弹药架",
    ["RAILGUN AMMO"] = "轨道炮弹药",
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
    print("[QYZ Fleet CN][3850064789] patched ItemLabel count=" .. tostring(changed))
end

print("[QYZ Fleet CN][3850064789] runtime support loaded for " .. TARGET_SUB)
Hook.Add("roundStart", "qyz.fleetcn.3850064789.roundstart", patchAll)
Hook.Add("item.created", "qyz.fleetcn.3850064789.itemcreated", function(item)
    patchItem(item)
end)
