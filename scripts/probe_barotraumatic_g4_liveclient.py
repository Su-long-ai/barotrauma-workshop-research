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

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--server",type=pathlib.Path,required=True)
    ap.add_argument("--fake-client",type=pathlib.Path,required=True)
    ap.add_argument("--g6-script",type=pathlib.Path,required=True)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    ap.add_argument("--save-name",default="qyz-bt-g4")
    ap.add_argument("--seed",default="QYZ-BT-G4-01")
    ap.add_argument("--scoped-events-json",type=pathlib.Path,
                    help="JSON list of production {event_id,species,...} candidates selected from the exact current BT package")
    a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    g6=load_g6(a.g6_script)
    slog=a.out/"server.txt";flog=a.out/"fakeclient.txt"
    sv=g6.Server(a.server,slog);fakeproc=ff=None
    scoped_candidates=[]
    if a.scoped_events_json:
        scoped_candidates=json.loads(a.scoped_events_json.read_text(encoding="utf-8"))
        if not isinstance(scoped_candidates,list) or not scoped_candidates:
            raise SystemExit("scoped event candidate list is empty")
    rec={"schema":"qyz.hostile.barotraumatic.g4-mainpath-live-client.v2",
         "seed":a.seed,"save_name":a.save_name,
         "mode":"SCOPED_PRODUCTION_EVENT" if scoped_candidates else "NATURAL_MAINPATH",
         "scoped_candidates":scoped_candidates,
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

        sv.send("qyz_bt_state t0",1)
        progress_receipts=[]
        scoped_receipts=[]
        if scoped_candidates:
            # Deterministic G4: exercise Barotraumatic's own production
            # ScriptedEvent prefab via the engine's event activation command.
            # The candidate list is derived from the exact downloaded BT XML and
            # requires a BT-defined species SpawnAction. No direct spawn command.
            for idx,cand in enumerate(scoped_candidates[:12],1):
                event_id=str(cand.get("event_id","")).strip()
                expected=str(cand.get("species","")).strip().lower()
                if not event_id or not expected: continue
                before=g6.clean(sv.text())
                before_hits,before_species=parse_targets(before)
                prev_sec=0
                mark=sv.mark()
                sv.send(f"triggerevent {event_id}",1)
                initialized=sv.wait_for_new(rf"Initialized event\s+{re.escape(event_id)}\b",15,mark)
                # Let the real ScriptedEvent update loop execute its authored
                # SpawnAction, then ask the observation-only fixture for the
                # exact expected species.
                for sec in (2,5,8,12):
                    sv.pump(max(0.1,sec-(0 if sec==2 else prev_sec)))
                    sv.send(f"qyz_bt_scan_species scoped{idx}_{sec} {expected}",.5)
                    cur=g6.clean(sv.text())
                    _,cur_species=parse_targets(cur)
                    if expected in cur_species:
                        scoped_receipts.append({
                            "event_id":event_id,"expected_species":expected,
                            "initialized":bool(initialized),"observed":True,
                            "source_file":cand.get("source_file"),
                            "spawn_location":cand.get("spawn_location")
                        })
                        rec["scoped_event_witness"]=scoped_receipts[-1]
                        break
                    prev_sec=sec
                else:
                    scoped_receipts.append({
                        "event_id":event_id,"expected_species":expected,
                        "initialized":bool(initialized),"observed":False,
                        "source_file":cand.get("source_file"),
                        "spawn_location":cand.get("spawn_location")
                    })
                if rec.get("scoped_event_witness"): break
            rec["scoped_event_receipts"]=scoped_receipts
            rec["engine_distance_gate_reached"]="NOT_REQUIRED_SCOPED_EVENT"
            if not rec.get("scoped_event_witness"):
                raise RuntimeError(f"no scoped production event produced its authored BT species: {scoped_receipts}")
        else:
            # Historical natural-main-path witness. Test-only route acceleration
            # never invokes an event or direct spawn.
            for pct in (20,30,40,50,60,70,80):
                mark=sv.mark()
                sv.send(f"qyz_bt_progress {pct}",1)
                sv.send(f"qyz_bt_state p{pct}",.5)
                if not sv.wait_for_new(rf"\[QYZ BT\] state label=p{pct}.*distance=",30,mark):
                    progress_receipts.append({"requested_percent":pct,"engine_distance":None,"receipt_timeout":True})
                    continue
                dist=last_distance(g6.clean(sv.text()))
                progress_receipts.append({"requested_percent":pct,"engine_distance":dist})
                if dist is not None and dist>=0.20: break
            rec["progress_receipts"]=progress_receipts
            reached=next((x for x in reversed(progress_receipts) if x["engine_distance"] is not None),None)
            rec["engine_distance_gate_reached"]=bool(reached and reached["engine_distance"]>=0.20)
            if not rec["engine_distance_gate_reached"]:
                raise RuntimeError(f"could not reach engine distance 0.20: {progress_receipts}")

            start=time.monotonic()
            for sec in (0,5,10,15,20,30,40):
                while time.monotonic()-start<sec and sv.p.isalive(): sv.pump(.5)
                sv.send(f"qyz_bt_state hold{sec}",.5)
                sv.send(f"qyz_bt_scan hold{sec}",.5)
            sv.pump(3)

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
            re.search(r">>>\s+(triggerevent|event|monster|spawncharacter)\b",x,re.I)
            for x in commands
        )
        rec["direct_spawn_command_used"]=any(
            re.search(r">>>\s+(monster|spawncharacter)\b",x,re.I) or
            (re.search(r">>>\s+spawn\b",x,re.I) and not re.search(r"spawn\s+mechanic\b",x,re.I))
            for x in commands
        )
        if scoped_candidates:
            rec["pass"]=all([
                bool(rec.get("scoped_event_witness")),
                rec["client_final"].get("ingame")==1,
                rec["natural_bt_species_count"]>0,
                rec["target_event_or_monster_command_used"],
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
