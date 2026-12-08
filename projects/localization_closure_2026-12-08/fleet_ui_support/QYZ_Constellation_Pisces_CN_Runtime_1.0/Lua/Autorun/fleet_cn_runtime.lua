local TARGET_SUB = "双鱼座~Pisces"
local LABELS = {
    ["Undocking"] = "正在脱离对接",
    ["Docking"] = "正在对接",
    ["Close Hatch"] = "关闭舱门",
    ["Open Hatch"] = "打开舱门",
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
    print("[QYZ Fleet CN][3724580862] patched ItemLabel count=" .. tostring(changed))
end

print("[QYZ Fleet CN][3724580862] runtime support loaded for " .. TARGET_SUB)
Hook.Add("roundStart", "qyz.fleetcn.3724580862.roundstart", patchAll)
Hook.Add("item.created", "qyz.fleetcn.3724580862.itemcreated", function(item)
    patchItem(item)
end)
