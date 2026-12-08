import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(180,60))
buf=[];lock=threading.Lock();stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(4096)
            if s:
                with lock:buf.append(s)
        except Exception:break

t=threading.Thread(target=reader,daemon=True);t.start()

def snapshot():
    with lock:return "".join(buf)

def wait_for(pattern,timeout=60):
    end=time.time()+timeout
    rx=re.compile(pattern,re.I)
    while time.time()<end and p.isalive():
        if rx.search(snapshot()): return True
        time.sleep(0.25)
    return bool(rx.search(snapshot()))

def send(s,delay=1.5):
    with lock:buf.append("\n>>> "+s+"\n")
    p.write(s+"\r\n")
    time.sleep(delay)

wait_for(r"Server started",30)
send("gamemode campaign",1.5)
wait_for(r"Do you want to start a new campaign",10)
send("n",1.5)
wait_for(r"Saved campaigns:",10)
send("0",0.5)
campaign_loaded=wait_for(r"Campaign loaded!",75)
round_autostart = False
if campaign_loaded:
    # Some heavier campaign stacks immediately resume/start a round after the
    # campaign object is loaded. Console commands sent during level generation
    # are accepted by ConPTY but can be consumed before the console is ready.
    # If round initialization begins, wait until the round is fully live.
    time.sleep(1.0)
    current = snapshot()
    if re.search(r"Starting a new round", current, re.I):
        round_autostart = True
        wait_for(r"Round started\.",90)
    else:
        # Give the lobby one short settling window even when no round resumes.
        time.sleep(2.0)
    send("campaigninfo",1)
    wait_for(r"CAMPAIGN STATUS",20)
send("exit",2)

time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
report={
 "server_started":any("server started" in x.lower() for x in lines),
 "saved_campaigns_prompt":any("Saved campaigns:" in x for x in lines),
 "campaign_loaded":any("Campaign loaded!" in x for x in lines),
 "round_autostart":round_autostart,
 "round_started_after_load":any("Round started." in x for x in lines),
 "load_failed":any("Failed to load the campaign" in x for x in lines),
 "campaign_status":any("CAMPAIGN STATUS" in x for x in lines),
 "current_location":[x for x in lines if "Current location:" in x][-20:],
 "support_loaded":any("[QYZ New Wrecks CN] runtime support loaded" in x for x in lines),
 "errors":[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)][-200:],
 "tail":lines[-300:]
}
report["pass"]=all([
 report["server_started"],report["saved_campaigns_prompt"],report["campaign_loaded"],
 not report["load_failed"],report["campaign_status"],report["current_location"],
 report["support_loaded"],not report["errors"]
])
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
