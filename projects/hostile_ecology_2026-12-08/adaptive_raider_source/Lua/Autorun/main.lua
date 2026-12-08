-- LuaCs passes OwnerPackage.Dir through ...; clients run no game logic.
local path=...
if not AdaptiveEuropaSP then pcall(function() loadfile(path.."/Lua/ae_sp.lua")(path) end) end
if not SERVER and not (AdaptiveEuropaSP and AdaptiveEuropaSP.active) then return end
if AdaptiveEuropaRuntime then return end
local R={version="0.45.0",modules={},errors={}}
AdaptiveEuropaRuntime=R
function R.Error(system,err)
 local stamp=""
 pcall(function() local t=math.floor(Timer.GetTime()); stamp=string.format("[%02d:%02d] ",math.floor(t/60)%60,t%60) end)
 local message=stamp..system..": "..tostring(err)
 R.errors[#R.errors+1]=message
 if #R.errors>12 then table.remove(R.errors,1) end
 print("[Adaptive Europa] "..message)
 pcall(function() AdaptiveEuropaSP.ReportError("runtime",system,err) end)
 -- tell the players once a minute at most, and where to repair it
 local now=0; pcall(function() now=Timer.GetTime() end)
 if now-(R.lastNotice or -1000)>60 then
  R.lastNotice=now
  pcall(function()
   local ru=R.language=="ru"
   local text=ru and "[Adaptive Europa] Часть мода дала сбой. Хост или админ: Esc → Adaptive Europa → «Состояние мода» → «Починить сломанное»."
    or "[Adaptive Europa] Part of the mod hit an error. Host or admin: Esc → Adaptive Europa → \"Mod status\" → \"Repair broken\"."
   if AdaptiveEuropaMemory and AdaptiveEuropaMemory.SendChat then AdaptiveEuropaMemory.SendChat(text) end
  end)
 end
end
local function snapshot(api)
 if not api or not api.Snapshot then return {} end
 local ok,s=pcall(api.Snapshot)
 if ok then return s end
 R.Error("diagnostic snapshot",s); return {failed=true}
end
function R.Status()
 local a,t,c,m,w=snapshot(AdaptiveEuropa),snapshot(AdaptiveEuropaTactics),snapshot(AdaptiveEuropaCrew),snapshot(AdaptiveEuropaMemory),snapshot(AdaptiveEuropaThreat)
 print("[Adaptive Europa] v"..R.version.." ae_selftest (runtime health, not gameplay certification)")
 local faults={}
 for _,name in ipairs({"ae_server","ae_tactics","ae_crew"}) do
  local loaded=name=="ae_crew" and AdaptiveEuropaCrew~=nil or R.modules[name]==true
  print("  "..name.." loaded="..tostring(loaded))
  if not loaded then faults[#faults+1]=name.." not loaded" end
 end
 for _,v in ipairs({{"Resistance",a},{"Tactical AI",t},{"Evolution Memory",m},{"Weapon Awareness",w},{"Crew Awareness",c}}) do
  print("  "..v[1].." active="..tostring(v[2].enabled==true).." failed="..tostring(v[2].failed==true))
  if v[2].failed then faults[#faults+1]=v[1].." failed" end
 end
 for _,v in ipairs({{"Crew Bots",snapshot(AdaptiveEuropaBots)},{"Enemy Submarine",snapshot(AdaptiveEuropaPirates)},{"Director",snapshot(AdaptiveEuropaDirector)},{"Cunning",snapshot(AdaptiveEuropaCunning)},{"Instinct",snapshot(AdaptiveEuropaInstinct)},{"Legend",snapshot(AdaptiveEuropaLegend)},{"Mind",snapshot(AdaptiveEuropaMind)},{"Rescue",snapshot(AdaptiveEuropaRescue)},{"Noise buoy",snapshot(AdaptiveEuropaLure)},{"Bestiary",snapshot(AdaptiveEuropaBestiary)},{"World",snapshot(AdaptiveEuropaWorld)},{"Settings",snapshot(AdaptiveEuropaSettings)},{"API",snapshot(AdaptiveEuropaAPI)}}) do
  print("  "..v[1].." active="..tostring(v[2].enabled==true).." failed="..tostring(v[2].failed==true))
  if v[2].failed then faults[#faults+1]=v[1].." failed" end
 end
 for _,name in ipairs({"onAttackedPatch","canPerceivePatch","updatePatch"}) do
  local value=t.patches and t.patches[name]==true
  print("  "..name.."="..tostring(value))
  if t.enabled and not value then faults[#faults+1]=name.." unavailable" end
 end
 print("  round="..tostring(t.inRound==true).." tacticalStates="..tostring(t.active or 0).." crewRecords="..tostring(c.records or 0).." Hunters="..tostring(c.active or 0))
 print("  native calls: attacked="..tostring(t.attackedCalls or 0).." acceptedHits="..tostring(t.acceptedHits or 0).." perception="..tostring(t.perceptionCalls or 0).." update="..tostring(t.updateCalls or 0))
 print("  language="..tostring(R.language))
 print("  memory key="..tostring(m.scope or "round-only").." path="..tostring(m.base or "none").." generation="..tostring(m.generation or 0))
 print("  tactical species="..table.concat(t.species or {},",").." resistance species="..table.concat(a.species or {},","))
 for _,err in ipairs(R.errors) do print("  recent error: "..err) end
 if #faults==0 then print("OVERALL STATUS: OK") else print("OVERALL STATUS: FAILED — "..table.concat(faults,"; ")) end
end
local ok,err=pcall(function()
 Game.RemoveCommand("ae_selftest")
 Game.AddCommand("ae_selftest","Adaptive Europa: local server runtime diagnostics",R.Status,nil,false)
 AdaptiveEuropaSP.AssignExec("ae_selftest",function() R.Status() end)
end)
if not ok then R.Error("ae_selftest registration",err) end
if type(path)~="string" or path=="" then R.Error("loader","missing LuaCs mod path"); return end
-- Language of player-facing messages: config.language = "auto" (game language) or a code:
-- en ru de fr pl es pt zh zht ja ko tr. Admin diagnostics stay in English.
-- Switch at runtime with: ae_language <code> | auto
local codes={en=true,ru=true,de=true,fr=true,pl=true,es=true,pt=true,zh=true,zht=true,ja=true,ko=true,tr=true}
local gameNames={{"russian","ru"},{"рус","ru"},{"german","de"},{"french","fr"},{"polish","pl"},{"spanish","es"},
 {"portuguese","pt"},{"simplified chinese","zh"},{"traditional chinese","zht"},{"japanese","ja"},{"korean","ko"},{"turkish","tr"}}
local function detectLanguage()
 local found="en"
 pcall(function()
  local l=tostring(GameSettings.CurrentConfig.Language):lower()
  for _,v in ipairs(gameNames) do if l:find(v[1],1,true) then found=v[2]; break end end
 end)
 return found
end
local function chooseLanguage(want)
 want=type(want)=="string" and want:lower() or "auto"
 if codes[want] then return want end
 return detectLanguage()
end
do
 local cfgOk,cfgRaw=pcall(dofile,path.."/Lua/config.lua")
 R.language=chooseLanguage(cfgOk and type(cfgRaw)=="table" and cfgRaw.language or "auto")
 R.errorReports=not (cfgOk and type(cfgRaw)=="table" and cfgRaw.errorReports==false)
end
-- Translations for languages other than Russian and English, keyed by the English text.
local dictionary={}
do
 local ok,result=pcall(dofile,path.."/Lua/ae_lang.lua")
 if ok and type(result)=="table" then dictionary=result else R.Error("translations",result) end
end
function AdaptiveEuropaLanguage() return R.language end
-- Live settings: "auto" or a language code.
R.languageSetting="auto"
do local ok,raw=pcall(dofile,path.."/Lua/config.lua"); if ok and type(raw)=="table" and type(raw.language)=="string" then R.languageSetting=raw.language:lower() end end
function R.SetLanguage(code)
 code=tostring(code or "auto"):lower()
 if code~="auto" and not codes[code] then return false end
 R.languageSetting=code; R.language=chooseLanguage(code); return true
end
function AdaptiveEuropaT(ru,en)
 local l=R.language
 if l=="ru" then return ru end
 if l=="en" then return en end
 local d=dictionary[l]
 return d and d[en] or en
end
pcall(function()
 local function set(args)
  local first=nil
  pcall(function() first=args[1] end)
  if first==nil then pcall(function() first=args[0] end) end
  if first~=nil then R.language=chooseLanguage(tostring(first)); R.languageSetting=codes[tostring(first):lower()] and tostring(first):lower() or "auto" end
  print("[Adaptive Europa] language="..R.language.." (ae_language en | ru | de | fr | pl | es | pt | zh | zht | ja | ko | tr | auto)")
 end
 Game.RemoveCommand("ae_language")
 Game.AddCommand("ae_language","Adaptive Europa: message language (en ru de fr pl es pt zh zht ja ko tr | auto)",set,nil,false)
 AdaptiveEuropaSP.AssignExec("ae_language",function(client,cursor,args) set(args) end)
end)
-- While the modules load, Hook is a timing stand-in for the ae_perf report (restored right after),
-- wrapped once more to remember each module's roundStart handlers (so a module restarted mid-round
-- can be put back into the round it missed).
local realHook=Hook
R.roundStart={}
R.inRound=false
pcall(function() realHook.Add("roundStart","AdaptiveEuropa.Runtime.Round",function() R.inRound=true end) end)
pcall(function() realHook.Add("roundEnd","AdaptiveEuropa.Runtime.RoundEnd",function() R.inRound=false end) end)
local function recorder(base,name)
 local rec={}
 R.roundStart[name]=rec
 return setmetatable({Add=function(ev,id,fn,...)
  if ev=="roundStart" and type(fn)=="function" then rec[#rec+1]=fn end
  return base.Add(ev,id,fn,...)
 end},{__index=base})
end
local CORE={"ae_server","ae_tactics"}
local OPTIONAL={"ae_tuning","ae_world","ae_bots","ae_pirates","ae_director","ae_cunning","ae_instinct","ae_legend","ae_mind","ae_wits","ae_influence","ae_echo","ae_jammer","ae_raiders","ae_repulse","ae_rescue","ae_lure","ae_bestiary","ae_thalamus","ae_settings","ae_api","ae_journal"}
R.order={}
for _,n in ipairs(CORE) do R.order[#R.order+1]=n end
for _,n in ipairs(OPTIONAL) do R.order[#R.order+1]=n end
local function loadModule(name,optional)
 local base=realHook
 pcall(function() local p=AdaptiveEuropaSP.HookProxy(); if p then base=p end end)
 Hook=recorder(base,name)
 local loaded,error=pcall(function() loadfile(path.."/Lua/"..name..".lua")(path) end)
 Hook=realHook
 R.modules[name]=loaded
 if not loaded then R.Error(name..(optional and " (optional)" or ""),error) end
 return loaded,error
end
for _,name in ipairs(CORE) do loadModule(name,false) end
-- Optional modules: a failure here never stops the core mod.
for _,name in ipairs(OPTIONAL) do loadModule(name,true) end
Hook=realHook
if R.modules.ae_server and R.modules.ae_tactics then
 print("[Adaptive Europa] v0.45.0 server modules loaded")
end
-- ---------- health and self-repair (used by the menu's "Mod status" tab) ----------
-- Every module, whether it loaded, and whether it switched itself off after an error.
local API={ae_server="AdaptiveEuropa",ae_tactics="AdaptiveEuropaTactics",ae_bots="AdaptiveEuropaBots",ae_pirates="AdaptiveEuropaPirates",
 ae_director="AdaptiveEuropaDirector",ae_cunning="AdaptiveEuropaCunning",ae_instinct="AdaptiveEuropaInstinct",ae_legend="AdaptiveEuropaLegend",
 ae_mind="AdaptiveEuropaMind",ae_influence="AdaptiveEuropaInfluence",ae_echo="AdaptiveEuropaEcho",ae_jammer="AdaptiveEuropaJammer",ae_raiders="AdaptiveEuropaRaiders",ae_repulse="AdaptiveEuropaRepulse",
 ae_rescue="AdaptiveEuropaRescue",ae_lure="AdaptiveEuropaLure",ae_bestiary="AdaptiveEuropaBestiary",ae_thalamus="AdaptiveEuropaThalamus",ae_settings="AdaptiveEuropaSettings",ae_tuning="AdaptiveEuropaTuning",ae_wits="AdaptiveEuropaWits",ae_world="AdaptiveEuropaWorld",ae_api="AdaptiveEuropaAPI",ae_journal="AdaptiveEuropaJournal"}
function R.Health()
 local out={}
 for _,name in ipairs(R.order) do
  local loaded=R.modules[name]==true
  local api=_G[API[name] or ""]
  local snap=loaded and snapshot(api) or {}
  local state=not loaded and "down" or (snap.failed and "failed" or "ok")
  out[#out+1]={name=name,state=state}
 end
 -- the crew module lives inside the tactics module
 local c=snapshot(AdaptiveEuropaCrew); out[#out+1]={name="ae_crew",state=AdaptiveEuropaCrew and (c.failed and "failed" or "ok") or "down"}
 return out
end
function R.Broken() local n={} for _,h in ipairs(R.Health()) do if h.state~="ok" and h.name~="ae_crew" then n[#n+1]=h.name end end; return n end
-- Reload modules from their files; a module restarted mid-round is put back into the round.
function R.Restart(list)
 local done,bad={},{}
 for _,name in ipairs(list) do
  local optional=true; for _,c in ipairs(CORE) do if c==name then optional=false end end
  local ok,err=loadModule(name,optional)
  if ok and R.inRound then
   for _,fn in ipairs(R.roundStart[name] or {}) do
    local okR,errR=pcall(fn)
    if not okR then ok=false; R.Error(name.." round restart",errR) end
   end
  end
  if ok then done[#done+1]=name else bad[#bad+1]=name end
 end
 print("[Adaptive Europa] restart: ok="..table.concat(done,",").." failed="..table.concat(bad,","))
 return done,bad
end
function R.RestartBroken() local b=R.Broken(); if #b==0 then return {},{} end; return R.Restart(b) end
function R.RestartAll() R.errors={}; return R.Restart(R.order) end
pcall(function()
 local function run(args)
  local a=nil; pcall(function() a=args[1] end); if a==nil then pcall(function() a=args[0] end) end
  local done,bad
  if tostring(a or ""):lower()=="all" then done,bad=R.RestartAll() else done,bad=R.RestartBroken() end
  print(string.format("[Adaptive Europa] restarted %d module(s), %d still broken",#done,#bad))
 end
 Game.RemoveCommand("ae_restart")
 Game.AddCommand("ae_restart","Adaptive Europa: restart broken modules (ae_restart) or everything (ae_restart all)",run,nil,false)
 AdaptiveEuropaSP.AssignExec("ae_restart",function(client,cursor,args) run(args) end)
end)
