import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
trial_dir=out.parent/"trials"
trial_dir.mkdir(parents=True,exist_ok=True)

TRIALS=6
MILESTONES=(20,45,65,82)
SEVERE_RE=re.compile(
    r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|"
    r"failed to add the prefab|\[Lua.*ERROR|MoonSharp.*Exception|ScriptStackOverflowException",
    re.I,
)

def run_trial(n):
    log_path=trial_dir/f"trial_{n:02d}.txt"
    p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(200,70))
    buf=[];lock=threading.Lock();stop=False

    def reader():
        while not stop and p.isalive():
            try:
                s=p.read(4096)
                if s:
                    with lock: buf.append(s)
            except Exception:
                break

    t=threading.Thread(target=reader,daemon=True)
    t.start()

    def text_now():
        with lock:
            return "".join(buf)

    def send(cmd,delay):
        with lock: buf.append("\n>>> "+cmd+"\n")
        try:
            p.write(cmd+"\r\n")
        except Exception as e:
            with lock: buf.append("\n[PTY write failed: "+repr(e)+"]\n")
            return False
        time.sleep(delay)
        return p.isalive()

    def wait_for(pattern,seconds):
        rx=re.compile(pattern,re.I)
        end=time.monotonic()+seconds
        while time.monotonic()<end and p.isalive():
            if rx.search(text_now()): return True
            time.sleep(.25)
        return bool(rx.search(text_now()))

    seed=f"QYZ-ASTRO-G3-{n:02d}"
    save=f"qyz-astro-natural-{n:02d}"
    probe_error=None
    try:
        if not wait_for(r"Server started",90):
            raise RuntimeError("server did not start")
        for cmd,delay in [
            ("gameversion",1),
            ("sub Azimuth",1),
            (f"seed {seed}",1),
            ("gamemode campaign",1),
        ]:
            if not send(cmd,delay): raise RuntimeError("server exited during setup")
        if not wait_for(r"Do you want to start a new campaign",15):
            raise RuntimeError("campaign prompt missing")
        send("y",1)
        if not wait_for(r"Enter a save name",15):
            raise RuntimeError("save-name prompt missing")
        start_mark=len(text_now())
        send(save,1)
        end=time.monotonic()+80
        while time.monotonic()<end:
            new=text_now()[start_mark:]
            if "Campaign started!" in new and re.search(r"Round started\.?\s*$",new,re.I|re.M):
                break
            time.sleep(.5)
        else:
            raise RuntimeError("initial campaign round did not start")

        send("campaigninfo",2)
        # Leave the source outpost through the normal campaign console path used by
        # the prior natural witness. No event/spawn command is issued.
        send("endgame",6)
        send("campaigndestination 0",2)
        send("campaigninfo",2)
        travel_mark=len(text_now())
        send("startgame",2)
        end=time.monotonic()+90
        while time.monotonic()<end:
            if re.search(r"Round started\.?\s*$",text_now()[travel_mark:],re.I|re.M):
                break
            time.sleep(.5)
        else:
            raise RuntimeError("travel round did not start")

        # Exercise every authored Astrobiology distance band (0.15/0.40/0.60/0.80)
        # without triggering an event or spawning a creature. The only mutation is
        # moving the main submarine along the already selected real route.
        for pct in MILESTONES:
            send(f"qyz_astro_progress {pct}",2)
            send(f"qyz_astro_scan p{pct}_enter",1)
            time.sleep(8)
            send(f"qyz_astro_scan p{pct}_settled",1)

        send("campaigninfo",2)
    except Exception as e:
        probe_error=repr(e)
    finally:
        try:
            if p.isalive():
                send("endgame",4)
                send("exit",1)
        except Exception:
            pass
        time.sleep(.5)
        stop=True
        try:
            if p.isalive(): p.terminate(force=True)
        except Exception:
            pass
        t.join(timeout=3)

    text=text_now()
    log_path.write_text(text,encoding="utf-8",errors="replace")
    lines=text.splitlines()
    hits=[x for x in lines if "[QYZ Astro Probe] target=" in x]
    summaries=[x for x in lines if "[QYZ Astro Probe] summary" in x]
    loaded=[x for x in lines if "[QYZ Astro Probe] loaded" in x]
    severe=[x for x in lines if SEVERE_RE.search(x)]
    seen=[]
    for x in hits:
        m=re.search(r"species=([^ ]+)",x)
        if m and m.group(1) not in seen: seen.append(m.group(1))
    commands=[x for x in lines if x.startswith(">>> ")]
    progressed=[]
    for pct in MILESTONES:
        if any(f"[QYZ Astro Probe] progress ok pct={pct}" in x for x in lines):
            progressed.append(pct)
    report={
        "trial":n,
        "seed":seed,
        "save_name":save,
        "probe_error":probe_error,
        "campaign_started":any("Campaign started!" in x for x in lines),
        "rounds_started":sum(bool(re.search(r"\bRound started\.?\s*$",x,re.I)) for x in lines),
        "route_selected":any(" selected." in x for x in lines),
        "milestones_requested":list(MILESTONES),
        "milestones_observed":progressed,
        "event_or_spawn_command_used":any(
            re.search(r"^>>>\s+(event|spawn|spawncharacter|monster)\b",x,re.I) for x in lines
        ),
        "astrobiology_loaded":any("Loading content package Astrobiology" in x for x in lines),
        "barotraumatic_loaded":any(
            "Loading content package Barotraumatic" in x and "汉化" not in x for x in lines
        ),
        "probe_loaded":bool(loaded),
        "target_hits":hits,
        "summary_lines":summaries,
        "natural_species_seen":seen,
        "natural_species_count":len(seen),
        "commands":commands,
        "severe":severe[-240:],
    }
    report["clean_trial"]=all([
        report["campaign_started"],
        report["rounds_started"]>=2,
        report["route_selected"],
        report["milestones_observed"]==list(MILESTONES),
        not report["event_or_spawn_command_used"],
        report["astrobiology_loaded"],
        report["barotraumatic_loaded"],
        report["probe_loaded"],
        not report["severe"],
        report["probe_error"] is None,
    ])
    (trial_dir/f"trial_{n:02d}.json").write_text(
        json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8"
    )
    return report,text

trials=[]
combined=[]
for n in range(1,TRIALS+1):
    rep,txt=run_trial(n)
    trials.append(rep)
    combined.append(f"\n===== ASTROBIOLOGY NATURAL G3 TRIAL {n:02d} =====\n"+txt)

out.write_text("".join(combined),encoding="utf-8",errors="replace")
clean=[x for x in trials if x["clean_trial"]]
hit=[x for x in clean if x["natural_species_count"]>0]
species=[]
for tr in hit:
    for sp in tr["natural_species_seen"]:
        if sp not in species: species.append(sp)

aggregate={
    "schema":"qyz.world.astrobiology.natural_g3.matrix.v3",
    "trial_count":TRIALS,
    "clean_trial_count":len(clean),
    "hit_trial_count":len(hit),
    "natural_species_seen":species,
    "natural_species_count":len(species),
    "milestones_percent":list(MILESTONES),
    "event_or_spawn_command_used":any(x["event_or_spawn_command_used"] for x in trials),
    "severe_count":sum(len(x["severe"]) for x in trials),
    "trials":trials,
}
# One naturally generated authored species is enough to prove G3 existence.
# We require 5/6 infrastructure-clean independent campaigns so a flaky runner
# cannot manufacture either PASS or FAIL.
aggregate["matrix_valid"]=len(clean)>=5 and not aggregate["event_or_spawn_command_used"]
aggregate["g3_content_pass"]=aggregate["matrix_valid"] and len(hit)>=1
aggregate["pass"]=aggregate["g3_content_pass"]
out.with_suffix(".json").write_text(
    json.dumps(aggregate,ensure_ascii=False,indent=2),encoding="utf-8"
)
print(json.dumps({
    "schema":aggregate["schema"],
    "clean_trial_count":aggregate["clean_trial_count"],
    "hit_trial_count":aggregate["hit_trial_count"],
    "natural_species_seen":aggregate["natural_species_seen"],
    "milestones_percent":aggregate["milestones_percent"],
    "matrix_valid":aggregate["matrix_valid"],
    "g3_content_pass":aggregate["g3_content_pass"],
},ensure_ascii=True,indent=2))
if not aggregate["g3_content_pass"]:
    sys.exit(1)
