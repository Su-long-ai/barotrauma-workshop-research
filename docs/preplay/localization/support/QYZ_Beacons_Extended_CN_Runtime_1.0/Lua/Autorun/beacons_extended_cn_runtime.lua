-- QYZ Beacons Extended CN Runtime 1.0
-- Narrow runtime compatibility layer for direct .sub ItemLabel strings.
-- Scope = exact submarine name + exact source text; no global replacement.

local TARGETS = {
    ["BeaconSING09A"] = { ["Test"] = "测试" },
    ["BeaconSING09B"] = { ["Test"] = "测试" },
    ["BeaconEK04"] = {
        ["AIRLOCK"] = "气闸",
        ["WANTED"] = "通缉",
        ["Reward: 60,000mk"] = "赏金：60,000mk",
        ["Dead Or Deader"] = "死，或死得更透",
    },
    ["BeaconRYR03"] = {
        ["LOCK"] = "锁定",
        ["DOWN"] = "下",
    },
}

local TOTAL_PATCHED = 0

local function subName(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return nil end
    return tostring(item.Submarine.Info.Name)
end

local function patchItem(item)
    local name = subName(item)
    local map = name and TARGETS[name] or nil
    if map == nil then return false end
    local label = item:GetComponentString("ItemLabel")
    if label == nil then return false end
    local src = tostring(label.Text)
    local dst = map[src]
    if dst == nil or dst == src then return false end
    label.Text = dst
    TOTAL_PATCHED = TOTAL_PATCHED + 1
    return true
end

local function auditTargets()
    local observed, residual = 0, 0
    local samples = {}
    for _, item in pairs(Item.ItemList) do
        local name = subName(item)
        local map = name and TARGETS[name] or nil
        if map ~= nil then
            local label = item:GetComponentString("ItemLabel")
            if label ~= nil then
                local src = tostring(label.Text)
                if map[src] ~= nil then
                    observed = observed + 1
                    residual = residual + 1
                    if #samples < 8 then table.insert(samples, name .. ":" .. src) end
                end
            end
        end
    end
    print("[QYZ BEACONS CN] target labels observed=" .. tostring(observed) .. " residual=" .. tostring(residual) .. " cumulative=" .. tostring(TOTAL_PATCHED))
    if #samples > 0 then print("[QYZ BEACONS CN] residual samples=" .. table.concat(samples, " || ")) end
end

local function patchAll(audit)
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        if patchItem(item) then changed = changed + 1 end
    end
    print("[QYZ BEACONS CN] patched ItemLabel count=" .. tostring(changed) .. " cumulative=" .. tostring(TOTAL_PATCHED))
    if audit then auditTargets() end
end

print("[QYZ BEACONS CN] runtime support loaded v1.0")

Hook.Add("roundStart", "qyz.beacons.cn.roundstart", function()
    Timer.Wait(function() patchAll(false) end, 250)
    Timer.Wait(function() patchAll(false) end, 1500)
    Timer.Wait(function() patchAll(false) end, 4000)
    Timer.Wait(function() patchAll(false) end, 7000)
    Timer.Wait(function() patchAll(true) end, 10000)
end)

Hook.Add("item.created", "qyz.beacons.cn.itemcreated", function(item)
    -- item.created can run during async StartRound; do not enter LuaCsTimer here.
    patchItem(item)
end)

Hook.Add("signalReceived", "qyz.beacons.cn.signal", function(signal, connection)
    if connection == nil or connection.Item == nil then return end
    if tostring(connection.Name) ~= "set_text" then return end
    Timer.Wait(function() patchItem(connection.Item) end, 1)
end)
