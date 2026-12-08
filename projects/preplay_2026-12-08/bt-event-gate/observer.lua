-- Runner-only observer and selector for registered native events. Never directly spawn fauna.
local Q = { phase = "natural", armed = nil, rows = {}, serial = 0 }
QYZBT = Q

local function addkind(name)
    local good, desc = pcall(LuaUserData.RegisterType, "Barotrauma."..name)
    if good and desc then return desc end
    if Descriptors then return Descriptors["Barotrauma."..name] end
end

local function clean(v)
    return tostring(v or "-"):gsub("[|\r\n]", "_")
end
local function say(kind,...)
    local out={"QYZBT",kind}
    for _,v in ipairs({...}) do out[#out+1]=clean(v) end
    print(table.concat(out,"|"))
end

for _,name in ipairs({"Event","EventSet","EventPrefab","ContentFile","ContentPath",
                        "CharacterPrefab","ContentPackage","MonsterEvent","ContentXElement",
                        "EventSet+SubEventPrefab","EventManager","GameSession"}) do addkind(name) end

local function source(p)
    local ok,file=pcall(function() return tostring(p.ContentFile.Path) end)
    if not ok then return "-" end
    local n = file:gsub("\\", "/")
    return n:match("[Ll]ocal[Mm]ods/(.*)$") or n:match("([Cc]ontent/.*)$") or n:match("([^/]+)$") or "-"
end
local function xmlIndex(element)
    local a={}
    while element and element.Parent do
        local i=0
        for _ in element.ElementsBeforeSelf() do i=i+1 end
        table.insert(a,1,tostring(i))
        element=element.Parent
    end
    return table.concat(a,",")
end
local relevant={watcherold=true,charybdisdol=true,watcher=true,charybdis=true,crawler=true,mudraptor=true,hammerhead=true,watcherwanderer=true,yellowboy_hatchling=true}
local function guarded(kind, fn)
    return function(instance,pt)
        local ok,err=pcall(fn,instance,pt)
        if not ok and not Q[kind] then Q[kind]=true; say("ERROR",kind,err) end
    end
end
local function emitmonsters(instance,row,where)
    local total=0
    for c in instance.Monsters do
        local id=clean(c.ID)
        local species=clean(c.SpeciesName):lower()
        local released=not c.DisabledByEvent
        local enabled=c.Enabled and released
        total=total+1
        if not row["i"..id] then
            row["i"..id]=true
            say("CREATED",row.serial,row.mode,row.ident,id,species,enabled and "1" or "0")
        end
        if released and not row["r"..id] then
            row["r"..id]=true
            say("RELEASED",row.serial,row.mode,row.ident,id,species,where)
        end
        if enabled and not row["a"..id] then
            row["a"..id]=true
            say("ACTIVE",row.serial,row.mode,row.ident,id,species,where)
        end
    end
    return total
end

local function oninit(x,pt)
    local id=tostring(x.Prefab.Identifier)
    local species=tostring(x.SpeciesName):lower()
    local location=source(x.Prefab)
    if not relevant[species] and not location:lower():find("randommissionevents.xml",1,true) then return end
    local phase=Q.phase
    local mode=phase=="natural" and "natural" or "background"
    if Q.armed and x.Equals(Q.armed) then mode="forced"; Q.armed=nil end
    Q.serial=Q.serial+1
    -- Stringify the managed identity supplied by the event; .NET table keys use Lua userdata identity.
    local row={mode=mode,serial=Q.serial,ident=id,ref=x}
    Q.rows[#Q.rows+1]=row
    local owner=x.Prefab.ContentPackage and x.Prefab.ContentPackage.Name or "-"
    local parent=x.ParentSet and tostring(x.ParentSet.Identifier) or "-"
    local index=(mode=="forced" or relevant[species]) and xmlIndex(x.Prefab.ConfigElement) or "-"
    say("EVENT",row.serial,mode,id,species,owner,location,parent,x.MinAmount,x.MaxAmount,index)
    say("INITCOUNT",row.serial,emitmonsters(x,row,"init"))
end
local setup,err=pcall(function()
    Hook.Patch("qyzbt.observe.init","Barotrauma.MonsterEvent","InitEventSpecific",
      {"Barotrauma.EventSet"},guarded("init",oninit),Hook.HookMethodType.After)
    -- Timed passive probes avoid writing or invoking the event and retain its own instance/IDs.
    Hook.Add("think","qyzbt.observe.tick",function()
       local now=Timer.GetTime()
       if Q.last and now-Q.last<0.5 then return end
       Q.last=now
       for _,row in ipairs(Q.rows) do guarded("poll",function(x) emitmonsters(x,row,"live") end)(row.ref,nil) end
    end)
    Hook.Add("roundEnd","qyzbt.observe.end",function() Q.rows={}; Q.armed=nil; Q.phase="natural" end)
end)
if not setup then say("ERROR","observer",err) else say("READY","natural") end
-- The stock console dictionary deduplicates identifiers. Select the exact registered
-- prefab by package path + all-child XML index; then use the stock console's two native calls.
function Q.force(id, expectedPath, index, species)
    Q.phase="forced_window"
    local ok,err=pcall(function()
        local E=LuaUserData.CreateStatic("Barotrauma.EventSet")
        local hits={}
        local function maybe(prefab)
            if tostring(prefab.Identifier):lower()==id:lower()
                and source(prefab):lower()==expectedPath
                and xmlIndex(prefab.ConfigElement)==index
                and tostring(prefab.ConfigElement.GetAttributeString("characterfile","")):lower()==species then
                hits[#hits+1]=prefab
            end
        end
        local function scanSet(set)
            for entry in set.EventPrefabs do
                for prefab in entry.EventPrefabs do maybe(prefab) end
            end
            for child in set.ChildSets do scanSet(child) end
        end
        for set in E.Prefabs do
            if source(set):lower()==expectedPath then scanSet(set) end
        end
        -- Standalone registered source may not itself be nested in any active set.
        if #hits==0 then
            for prefab in E.GetAllEventPrefabs() do maybe(prefab) end
        end
        if #hits~=1 then say("FORCE_RESULT",id,"SOURCE_MATCH_COUNT",#hits); return end
        local manager=Game.GameSession.EventManager
        local native=hits[1].CreateInstance(manager.RandomSeed)
        if not native then say("FORCE_RESULT",id,"LEVEL_REQUIREMENTS_DENIED",1); return end
        Q.armed=native
        manager.ActivateEvent(native)
        say("FORCE_RESULT",id,"ACTIVATED",1)
    end)
    if not ok then say("ERROR","force",err); say("FORCE_RESULT",id,"ERROR",0) end
end
function Q.done() Q.armed=nil; Q.phase="background"; say("DONE","force") end

function Q.registry()
    local good,err=pcall(function()
        local P=LuaUserData.CreateStatic("Barotrauma.CharacterPrefab")
        for _,id in ipairs({"watcherold","charybdisdol","watcherwanderer","yellowboy_hatchling","watcher","charybdis","crawler"}) do
            local cp=P.FindBySpeciesName(Identifier(id))
            if cp then say("REGISTRY",id,"present",tostring(cp.Identifier),source(cp))
            else say("REGISTRY",id,"missing","-","-") end
        end
    end)
    if not good then say("ERROR","registry",err) end
    say("REGISTRY_DONE",good and "ok" or "error")
end
