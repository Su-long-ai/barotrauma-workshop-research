-- Disposable instrumentation: observes, never spawns or edits gameplay on its own.
Hook.Add("item.created", "qyz.ea.merchant_created", function(item)
    if item == nil or item.Prefab == nil then return end
    local id = tostring(item.Prefab.Identifier)
    if id == "scp_357round" or id == "scp_python" then
        print("[QYZ EA Item Probe] created=" .. id)
    end
end)
