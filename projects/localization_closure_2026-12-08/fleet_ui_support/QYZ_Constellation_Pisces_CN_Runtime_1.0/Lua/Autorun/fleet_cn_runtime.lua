local TARGET_SUB = "双鱼座~Pisces"
local LABELS = {
    ["Undocking"] = "正在脱离对接",
    ["Docking"] = "正在对接",
    ["Close Hatch"] = "关闭舱门",
    ["Open Hatch"] = "打开舱门",
}

print("[QYZ Fleet CN][3724580862] phase=begin")

local registerOk, registerErr = pcall(function()
    LuaUserData.RegisterType("Barotrauma.NetLimitedString")
end)
print("[QYZ Fleet CN][3724580862] register NetLimitedString ok=" .. tostring(registerOk) .. " err=" .. tostring(registerErr))

local staticOk, NetLimitedString = pcall(function()
    return LuaUserData.CreateStatic("Barotrauma.NetLimitedString", true)
end)
print("[QYZ Fleet CN][3724580862] create NetLimitedString static ok=" .. tostring(staticOk) .. " value=" .. tostring(NetLimitedString))
if not staticOk or NetLimitedString == nil then
    return
end

local function patchItem(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return 0 end
    if tostring(item.Submarine.Info.Name) ~= TARGET_SUB then return 0 end
    local box = item:GetComponentString("CircuitBox")
    if box == nil or box.Labels == nil then return 0 end
    local changed = 0
    for _, node in pairs(box.Labels) do
        if node ~= nil and node.HeaderText ~= nil then
            local old = tostring(node.HeaderText.Value)
            local replacement = LABELS[old]
            if replacement ~= nil then
                local ok, err = pcall(function()
                    node.EditText(NetLimitedString(replacement), node.BodyText)
                end)
                if ok then
                    changed = changed + 1
                else
                    print("[QYZ Fleet CN][3724580862] EditText failed old=" .. old .. " err=" .. tostring(err))
                end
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
