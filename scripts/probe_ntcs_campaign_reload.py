#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
marker_key=sys.argv[3] if len(sys.argv)>3 else "qyz_ntcs_semantic"
marker_value=sys.argv[4] if len(sys.argv)>4 else "2101"
out.parent.mkdir(parents=True,exist_ok=True)

def run_once(attempt):
    p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,90))
    buf=[];lock=threading.Lock();stop={"v":False}
    def reader():
        while not stop["v"] and p.isalive():
            try:
                s=p.read(8192)
                if s:
                    with lock:buf.append(s)
            except Exception as e:
                with lock:buf.append("\n[PTY reader ended: "+repr(e)+"]\n")
                break
    th=threading.Thread(target=reader,daemon=True);th.start()
    def snap():
        with lock:return "".join(buf)
    def wait_for(rx,timeout=60,start=0):
        end=time.time()+timeout;pat=re.compile(rx,re.I)
        while time.time()<end and p.isalive():
            if pat.search(snap()[start:]):return True
            time.sleep(.2)
        return bool(pat.search(snap()[start:]))
    def send(cmd,delay=1.0):
        with lock:buf.append("\n>>> "+cmd+"\n")
        try:p.write(cmd+"\r\n")
        except Exception as e:
            with lock:buf.append("\n[PTY write failed: "+repr(e)+"]\n")
        time.sleep(delay)

    server_started=wait_for(r"Server started",70)
    saved_prompt=loaded=round_started=status_seen=False
    if server_started:
        send("gamemode campaign",1.5)
        wait_for(r"Do you want to start a new campaign",12);send("n",1.0)
        saved_prompt=wait_for(r"Saved campaigns:",15)
        if saved_prompt:
            send("0",1.0)
            loaded=wait_for(r"Campaign loaded!",90)
        if loaded:
            round_started=wait_for(r"Round started\.",100)
            send("campaigninfo",1.5)
            send(f"getcampaignmetadata {marker_key}",1.0)
            for cmd in ("PrintNTHumans","PrintRegisteredAfflictions","PrintRegisteredItems"):
                send(cmd,2.0)
            send("campaigninfo",1.0)
        send("exit",1.5)
    time.sleep(1);stop["v"]=True
    try:
        if p.isalive():p.terminate(force=True)
    except Exception:pass
    th.join(timeout=3)
    text=snap()
    clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text);lines=clean.splitlines()
    hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception|Trying to set an unknown (?:double|float|stat)|speedmultiplier",x,re.I)]
    marker=[x for x in lines if marker_key.lower() in x.lower() or marker_value in x]
    rep={
      "attempt":attempt,"server_started":server_started,"saved_campaigns_prompt":saved_prompt,
      "campaign_loaded":loaded,"round_started_after_load":round_started,
      "campaign_status_seen":bool(re.search(r"CAMPAIGN STATUS",clean,re.I)),
      "marker_seen":bool(marker and marker_value in clean),
      "marker_lines":marker[-40:],
      "nt_humans_header":bool(re.search(r"Printing all NTHumans",clean,re.I)),
      "nt_human_seen":bool(re.search(r"NTHuman:\s*Character",clean,re.I)),
      "affliction_registry_header":bool(re.search(r"Here are all the registered afflictions",clean,re.I)),
      "item_registry_header":bool(re.search(r"Here are all the registered items",clean,re.I)),
      "hard_errors":hard[-200:],"tail":lines[-500:]
    }
    rep["pass"]=bool(server_started and saved_prompt and loaded and rep["campaign_status_seen"] and rep["marker_seen"] and rep["nt_humans_header"] and rep["nt_human_seen"] and rep["affliction_registry_header"] and rep["item_registry_header"] and not hard)
    return rep,text

attempts=[];combined=[]
for attempt in range(1,4):
    rep,text=run_once(attempt);attempts.append(rep);combined.append(f"\n===== ATTEMPT {attempt} =====\n"+text)
    if rep["pass"]:break
    time.sleep(8)

best=next((x for x in attempts if x["pass"]),attempts[-1])
report={"schema":"qyz.b1-r21-ntcs-independent-reload.v1","attempts":[{k:v for k,v in x.items() if k!="tail"} for x in attempts],"best":best,"pass":best["pass"]}
out.write_text("".join(combined),encoding="utf-8",errors="replace")
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"attempts":report["attempts"],"pass":report["pass"]},ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
