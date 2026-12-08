local SOFA = {
    ["BeaconStation_Wrecked"] = true,
    ["Station1_Wrecked"] = true, ["Station2_Wrecked"] = true, ["Station3_Wrecked"] = true,
    ["Station4_Wrecked"] = true, ["Station5_Wrecked"] = true, ["Station6_Wrecked"] = true,
    ["Station7_Wrecked"] = true, ["Station8_Wrecked"] = true, ["Station9_Wrecked"] = true,
    ["Station10_Wrecked"] = true, ["Station11_Wrecked"] = true, ["Station12_Wrecked"] = true,
    ["Station13_Wrecked"] = true, ["Station14_Wrecked"] = true, ["Station15_Wrecked"] = true,
    ["Station16_Wrecked"] = true, ["Station17_Wrecked"] = true, ["Station18_Wrecked"] = true,
    ["Station19_Wrecked"] = true
}

local function inspectRound()
    local allWrecks = 0
    local sofaCount = 0
    local names = {}
    for _, sub in pairs(Submarine.Loaded) do
        if sub ~= nil and sub.Info ~= nil then
            local name = tostring(sub.Info.Name)
            local typ = tostring(sub.Info.Type)
            if typ:lower():find("wreck") ~= nil then
                allWrecks = allWrecks + 1
            end
            if SOFA[name] then
                sofaCount = sofaCount + 1
                table.insert(names, name)
                print("[QYZ SOFA Probe] target=" .. name .. " type=" .. typ)
            end
        end
    end
    print("[QYZ SOFA Probe] summary allWrecks=" .. tostring(allWrecks)
        .. " sofa=" .. tostring(sofaCount)
        .. " names=" .. table.concat(names, ","))
end

print("[QYZ SOFA Probe] loaded")
Hook.Add("roundStart", "qyz.sofa.wreckprobe.roundstart", function()
    Timer.Wait(inspectRound, 1500)
end)
