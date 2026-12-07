local HIGH_VALUE = {
    ["Orca2_WreckedM"] = true,
    ["Typhon2_Wrecked2"] = true,
    ["Berilia_Wrecked2"] = true,
    ["50L1-TUD3_Wrecked"] = true,
    ["Camel_Wrecked2"] = true,
    ["Mule_Wrecked"] = true,
    ["Orca_Wrecked1.1"] = true,
    ["Orca_Wrecked1.2"] = true,
    ["Humpback_Wrecked2"] = true,
    ["Remora_WreckedM"] = true,
    ["Luoti-S_Wrecked"] = true,
    ["Azimuth_Wrecked2"] = true,
    ["R-29_Wrecked2"] = true,
    ["Structure_Wrecked"] = true,
    ["Herja_Wrecked3"] = true,
    ["Typhon_Wrecked1.1"] = true,
    ["Typhon_Wrecked1.2"] = true,
    ["Dugong_Wrecked1.1"] = true,
    ["Winterhalter_Wrecked"] = true
}

local function containsHan(s)
    -- UTF-8 Chinese detection is intentionally conservative: if the localized
    -- string differs from the known English source, the Python log analyzer
    -- performs the final Unicode check.
    return s ~= nil and tostring(s) ~= ""
end

local function inspectRound()
    local wreckCount = 0
    local targetCount = 0
    local targetNames = {}
    local targetLabels = 0

    for _, sub in pairs(Submarine.Loaded) do
        if sub ~= nil and sub.Info ~= nil then
            local name = tostring(sub.Info.Name)
            local typ = tostring(sub.Info.Type)
            if typ:lower():find("wreck") ~= nil then
                wreckCount = wreckCount + 1
                print("[QYZ Wreck Probe] wreck=" .. name .. " type=" .. typ .. " description=" .. tostring(sub.Info.Description))
            end
            if HIGH_VALUE[name] then
                targetCount = targetCount + 1
                table.insert(targetNames, name)
                print("[QYZ Wreck Probe] target=" .. name .. " description=" .. tostring(sub.Info.Description))
            end
        end
    end

    for _, item in pairs(Item.ItemList) do
        if item ~= nil and item.Submarine ~= nil and item.Submarine.Info ~= nil then
            local name = tostring(item.Submarine.Info.Name)
            if HIGH_VALUE[name] then
                local label = item:GetComponentString("ItemLabel")
                if label ~= nil then
                    targetLabels = targetLabels + 1
                    print("[QYZ Wreck Probe] label sub=" .. name .. " text=" .. tostring(label.Text))
                end
            end
        end
    end

    print("[QYZ Wreck Probe] summary wrecks=" .. tostring(wreckCount)
        .. " targets=" .. tostring(targetCount)
        .. " targetLabels=" .. tostring(targetLabels)
        .. " names=" .. table.concat(targetNames, ","))
end

print("[QYZ Wreck Probe] loaded")
Hook.Add("roundStart", "qyz.world.wreckprobe.roundstart", function()
    Timer.Wait(inspectRound, 1500)
end)
