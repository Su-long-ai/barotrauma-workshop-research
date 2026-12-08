-- First-party, runner-only event observer. No fauna spawning, timers, edits, or clients.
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
                        "CharacterPrefab","ContentPackage","MonsterEvent"}) do addkind(name) end
local desc=addkind("MonsterEvent") or (Descriptors and Descriptors["Barotrauma.MonsterEvent"])
local made,problem=pcall(LuaUserData.MakeFieldAccessible,desc,"monsters")
if not made then say("ERROR","monsters_access",problem) end

local function source(p)
    local ok,file=pcall(function() return tostring(p.ContentFile.Path) end)
    if not ok then return "-" end
    local n = file:gsub("\\", "/")
    return n:match("[Ll]ocal[Mm]ods/(.*)$") or n:match("([Cc]ontent/.*)$") or n:match("([^/]+)$") or "-"
end

local relevant={watcherold=true,charybdisdol=true,watcher=true,charybdis=true}
local function guarded(kind, fn)
    return function(instance,pt)
        local ok,err=pcall(fn,instance,pt)
        if not ok and not Q[kind] then Q[kind]=true; say("ERROR",kind,err) end
    end
end
local function emitmonsters(instance,row,where)
    local total=0
    for c in instance.monsters do
        local id=clean(c.ID)
        local species=clean(c.SpeciesName):lower()
        local enabled=c.Enabled and not c.DisabledByEvent
        total=total+1
        if not row["i"..id] then
            row["i"..id]=true
            say("CREATED",row.serial,row.mode,row.ident,id,species,enabled and "1" or "0")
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
    if Q.armed and Q.armed:lower()==id:lower() then mode="forced"; Q.armed=nil end
    Q.serial=Q.serial+1
    -- Stringify the managed identity supplied by the event; .NET table keys use Lua userdata identity.
    local row={mode=mode,serial=Q.serial,ident=id,ref=x}
    Q.rows[#Q.rows+1]=row
    local owner=x.Prefab.ContentPackage and x.Prefab.ContentPackage.Name or "-"
    local parent=x.ParentSet and tostring(x.ParentSet.Identifier) or "-"
    say("EVENT",row.serial,mode,id,species,owner,location,parent,x.MinAmount,x.MaxAmount)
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
if not setup or not made then say("ERROR","observer",err) else say("READY","natural") end
function Q.arm(id)
    Q.phase="forced_window"
    Q.armed=id
    say("ARMED",id)
end
function Q.done() Q.armed=nil; Q.phase="background"; say("DONE","force") end
