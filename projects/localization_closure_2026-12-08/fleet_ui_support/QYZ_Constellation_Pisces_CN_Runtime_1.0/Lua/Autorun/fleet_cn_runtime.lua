local TARGET_SUB = "双鱼座~Pisces"
local LABELS = {
    ["Undocking"] = "正在脱离对接",
    ["Docking"] = "正在对接",
    ["Close Hatch"] = "关闭舱门",
    ["Open Hatch"] = "打开舱门",
}

LuaUserData.RegisterType("Barotrauma.NetLimitedString")
local NetLimitedString = LuaUserData.CreateStatic("Barotrauma.NetLimitedString", true)

local function patchItem(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return 0 end
    if tostring(item.Submarine.Info.Name) ~= TARGET_SUB then return 0 end
    local box = item:GetComponentString("CircuitBox")
    if box == nil or box.Labels == nil then return 0 end
    local changed = 0
    for i = 1, #box.Labels do
        local node = box.Labels[i]
        if node ~= nil and node.HeaderText ~= nil then
            local old = tostring(node.HeaderText.Value)
            local replacement = LABELS[old]
            if replacement ~= nil then
                local body = node.BodyText
                box.RenameLabel(node, node.Color, NetLimitedString(replacement), body)
                changed = changed + 1
            end
        end
    end
    return changed
end

local function patchAll()
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        changed = changed + patchItem(item)
    end
    print("[QYZ Fleet CN][3724580862] patched CircuitBoxLabel count=" .. tostring(changed))
end

print("[QYZ Fleet CN][3724580862] runtime support loaded for " .. TARGET_SUB)
Hook.Add("roundStart", "qyz.fleetcn.3724580862.roundstart", patchAll)
Hook.Add("item.created", "qyz.fleetcn.3724580862.itemcreated", function(item)
    patchItem(item)
end)
