local TARGETS = {
    ["scavie"] = true,
    ["aa019creature"] = true,
    ["artefactcrab"] = true,
    ["aa280"] = true
}

print("[QYZ AA Probe] loaded")
Hook.Add("character.created", "qyz.aa.entity.created", function(character)
    if character == nil then return end
    local species = tostring(character.SpeciesName)
    local low = string.lower(species)
    if TARGETS[low] then
        print("[QYZ AA Probe] character=" .. low)
    end
end)
