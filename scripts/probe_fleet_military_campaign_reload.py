import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
assert_token=sys.argv[3] if len(sys.argv)>3 else ""
out.parent.mkdir(parents=True,exist_ok=True)
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(200,80))
buf=[];lock=threading.Lock();stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(4096)
            if s:
                with lock:buf.append(s)
        except Exception:break

t=threading.Thread(target=reader,daemon=True);t.start()
def snap():
    with lock:return "".join(buf)
def wait_for(pattern,timeout=60,start_at=0):
    end=time.time()+timeout;rx=re.compile(pattern,re.I)
    while time.time()<end and p.isalive():
        if rx.search(snap()[start_at:]): return True
        time.sleep(.25)
    return bool(rx.search(snap()[start_at:]))
def send(s,delay=1.5):
    with lock:buf.append("\n>>> "+s+"\n")
    p.write(s+"\r\n");time.sleep(delay)

server_started=wait_for(r"Server started",45)
if server_started:
    send("gamemode campaign",1.5)
    wait_for(r"Do you want to start a new campaign",10)
    send("n",1.0)
    saved_prompt=wait_for(r"Saved campaigns:",10)
    send("0",.5)
    loaded=wait_for(r"Campaign loaded!",80)
    round_started=False
    if loaded:
        time.sleep(1)
        if re.search(r"Starting a new round",snap(),re.I):
            round_started=wait_for(r"Round started\.",100)
        if not round_started:
            before_start=len(snap());send("start",1.0)
            round_started=wait_for(r"Round started\.",100,before_start)
        if round_started and assert_token:
            send("qyzfleetassert "+assert_token,1.0)
        send("campaigninfo",1.5)
        send("getcampaignmetadata qyz_fm_marker",1.0)
        send("showmoney",1.0)
        send("campaigninfo",1.5)
    send("exit",2.0)
else:
    saved_prompt=loaded=round_started=False

time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
text=snap();out.write_text(text,encoding="utf-8",errors="replace")
clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text)
lines=clean.splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
marker=[x for x in lines if "qyz_fm_marker" in x or "60826" in x]
loc=[x for x in lines if "Current location:" in x]
status=[x for x in lines if re.search(r"CAMPAIGN STATUS|Current location:|Available destinations:|Money:",x,re.I)]
path_assert=[x for x in lines if "[QYZ FLEET ASSERT]" in x]
report={
 "server_started":server_started,
 "saved_campaigns_prompt":saved_prompt,
 "campaign_loaded":loaded,
 "round_started_after_load":round_started,
 "campaign_status_seen":any("CAMPAIGN STATUS" in x for x in lines),
 "current_location":loc[-20:],
 "marker_lines":marker[-50:],
 "campaign_status":status[-100:],
 "hard_errors":hard[-200:],
 "path_assert_lines":path_assert[-30:],
 "path_assert_matched":any("matched=True" in x or "matched=true" in x for x in path_assert),
 "tail":lines[-500:]
}
report["pass"]=bool(report["server_started"] and report["saved_campaigns_prompt"] and report["campaign_loaded"] and report["round_started_after_load"] and report["campaign_status_seen"] and report["current_location"] and (report["path_assert_matched"] if assert_token else True) and not report["hard_errors"])
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="tail"},ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
