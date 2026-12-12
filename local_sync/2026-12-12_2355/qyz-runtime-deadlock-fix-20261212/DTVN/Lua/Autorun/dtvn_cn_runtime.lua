-- QYZ DTV-N CN Runtime 1.0
-- Narrow runtime localization layer for Workshop 3851090051.
-- Does not vendor or modify DTV-N Workshop assets.

local DESCRIPTIONS = {
    ["DTV-N"] = "本舰由木卫二后裔使用的运输舰深度改装而来，配备多种模块与武器，并扩建了机库，可容纳无人机和战斗穿梭艇。",
    ["N-01 Shuttle"] = "该穿梭艇兼顾侦察、运输与战斗，但耗电较高，不利于长期作业，且操控难度较高，需要熟练船员才能稳定发挥。",
    ["Recon Drone"] = "这是一架小型坚固的侦察无人机，操控简单、视野开阔，但速度较慢且补给不便。",
    ["DPV - 1"] = "潜水推进载具",
}

local LABELS = {
    ["Fuel"] = "燃料",
    ["Battery"] = "电池",
    ["Coils"] = "线圈",
    ["Recon"] = "侦察",
    ["Bomber"] = "轰炸",
    ["DEPTH CHARGE"] = "深水炸弹",
    ["! CAUTION !"] = "！警告！",
    ["N - 01 Shuttle"] = "N-01 穿梭艇",
}

local TARGET_SUBS = {
    ["DTV-N"] = true,
    ["N-01 Shuttle"] = true,
    ["Recon Drone"] = true,
    ["DPV - 1"] = true,
    ["Bomber Drone"] = true,
}

local patchedDescriptions = 0
local patchedLabels = 0

local function subName(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return nil end
    return tostring(item.Submarine.Info.Name)
end

local function patchDescriptions()
    local changed = 0
    for _, sub in pairs(Submarine.Loaded) do
        if sub ~= nil and sub.Info ~= nil then
            local name = tostring(sub.Info.Name)
            local dst = DESCRIPTIONS[name]
            if dst ~= nil and tostring(sub.Info.Description) ~= dst then
                sub.Info.Description = dst
                changed = changed + 1
                patchedDescriptions = patchedDescriptions + 1
            end
        end
    end
    return changed
end

local function patchItem(item)
    local name = subName(item)
    if name == nil or TARGET_SUBS[name] ~= true then return false end
    local label = item:GetComponentString("ItemLabel")
    if label == nil then return false end
    local src = tostring(label.Text)
    local dst = LABELS[src]
    if dst == nil or dst == src then return false end
    label.Text = dst
    patchedLabels = patchedLabels + 1
    return true
end

local function patchLabels()
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        if patchItem(item) then changed = changed + 1 end
    end
    return changed
end

local function audit()
    local unresolvedLabels = 0
    local unresolvedDescriptions = 0
    for _, item in pairs(Item.ItemList) do
        local name = subName(item)
        if name ~= nil and TARGET_SUBS[name] == true then
            local label = item:GetComponentString("ItemLabel")
            if label ~= nil and LABELS[tostring(label.Text)] ~= nil then
                unresolvedLabels = unresolvedLabels + 1
            end
        end
    end
    for _, sub in pairs(Submarine.Loaded) do
        if sub ~= nil and sub.Info ~= nil then
            local name = tostring(sub.Info.Name)
            local expected = DESCRIPTIONS[name]
            if expected ~= nil and tostring(sub.Info.Description) ~= expected then
                unresolvedDescriptions = unresolvedDescriptions + 1
            end
        end
    end
    print("[QYZ DTVN CN] audit unresolved_labels=" .. tostring(unresolvedLabels)
        .. " unresolved_descriptions=" .. tostring(unresolvedDescriptions)
        .. " patched_labels=" .. tostring(patchedLabels)
        .. " patched_descriptions=" .. tostring(patchedDescriptions))
end

local function patchAll(doAudit)
    local d = patchDescriptions()
    local l = patchLabels()
    print("[QYZ DTVN CN] pass descriptions=" .. tostring(d) .. " labels=" .. tostring(l))
    if doAudit then audit() end
end

print("[QYZ DTVN CN] runtime support loaded v1.0")
Hook.Add("roundStart", "qyz.dtvn.cn.roundstart", function()
    Timer.Wait(function() patchAll(false) end, 250)
    Timer.Wait(function() patchAll(false) end, 1500)
    Timer.Wait(function() patchAll(false) end, 4000)
    Timer.Wait(function() patchAll(true) end, 8000)
end)
Hook.Add("item.created", "qyz.dtvn.cn.itemcreated", function(item)
    -- Avoid LuaCsTimer from item-created callbacks during async StartRound.
    local name = subName(item)
    if name == nil or TARGET_SUBS[name] ~= true then return end
    patchItem(item)
end)
Hook.Add("signalReceived", "qyz.dtvn.cn.signal", function(signal, connection)
    if connection == nil or connection.Item == nil then return end
    if tostring(connection.Name) ~= "set_text" then return end
    local name = subName(connection.Item)
    if name == nil or TARGET_SUBS[name] ~= true then return end
    local value = signal ~= nil and tostring(signal.value or signal.Value or "") or ""
    if LABELS[value] == nil then return end
    Timer.Wait(function() patchItem(connection.Item) end, 1)
end)
