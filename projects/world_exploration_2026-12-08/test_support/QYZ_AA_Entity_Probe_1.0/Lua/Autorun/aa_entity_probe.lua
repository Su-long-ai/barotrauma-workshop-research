print("[QYZ AA Probe] loaded")
Hook.Add("character.created", "qyz.aa.entity.created", function(character)
    if character == nil then return end
    local species = string.lower(tostring(character.SpeciesName))
    if species ~= "human" and species ~= "" then
        print("[QYZ AA Probe] character=" .. species)
    end
end)
