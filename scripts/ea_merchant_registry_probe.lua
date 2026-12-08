-- Disposable instrumentation: observes, never spawns or edits gameplay on its own.
Hook.Add("item.created", "qyz.ea.merchant_created", function(item)
    if item == nil or item.Prefab == nil then return end
    if tostring(item.Prefab.Identifier) == "scp_357round" then
        print("[QYZ EA Item Probe] created=scp_357round")
    end
end)
