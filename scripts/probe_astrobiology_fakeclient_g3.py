#!/usr/bin/env python3
"""Astrobiology natural G3 witness with a real campaign protocol client.

The protocol/client machinery is imported from the canonical G6 harness. The only
synthetic entity allowed is a normal human witness bound to the connected client;
no Astrobiology event, monster, species, or target creature is ever forced/spawned.
"""
from __future__ import annotations
import argparse,importlib.util,json,pathlib,re,sys,time

TARGETS={"pelagica","radula","carybdea","cyprinus","carybdea_small","carybdea_medium","sphyrna"}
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

def parse_observation(text:str):
    lines=text.splitlines()
    states=[x for x in lines if "[QYZ Astro EM]" in x]
    hits=[x for x in lines if "[QYZ Astro Probe] target=" in x]
    summaries=[x for x in lines if "[QYZ Astro Probe] summary" in x]
    species=[]
    for x in hits:
        m=re.search(r"species=([^ ]+)",x,re.I)
        if m and m.group(1).lower() in TARGETS and m.group(1).lower() not in species:
            species.append(m.group(1).lower())
    return states,hits,summaries,species

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--server",type=pathlib.Path,required=True)
    ap.add_argument("--fake-client",type=pathlib.Path,required=True)
    ap.add_argument("--g6-script",type=pathlib.Path,required=True)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    ap.add_argument("--save-name",default="qyz-astro-fakeclient-g3")
    ap.add_argument("--seed",default="QYZ-ASTRO-LIVE-01")
    ap.add_argument("--sub",default="Azimuth")
    ap.add_argument("--observe-seconds",type=int,default=175)
    a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)

    g6=load_g6(a.g6_script)
    slog=a.out/"server.txt";flog=a.out/"fakeclient.txt"
    sv=g6.Server(a.server,slog)
    fakeproc=ff=None
    rec={
        "schema":"qyz.world.astrobiology.natural-g3-live-client.v1",
        "campaign_seed":a.seed,"save_name":a.save_name,"sub":a.sub,
        "observe_seconds":a.observe_seconds,
        "target_event_or_monster_command_used":False,
    }
    try:
        if not sv.wait_for(r"Server started",90): raise RuntimeError("server did not start")
        sv.send("gameversion",1)
        fakeproc,ff=g6.start_fake(a.fake_client,a.server,flog,seconds=max(420,a.observe_seconds+220),name="AstroG3Bot")
        lobby=g6.wait_fake(flog,lambda st: st.get("connected")==1 and st.get("lobby")==1,90)
        rec["client_lobby"]=lobby
        if lobby.get("connected")!=1: raise RuntimeError(f"protocol client did not connect: {lobby}")

        sv.send(f'sub "{a.sub}"',1)
        sv.send(f'seed "{a.seed}"',1)
        sv.send("gamemode campaign",1)
        if not sv.wait_for(r"Do you want to start a new campaign",15): raise RuntimeError("campaign prompt missing")
        sv.send("y",1)
        if not sv.wait_for(r"Enter a save name",15): raise RuntimeError("save prompt missing")
        mark=sv.mark();sv.send(a.save_name,1)
        if not sv.wait_for_new(r"Campaign started!",90,mark): raise RuntimeError("campaign did not start")
        if not sv.wait_for_new(r"Round started\.",180,mark): raise RuntimeError("source outpost round did not start")
        initial_ingame=g6.wait_fake(flog,lambda st: st.get("ingame")==1,90)
        if initial_ingame.get("ingame")!=1: raise RuntimeError(f"protocol client not in source outpost: {initial_ingame}")
        rec["client_initial_ingame"]=initial_ingame

        save=g6.wait_save(a.save_name,lambda x:x.get("current_index",-1)>=0,45)
        if not save: raise RuntimeError("campaign save receipt missing")
        rec["source_save"]={"current_index":save.get("current_index"),"map_seed":save.get("map_seed")}
        witness=g6.ensure_live_client_character(sv,flog,"AstroG3Bot","AstroG3WitnessA")
        rec["source_client_witness"]=witness
        if not witness.get("pass"): raise RuntimeError("source client witness not live")

        dest=g6.choose_save_adjacent(save,require_station=False,require_onward=False)
        g6.grant_control_permission(sv,witness["client_name"],"ManageMap","Astrobiology G3 travel selection")
        select=g6.request_campaign_selection(a.server,flog,save["current_index"],dest,"Astrobiology-G3")
        rec["selection_production_request"]=select
        leave=g6.request_manage_round_transition(sv,a.server,witness["client_name"],"Astrobiology-G3",flog)
        rec["leave_production_request"]={k:v for k,v in leave.items() if k!="mark"}
        if not sv.wait_for_new(r"Transitioning to ",45,leave["mark"]):
            raise RuntimeError("source outpost did not enter production travel transition")
        travel_mark=leave["mark"]
        if not sv.wait_for_new(r"Round started\.",180,travel_mark):
            raise RuntimeError("real travel round did not start")
        travel_ingame=g6.wait_fake(flog,lambda st: st.get("ingame")==1,90)
        if travel_ingame.get("ingame")!=1: raise RuntimeError(f"protocol client not in travel round: {travel_ingame}")
        rec["client_travel_ingame"]=travel_ingame
        travel_witness=g6.ensure_live_client_character(sv,flog,"AstroG3Bot","AstroG3WitnessTravel")
        rec["travel_client_witness"]=travel_witness
        if not travel_witness.get("pass"): raise RuntimeError("travel client witness not live")

        # Use the game's official server command to bind the normal witness to the
        # already-connected protocol client. A connected spectator (character_id=0)
        # still triggers the dedicated server's 120s no-live-player round shutdown.
        sv.send('setclientcharacter "AstroG3Bot" "AstroG3WitnessTravel"',1)
        bind_deadline=time.monotonic()+25
        bound=None
        while time.monotonic()<bind_deadline:
            st=g6.fake_state(flog)
            if st.get("ingame")==1 and int(st.get("character_id") or 0)!=0:
                bound=st
                break
            sv.pump(.5)
        rec["travel_client_bound"]=bound or g6.fake_state(flog)
        if not bound:
            raise RuntimeError(f"official setclientcharacter did not bind live witness: {rec['travel_client_bound']}")

        # No event/spawn/monster command below. Leave the route geometry untouched and
        # use the authored 120 s MinMissionTime fallback for the prealpha set.
        start=time.monotonic()
        checkpoints=[0,30,60,90,115,121,130,145,160,175]
        for sec in checkpoints:
            if sec>a.observe_seconds: break
            while time.monotonic()-start<sec and sv.p.isalive():
                sv.pump(min(1.0,max(.05,sec-(time.monotonic()-start))))
            sv.send(f"qyz_astro_emstate live_t{sec}",.5)
            sv.send(f"qyz_astro_scan live_t{sec}",.5)
            # Keep an explicit client-state receipt around the critical 120 s boundary.
            if sec in {115,121,145,175}:
                rec.setdefault("client_checkpoints",{})[str(sec)]=g6.fake_state(flog)
        sv.pump(4)

        full=g6.clean(sv.text())
        states,hits,summaries,species=parse_observation(full)
        rec.update({
            "eventmanager_states":states[-120:],
            "target_hits":hits[-120:],
            "summary_lines":summaries[-120:],
            "natural_species_seen":species,
            "natural_species_count":len(species),
            "hard_errors":[x for x in full.splitlines() if HARD_RE.search(x)][-120:],
            "round_still_alive_after_120":bool(
                rec.get("client_checkpoints",{}).get("121",{}).get("ingame")==1
                and rec.get("client_checkpoints",{}).get("145",{}).get("ingame")==1
            ),
        })
        # Witness preparation may use the official server 'spawn mechanic' fallback.
        # It cannot satisfy this gate because target species are disjoint and must be
        # observed from Astrobiology's authored natural event path.
        commands=[x for x in full.splitlines() if x.strip().startswith(">>> ")]
        rec["console_commands_tail"]=commands[-100:]
        rec["target_event_or_monster_command_used"]=any(
            re.search(r">>>\s+(event|monster|spawncharacter)\b",x,re.I) or
            (re.search(r">>>\s+spawn\b",x,re.I) and not re.search(r"spawn\s+mechanic\b",x,re.I))
            for x in commands
        )
        rec["pass"]=all([
            rec["round_still_alive_after_120"],
            not rec["target_event_or_monster_command_used"],
            not rec["hard_errors"],
            rec["natural_species_count"]>0,
        ])
    except Exception as e:
        rec["probe_error"]=repr(e)
        full=g6.clean(sv.text())
        states,hits,summaries,species=parse_observation(full)
        rec.update({
            "eventmanager_states":states[-120:],
            "target_hits":hits[-120:],
            "summary_lines":summaries[-120:],
            "natural_species_seen":species,
            "natural_species_count":len(species),
            "hard_errors":[x for x in full.splitlines() if HARD_RE.search(x)][-120:],
            "pass":False,
        })
    finally:
        g6.stop_fake(fakeproc,ff)
        sv.stop()

    (a.out/"RESULT.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in rec.items() if k not in {
        "eventmanager_states","target_hits","summary_lines","hard_errors","console_commands_tail"
    }},ensure_ascii=True,indent=2))
    raise SystemExit(0 if rec.get("pass") else 2)

if __name__=="__main__": main()
