-- Disposable instrumentation: read the actual registry without spawning items.
local function hasPrefab(name)
    local key = Identifier(name)
    local all = ItemPrefab.Prefabs
    if not all.ContainsKey(key) then return false end
    local prefab = all[key]
    return prefab ~= nil and tostring(prefab.Identifier) == name
end

Hook.Add("roundStart", "qyz.ea.merchant_registry", function()
    local ok, good, stale = pcall(function()
        return hasPrefab("scp_357round"), hasPrefab("scp_357mag")
    end)
    if ok and good and not stale then
        print("[QYZ EA Registry Probe] PASS scp_357round present; scp_357mag absent")
    else
        print("[QYZ EA Registry Probe] FAIL; target registry not proven")
    end
end)
