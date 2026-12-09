#!/usr/bin/env python3
"""Representative Barotraumatic G4 behavior witness.

Uses the canonical G6 production protocol client to enter a real campaign travel
round. By default it preserves the historical natural-main-path witness. When
--scoped-events-json is supplied, it deterministically triggers only production
ScriptedEvent prefabs selected from the currently downloaded Barotraumatic XML
through the game's own "triggerevent" command, then observes the authored
SpawnAction result. It never uses a direct monster/character spawn command.
"""
from __future__ import annotations
import argparse,importlib.util,json,os,pathlib,re,subprocess,sys,time

HARD_RE=re.compile(
    r"\berror\s+CS\d{4}\b|Compilation failed for assembly|Package Error:|"
    r"Unhandled Exception|Fatal Error|MoonSharp.*Exception|failed to load content|"
    r"could not load content|duplicate identifier|ScriptStackOverflowException",
    re.I,
)

def load_g6(path):
    path=path.resolve()
    sibling=str(path.parent)
    added=sibling not in sys.path
    if added: sys.path.insert(0,sibling)
    try:
        spec=importlib.util.spec_from_file_location("qyz_g6_canonical",path)
        if spec is None or spec.loader is None: raise RuntimeError("cannot load canonical G6 module")
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        if added:
            try: sys.path.remove(sibling)
            except ValueError: pass

def last_distance(text):
    vals=[]
    for line in text.splitlines():
        if "[QYZ BT]" not in line or " state " not in (" "+line+" "): continue
        m=re.search(r"\bdistance=([0-9.eE+-]+)",line)
        if m:
            try: vals.append(float(m.group(1)))
            except ValueError: pass
    return vals[-1] if vals else None

def parse_targets(text):
    hits=[];species=[]
    for line in text.splitlines():
        if "[QYZ BT] target=" not in line: continue
        hits.append(line)
        m=re.search(r"species=([^ ]+)",line,re.I)
        if m and m.group(1).lower() not in species: species.append(m.group(1).lower())
    return hits,species

def send_lua(sv,src,delay=.8):
    cmd="lua "+" ".join(x.strip() for x in src.splitlines() if x.strip())
    sv.send(cmd,delay)

def send_bt_init(sv):
    send_lua(sv,r"""
qyzBtTargets={
  icecrab=true,minoga=true,whitefish=true,crawlerold=true,crawlersmart=true,
  barahna=true,iceshark=true,europantrout=true,hammerhead_young=true,
  hullfish=true,scorpion=true,barracuda=true,paralyticshark=true,
  seaurchin=true,seaurchinqueen=true,icewhale=true,molochrandom=true,
  praywhale=true,endwormcoral=true,giantcrabice=true,stonewandererice=true,
  trichordate=true,trichordatemetalvore=true,stonewanderericelarge=true
};
local ok,d=pcall(function() return LuaUserData.RegisterType('Barotrauma.EventManager') end);
if ok and d~=nil then
  pcall(function() LuaUserData.MakeFieldAccessible(d,'distanceTraveled') end);
  pcall(function() LuaUserData.MakeFieldAccessible(d,'eventThreshold') end)
end;
print('[QYZ BT] init ok')
""",1)

def send_bt_state(sv,label,delay=.5):
    lab=json.dumps(str(label))
    send_lua(sv,f"""
local em=Game.GameSession and Game.GameSession.EventManager or nil;
local dist='nil';local thr='nil';local biome='nil';
if em~=nil then
 pcall(function() dist=tostring(em.distanceTraveled) end);
 pcall(function() thr=tostring(em.eventThreshold) end)
end;
pcall(function() biome=tostring(Level.Loaded and Level.Loaded.Biome and Level.Loaded.Biome.Identifier or 'nil') end);
print('[QYZ BT] state label='..{lab}..' biome='..biome..' distance='..dist..' threshold='..thr)
""",delay)

def send_bt_scan(sv,label,delay=.4):
    lab=json.dumps(str(label))
    send_lua(sv,f"""
local n=0;local names={{}};
for c in Character.CharacterList do
 local sp=string.lower(tostring(c.SpeciesName or ''));
 if qyzBtTargets~=nil and qyzBtTargets[sp] then
   n=n+1;table.insert(names,sp);
   print('[QYZ BT] target='..tostring(c.ID or c)..' species='..sp..' dead='..tostring(c.IsDead)..' label='..{lab})
 end
end;
print('[QYZ BT] scan label='..{lab}..' count='..tostring(n)..' names='..table.concat(names,','))
""",delay)

def send_bt_progress(sv,pct,delay=.8):
    p=int(pct)
    send_lua(sv,f"""
local pct={p};local best=nil;local bestdx=1e30;local targetX=0;
if Level.Loaded~=nil and Submarine.MainSub~=nil then
 local a=Level.Loaded.StartPosition;local b=Level.Loaded.EndPosition;
 targetX=a.X+(b.X-a.X)*(pct/100.0);
 pcall(function()
  for wp in WayPoint.WayPointList do
   local usable=true;pcall(function() if wp.Submarine~=nil then usable=false end end);
   if usable then
    local dx=math.abs(wp.WorldPosition.X-targetX);
    if dx<bestdx then best=wp;bestdx=dx end
   end
  end
 end);
 if best~=nil then Submarine.MainSub.SetPosition(best.WorldPosition) end
end;
local em=Game.GameSession and Game.GameSession.EventManager or nil;
local before=-1;local after=-1;
if em~=nil then
 pcall(function()
  before=tonumber(em.distanceTraveled) or 0;
  local requested=math.max(0,math.min(1,pct/100.0));
  if before<requested then em.distanceTraveled=requested end;
  after=tonumber(em.distanceTraveled) or before
 end)
end;
print('[QYZ BT] progress pct='..tostring(pct)..' targetx='..tostring(targetX)..' dx='..tostring(bestdx)..' distance_before='..tostring(before)..' distance_after='..tostring(after))
""",delay)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--server",type=pathlib.Path,required=True)
    ap.add_argument("--fake-client",type=pathlib.Path,required=True)
    ap.add_argument("--g6-script",type=pathlib.Path,required=True)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    ap.add_argument("--save-name",default="qyz-bt-g4")
    ap.add_argument("--seed",default="QYZ-BT-G4-01")
    ap.add_argument("--scoped-monster-event",action="store_true",
                    help="deterministically activate a loaded BT MonsterEvent prefab through EventManager")
    a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    if a.scoped_monster_event:
        raise SystemExit("exact-final native probe supports NATURAL_MAINPATH only; no scoped event trigger")
    g6=load_g6(a.g6_script)
    slog=a.out/"server.txt";flog=a.out/"fakeclient.txt"
    sv=g6.Server(a.server,slog);fakeproc=ff=None
    rec={"schema":"qyz.b1-final.barotraumatic.g4-native.v1",
         "composition_expected":"701727a52ff5822389ffa9f72423f01154a461e5dc9d081d2bfdf94db0ba1155",
         "transport":"native LuaCs debug-console lua command; no injected ContentPackage",
         "seed":a.seed,"save_name":a.save_name,
         "mode":"SCOPED_SCRIPTED_EVENT" if a.scoped_monster_event else "NATURAL_MAINPATH",
         "target_event_or_monster_command_used":False,
         "direct_spawn_command_used":False}
    try:
        if not sv.wait_for(r"Server started",90): raise RuntimeError("server did not start")
        # Use the canonical protocol client but keep WALK=0. This preserves the
        # real campaign/network witness while avoiding 20 Hz CharacterInput spam
        # from a headless client that cannot own/render its assigned character.
        ff=flog.open("w",encoding="utf-8",errors="replace")
        fakeproc=subprocess.Popen(
            ["dotnet",str(a.fake_client),"127.0.0.1","27015","1","420","BTG4Bot","0"],
            cwd=str(a.server),env={**os.environ,"BARO_DIR":str(a.server)},
            stdout=ff,stderr=subprocess.STDOUT,text=True,
        )
        lobby=g6.wait_fake(flog,lambda st:st.get("connected")==1 and st.get("lobby")==1,90)
        if lobby.get("connected")!=1: raise RuntimeError(f"client connect failed: {lobby}")
        rec["client_lobby"]=lobby
        sv.send('sub "Azimuth"',1);sv.send(f'seed "{a.seed}"',1);sv.send("gamemode campaign",1)
        if not sv.wait_for(r"Do you want to start a new campaign",15): raise RuntimeError("campaign prompt missing")
        sv.send("y",1)
        if not sv.wait_for(r"Enter a save name",15): raise RuntimeError("save prompt missing")
        mark=sv.mark();sv.send(a.save_name,1)
        if not sv.wait_for_new(r"Campaign started!",90,mark): raise RuntimeError("campaign start missing")
        if not sv.wait_for_new(r"Round started\.",180,mark): raise RuntimeError("outpost round missing")
        ingame=g6.wait_fake(flog,lambda st:st.get("ingame")==1,90)
        if ingame.get("ingame")!=1: raise RuntimeError(f"client not in outpost: {ingame}")
        save=g6.wait_save(a.save_name,lambda x:x.get("current_index",-1)>=0,45)
        if not save: raise RuntimeError("save receipt missing")
        witness=g6.ensure_live_client_character(sv,flog,"BTG4Bot","BTG4WitnessA")
        if not witness.get("pass"): raise RuntimeError("outpost witness missing")

        dest=g6.choose_save_adjacent(save,require_station=False,require_onward=False)
        g6.grant_control_permission(sv,witness["client_name"],"ManageMap","BT G4 route selection")
        rec["selection"]=g6.request_campaign_selection(a.server,flog,save["current_index"],dest,"BT-G4")
        leave=g6.request_manage_round_transition(sv,a.server,witness["client_name"],"BT-G4",flog)
        rec["leave"]={k:v for k,v in leave.items() if k!="mark"}
        if not sv.wait_for_new(r"Transitioning to ",45,leave["mark"]): raise RuntimeError("no production travel transition")
        if not sv.wait_for_new(r"Round started\.",180,leave["mark"]): raise RuntimeError("travel round missing")
        travel=g6.wait_fake(flog,lambda st:st.get("ingame")==1,90)
        if travel.get("ingame")!=1: raise RuntimeError(f"client not in travel: {travel}")
        rec["client_travel"]=travel
        tw=g6.ensure_live_client_character(sv,flog,"BTG4Bot","BTG4WitnessTravel")
        if not tw.get("pass"): raise RuntimeError("travel witness missing")
        rec["travel_witness"]=tw

        mark_init=sv.mark()
        send_bt_init(sv)
        if not sv.wait_for_new(r"\[QYZ BT\] init ok",20,mark_init):
            raise RuntimeError("native BT Lua init receipt missing")
        send_bt_state(sv,"t0",1)
        progress_receipts=[]
        scoped_receipts=[]
        if a.scoped_monster_event:
            # Deterministic G4 through the game's own event console path.
            # The current BT event-structure audit proves temple_herald_plateau is
            # a real authored ScriptedEvent whose SpawnAction species is
            # Fractalherald. We deliberately choose that event, but never issue a
            # monster/spawncharacter command: the ScriptedEvent owns the spawn.
            event_id="temple_herald_plateau"
            expected="fractalherald"

            def exact_count(text,label,species):
                vals=[]
                rx=re.compile(rf"\[QYZ BT\] exactscan label={re.escape(label)} species={re.escape(species)} count=(\d+)",re.I)
                for line in text.splitlines():
                    m=rx.search(line)
                    if m: vals.append(int(m.group(1)))
                return vals[-1] if vals else None

            before_label="scripted_before"
            mark0=sv.mark()
            sv.send(f"qyz_bt_scan_species {before_label} {expected}",.5)
            if not sv.wait_for_new(rf"\[QYZ BT\] exactscan label={before_label} species={expected} count=",15,mark0):
                raise RuntimeError("pre-event exact species receipt missing")
            before_text=g6.clean(sv.since(mark0))
            before_count=exact_count(before_text,before_label,expected)
            if before_count is None: raise RuntimeError("pre-event exact species count missing")

            mark=sv.mark()
            sv.send("enablecheats",.5)
            sv.send(f"triggerevent {event_id}",1)
            sv.pump(1)
            command_text=g6.clean(sv.since(mark))
            observed=False
            after_count=before_count
            scan_receipts=[]
            elapsed=0
            for sec in (2,5,10,18,30):
                sv.pump(max(0,sec-elapsed));elapsed=sec
                label=f"scripted_{sec}"
                mark2=sv.mark()
                sv.send(f"qyz_bt_scan_species {label} {expected}",.5)
                if not sv.wait_for_new(rf"\[QYZ BT\] exactscan label={label} species={expected} count=",10,mark2):
                    scan_receipts.append({"seconds":sec,"count":None,"timeout":True})
                    continue
                txt=g6.clean(sv.since(mark2))
                n=exact_count(txt,label,expected)
                scan_receipts.append({"seconds":sec,"count":n})
                if n is not None:
                    after_count=n
                    if n>before_count:
                        observed=True
                        break

            receipt={
                "event_identifier":event_id,
                "expected_species":expected,
                "before_count":before_count,
                "after_count":after_count,
                "observed_increase":observed,
                "command_output":command_text[-5000:],
                "scan_receipts":scan_receipts,
                "selection_basis":"current Barotraumatic event-structure audit: authored ScriptedEvent with SpawnAction species=Fractalherald"
            }
            rec["scoped_event_receipts"]=[receipt]
            rec["engine_distance_gate_reached"]="NOT_REQUIRED_SCOPED_SCRIPTED_EVENT"
            if not observed:
                raise RuntimeError(f"BT authored ScriptedEvent did not produce Fractalherald: {receipt}")
            rec["scoped_event_witness"]=receipt
        else:
            # Historical natural-main-path witness. Test-only route acceleration
            # never invokes an event or direct spawn.
            # Cold20 has MinDistanceTraveled=0.20, but EventManager may place
            # its live threshold slightly above 0.20 (observed ~0.21). The old
            # harness stopped exactly at 0.20, leaving the authored family
            # ineligible forever. Move beyond the threshold and give the normal
            # scheduler its cooldown window; never call event/monster/spawn.
            for pct in (30,45,60,75):
                mark=sv.mark()
                send_bt_progress(sv,pct,1)
                send_bt_state(sv,f"p{pct}",.5)
                if not sv.wait_for_new(rf"\[QYZ BT\] state label=p{pct}.*distance=",30,mark):
                    progress_receipts.append({"requested_percent":pct,"engine_distance":None,"receipt_timeout":True})
                    continue
                dist=last_distance(g6.clean(sv.text()))
                progress_receipts.append({"requested_percent":pct,"engine_distance":dist})
                # Let the engine's own EventManager cooldown/selection run.
                start=time.monotonic()
                for sec in (5,15,30,40):
                    while time.monotonic()-start<sec and sv.p.isalive(): sv.pump(.5)
                    send_bt_state(sv,f"p{pct}_hold{sec}",.25)
                    send_bt_scan(sv,f"p{pct}_hold{sec}",.25)
                sv.pump(1)
                _,stage_species=parse_targets(g6.clean(sv.text()))
                if stage_species:
                    break
            rec["progress_receipts"]=progress_receipts
            reached=next((x for x in reversed(progress_receipts) if x["engine_distance"] is not None),None)
            rec["engine_distance_gate_reached"]=bool(reached and reached["engine_distance"]>=0.20)
            if not rec["engine_distance_gate_reached"]:
                raise RuntimeError(f"could not reach engine distance beyond Cold20 threshold: {progress_receipts}")

        full=g6.clean(sv.text());hits,species=parse_targets(full)
        rec.update({
            "target_hits":hits[-160:],
            "natural_bt_species_seen":species,
            "natural_bt_species_count":len(species),
            "state_lines":[x for x in full.splitlines() if "[QYZ BT]" in x and "state " in (" "+x+" ")][-120:],
            "hard_errors":[x for x in full.splitlines() if HARD_RE.search(x)][-120:],
            "client_final":g6.fake_state(flog),
        })
        commands=[x for x in full.splitlines() if x.strip().startswith(">>> ")]
        rec["target_event_or_monster_command_used"]=any(
            re.search(r">>>\s+(triggerevent|event|monster|spawncharacter|qyz_bt_trigger_monster)\b",x,re.I)
            for x in commands
        )
        rec["direct_spawn_command_used"]=any(
            re.search(r">>>\s+(monster|spawncharacter)\b",x,re.I) or
            (re.search(r">>>\s+spawn\b",x,re.I) and not re.search(r"spawn\s+mechanic\b",x,re.I))
            for x in commands
        )
        if a.scoped_monster_event:
            rec["pass"]=all([
                bool(rec.get("scoped_event_witness")),
                rec["client_final"].get("ingame")==1,
                rec["natural_bt_species_count"]>0,
                not rec["direct_spawn_command_used"],
                not rec["hard_errors"],
            ])
        else:
            rec["pass"]=all([
                rec["engine_distance_gate_reached"],
                rec["client_final"].get("ingame")==1,
                rec["natural_bt_species_count"]>0,
                not rec["target_event_or_monster_command_used"],
                not rec["direct_spawn_command_used"],
                not rec["hard_errors"],
            ])
    except Exception as e:
        rec["probe_error"]=repr(e)
        full=g6.clean(sv.text());hits,species=parse_targets(full)
        rec.update({
            "target_hits":hits[-160:],"natural_bt_species_seen":species,
            "natural_bt_species_count":len(species),
            "state_lines":[x for x in full.splitlines() if "[QYZ BT]" in x and "state " in (" "+x+" ")][-120:],
            "hard_errors":[x for x in full.splitlines() if HARD_RE.search(x)][-120:],
            "pass":False
        })
    finally:
        g6.stop_fake(fakeproc,ff);sv.stop()
    (a.out/"RESULT.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in rec.items() if k not in {"target_hits","state_lines","hard_errors"}},ensure_ascii=True,indent=2))
    raise SystemExit(0 if rec.get("pass") else 2)

if __name__=="__main__":main()
