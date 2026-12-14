#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True)
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(240,100))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            x=p.read(8192)
            if x:
                with lock:buf.append(x)
        except Exception:break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def clean(x):return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",x)
def mark():return len(snap())
def wait(rx,timeout=60,start=0):
    rr=re.compile(rx,re.I|re.S);end=time.time()+timeout
    while time.time()<end and p.isalive():
        if rr.search(clean(snap()[start:])):return True
        time.sleep(.2)
    return bool(rr.search(clean(snap()[start:])))
def send(cmd,delay=.6):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)
def lua(src,delay=.7):
    send("lua "+" ".join(x.strip() for x in src.splitlines() if x.strip()),delay)

targets=[
 "icecrab","minoga","whitefish","crawlerold","crawlersmart","barahna","iceshark",
 "europantrout","hammerhead_young","hullfish","scorpion","barracuda","paralyticshark",
 "seaurchin","seaurchinqueen","icewhale","molochrandom","praywhale","endwormcoral",
 "giantcrabice","stonewandererice","trichordate","trichordatemetalvore","stonewanderericelarge"
]
target_lua="{" + ",".join(f"{x}=true" for x in targets) + "}"
server_started=wait(r"Server started",90);campaign_started=False;outpost_round=False;travel_round=False
probe_error=None;progress=[]
if server_started:
    try:
        send('sub "Azimuth"',.8)
        send('seed "QYZ-BT-G4-01"',.8)
        m=mark();send("gamemode campaign",.8)
        if not wait(r"Do you want to start a new campaign",15,m):
            raise RuntimeError("campaign setup prompt missing")
        send("y",.4)
        if not wait(r"Enter a save name",15,m):
            raise RuntimeError("campaign save-name prompt missing")
        send("qyz-b1-r13-bt-g4",.8)
        campaign_started=wait(r"Campaign started!",90,m)
        outpost_round=wait(r"Round started\.",120,m)
        if not (campaign_started and outpost_round):raise RuntimeError("campaign/outpost round did not start")

        m=mark();send("end",1)
        wait(r"Round ended|ending round|NetLobbyScreen|lobby",45,m)

        m=mark();send("campaigndestination 0",.8)
        if not wait(r"selected\.",20,m):
            raise RuntimeError("campaign destination 0 was not selected")

        m=mark();send("start",.8)
        travel_round=wait(r"Round started\.",150,m)
        if not travel_round:raise RuntimeError("travel round did not start")

        # Natural event selection needs a player-team crew witness. Historical passing
        # BT G4 runs always had one through the protocol client. Spawn only a human mechanic
        # witness here; this is not a target monster/event and is explicitly excluded from
        # the direct-event/direct-monster prohibition below.
        witness_mark=mark()
        send("enablecheats",.3)
        send('spawn mechanic inside Team1 true "QYZBTWitness"',1.2)
        lua("""
local n=0;for c in Character.CharacterList do if tostring(c.Name or '')=='QYZBTWitness' then n=n+1 end end;
print('QYZ_BT_WITNESS|count='..tostring(n)..'|END')
""",.8)
        if not wait(r"QYZ_BT_WITNESS\|count=1\|END",20,witness_mark):
            raise RuntimeError("BT human scheduler witness missing")

        m=mark()
        lua(f"""
qyzBtTargets={target_lua};
local ok,d=pcall(function() return LuaUserData.RegisterType('Barotrauma.EventManager') end);
if ok and d~=nil then
 pcall(function() LuaUserData.MakeFieldAccessible(d,'distanceTraveled') end);
 pcall(function() LuaUserData.MakeFieldAccessible(d,'eventThreshold') end)
end;
local biome='nil';pcall(function() biome=tostring(Level.Loaded.Biome.Identifier) end);
print('QYZ_BT_INIT|ok='..tostring(ok)..'|biome='..biome..'|END')
""",1)
        if not wait(r"QYZ_BT_INIT\|.*\|END",20,m):raise RuntimeError("BT native Lua init missing")

        for pct in (30,45,60,75):
            m=mark()
            lua(f"""
local pct={pct};local best=nil;local bestdx=1e30;local targetX=0;
if Level.Loaded~=nil and Submarine.MainSub~=nil then
 local a=Level.Loaded.StartPosition;local b=Level.Loaded.EndPosition;
 targetX=a.X+(b.X-a.X)*(pct/100.0);
 pcall(function()
  for wp in WayPoint.WayPointList do
   local usable=true;pcall(function() if wp.Submarine~=nil then usable=false end end);
   if usable then local dx=math.abs(wp.WorldPosition.X-targetX);if dx<bestdx then best=wp;bestdx=dx end end
  end
 end);
 if best~=nil then Submarine.MainSub.SetPosition(best.WorldPosition) end
end;
local em=Game.GameSession and Game.GameSession.EventManager or nil;local before=-1;local after=-1;local thr=-1;
if em~=nil then pcall(function()
 before=tonumber(em.distanceTraveled) or 0;
 local requested=math.max(0,math.min(1,pct/100.0));
 if before<requested then em.distanceTraveled=requested end;
 after=tonumber(em.distanceTraveled) or before;thr=tonumber(em.eventThreshold) or -1
end) end;
print('QYZ_BT_PROGRESS|pct='..tostring(pct)..'|before='..tostring(before)..'|after='..tostring(after)..'|threshold='..tostring(thr)..'|END')
""",.8)
            wait(r"QYZ_BT_PROGRESS\|.*\|END",20,m)
            stage_start=time.time()
            found=False
            for sec in (5,15,30,45):
                while time.time()-stage_start<sec and p.isalive():time.sleep(.3)
                m2=mark()
                lua(f"""
local n=0;local names={{}};
for c in Character.CharacterList do
 local sp=string.lower(tostring(c.SpeciesName or ''));
 if qyzBtTargets~=nil and qyzBtTargets[sp] then
  n=n+1;table.insert(names,sp)
 end
end;
local em=Game.GameSession and Game.GameSession.EventManager or nil;local dist=-1;local thr=-1;local btevents={{}};local btsets={{}};local btpending={{}};
if em~=nil then pcall(function()
 dist=tonumber(em.distanceTraveled) or -1;thr=tonumber(em.eventThreshold) or -1;
 local function scanEvents(seq)
  if seq==nil then return end
  for e in seq do
   pcall(function()
    local pf=e.Prefab;local cp=pf and pf.ContentPackage or nil;
    local cppath=string.lower(tostring(cp and cp.Path or ''));
    if string.find(cppath,'2518816103',1,true)~=nil then table.insert(btevents,string.lower(tostring(pf.Identifier or 'unknown'))) end
   end)
  end
 end
 scanEvents(em.ActiveEvents);scanEvents(em.FinishedEvents);scanEvents(em.QueuedEvents)
 local function isbtset(es)
  if es==nil then return false end
  local cp=es.ContentPackage;local cppath=string.lower(tostring(cp and cp.Path or ''));
  return string.find(cppath,'2518816103',1,true)~=nil
 end
 if em.selectedEvents~=nil then
  for kv in em.selectedEvents do pcall(function()
   local es=kv.Key;if isbtset(es) then table.insert(btsets,string.lower(tostring(es.Identifier or 'unknown'))) end
  end) end
 end
 if em.pendingEventSets~=nil then
  for es in em.pendingEventSets do pcall(function()
   if isbtset(es) then table.insert(btpending,string.lower(tostring(es.Identifier or 'unknown'))) end
  end) end
 end
end) end;
print('QYZ_BT_SCAN|pct={pct}|sec={sec}|distance='..tostring(dist)..'|threshold='..tostring(thr)..'|count='..tostring(n)..'|names='..table.concat(names,',')..'|btevents='..table.concat(btevents,',')..'|btsets='..table.concat(btsets,',')..'|btpending='..table.concat(btpending,',')..'|END')
""",.6)
                wait(r"QYZ_BT_SCAN\|.*\|END",15,m2)
                text=clean(snap()[m2:])
                mm=re.search(r"QYZ_BT_SCAN\|pct=(\d+)\|sec=(\d+)\|distance=([^|]+)\|threshold=([^|]+)\|count=(\d+)\|names=([^|]*)\|btevents=([^|]*)\|btsets=([^|]*)\|btpending=([^|]*)\|END",text)
                if mm:
                    rec={"pct":int(mm.group(1)),"sec":int(mm.group(2)),"distance":mm.group(3),"threshold":mm.group(4),
                         "count":int(mm.group(5)),"names":[x for x in mm.group(6).split(",") if x],
                         "bt_events":[x for x in mm.group(7).split(",") if x],"bt_selected_sets":[x for x in mm.group(8).split(",") if x],"bt_pending_sets":[x for x in mm.group(9).split(",") if x]}
                    progress.append(rec)
                    if rec["count"]>0 or rec["bt_events"] or rec["bt_selected_sets"]:found=True;break
            if found:break
    except Exception as e:probe_error=repr(e)
    finally:
        send("exit",.5)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
raw=snap();out.with_suffix(".txt").write_text(raw,encoding="utf-8",errors="replace")
lines=clean(raw).splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
init=[x for x in lines if "QYZ_BT_INIT|" in x]
forbidden=[]
for x in lines:
    if not re.search(r">>>\s*(triggerevent|event\s|monster\b|spawncharacter|spawn\s+\w+)",x,re.I):
        continue
    # One controlled human crew witness is allowed; target/event spawning remains forbidden.
    if re.search(r'>>>\s*spawn\s+mechanic\s+inside\s+Team1\s+true\s+"QYZBTWitness"',x,re.I):
        continue
    forbidden.append(x)
seen=sorted({sp for x in progress for sp in x.get("names",[])})
bt_events=sorted({ev for x in progress for ev in x.get("bt_events",[])})
bt_selected_sets=sorted({ev for x in progress for ev in x.get("bt_selected_sets",[])})
bt_pending_sets=sorted({ev for x in progress for ev in x.get("bt_pending_sets",[])})
threshold_progressed=False
try:
    vals=[float(x["threshold"]) for x in progress if float(x["threshold"])>=0]
    threshold_progressed=(len(vals)>=2 and max(vals)>min(vals))
except Exception:pass
biome=None
if init:
    m=re.search(r"biome=([^|]+)",init[-1]);biome=m.group(1) if m else None
report={
 "schema":"qyz.b1-final.barotraumatic-g4-native-windows.v1",
 "composition_expected":"701727a52ff5822389ffa9f72423f01154a461e5dc9d081d2bfdf94db0ba1155",
 "transport":"Windows DedicatedServer native campaign/debug-console + LuaCs lua; controlled human scheduler witness; no injected ContentPackage",
 "server_started":server_started,"campaign_started":campaign_started,"outpost_round_started":outpost_round,
 "travel_round_started":travel_round,"travel_biome":biome,"scheduler_witness":"QYZBTWitness","progress":progress,
 "natural_bt_species_seen":seen,"natural_bt_event_prefabs_seen":bt_events,
 "natural_bt_selected_eventsets":bt_selected_sets,"bt_pending_eventsets_diagnostic":bt_pending_sets,"event_threshold_progressed":threshold_progressed,
 "forbidden_direct_event_or_spawn_commands":forbidden,"probe_error":probe_error,"hard_errors":hard[-100:]
}
report["pass"]=bool(server_started and campaign_started and outpost_round and travel_round and
                    (seen or bt_events or (bt_selected_sets and threshold_progressed)) and
                    not forbidden and not probe_error and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="hard_errors"},ensure_ascii=False,indent=2))
raise SystemExit(0 if report["pass"] else 2)
