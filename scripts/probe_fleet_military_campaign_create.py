import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
sub_name=sys.argv[3] if len(sys.argv)>3 else "[LRSS] D-15歼星舰"
save_name=sys.argv[4] if len(sys.argv)>4 else "qyz-fm-g5"
out.parent.mkdir(parents=True,exist_ok=True)
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(200,80))
buf=[];lock=threading.Lock();stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(4096)
            if s:
                with lock: buf.append(s)
        except Exception as e:
            with lock: buf.append("\n[PTY reader ended: "+repr(e)+"]\n")
            break

t=threading.Thread(target=reader,daemon=True);t.start()

def snap():
    with lock: return "".join(buf)
def wait_for(pattern,timeout=60,start_at=0):
    end=time.time()+timeout;rx=re.compile(pattern,re.I)
    while time.time()<end and p.isalive():
        if rx.search(snap()[start_at:]): return True
        time.sleep(.25)
    return bool(rx.search(snap()[start_at:]))
ansi_re=re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
def clean_text():
    return ansi_re.sub("",snap())
def selected_names():
    names=[]
    for line in clean_text().splitlines():
        m=re.search(r"Selected sub:\s*(.+?)\s*$",line,re.I)
        if m:names.append(m.group(1).strip())
    return names
def send(s,delay=1.5):
    with lock: buf.append("\n>>> "+s+"\n")
    try: p.write(s+"\r\n")
    except Exception as e:
        with lock: buf.append("\n[PTY write failed: "+repr(e)+"]\n")
    time.sleep(delay)
def wait_selection_change(before,timeout=20):
    end=time.time()+timeout
    while time.time()<end and p.isalive():
        names=selected_names()
        if names and (before is None or names[-1]!=before):
            return names[-1]
        time.sleep(.2)
    return None

server_started=wait_for(r"Server started",45)
selected_before=None;selected_after=None
if server_started:
    send("gameversion",1.5)
    names=selected_names();selected_before=names[-1] if names else None
    send('sub "'+sub_name.replace('"','\\\"')+'"',.5)
    selected_after=wait_selection_change(selected_before,20)
    send("gamemode campaign",1.5)
    wait_for(r"Do you want to start a new campaign",10)
    send("y",1.0)
    wait_for(r"Enter a save name",10)
    send(save_name,2.0)
    campaign_started=wait_for(r"Campaign started!",80)
    round_started=wait_for(r"Round started\.",100)
    send("campaigninfo",2.0)
    send("setcampaignmetadata qyz_fm_marker 60826",1.0)
    send("getcampaignmetadata qyz_fm_marker",1.0)
    send("money 1234",1.0)
    send("showmoney",1.5)
    send("campaigninfo",2.0)
    send("endgame",8.0)
    send("campaigninfo",2.0)
    send("exit",2.0)
else:
    campaign_started=False;round_started=False

time.sleep(1);stop=True
try:
    if p.isalive(): p.terminate(force=True)
except Exception: pass
t.join(timeout=3)
text=snap();out.write_text(text,encoding="utf-8",errors="replace")
clean=ansi_re.sub("",text)
lines=clean.splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
selected=[x for x in lines if "Selected sub:" in x]
status=[x for x in lines if re.search(r"CAMPAIGN STATUS|Current location:|Available destinations:|Money:",x,re.I)]
marker=[x for x in lines if "qyz_fm_marker" in x or "60826" in x]
report={
 "server_started":server_started,
 "campaign_started":campaign_started,
 "round_started":round_started,
 "submarine":sub_name,
 "selected_exact":any(re.search(r"Selected sub:\s*"+re.escape(sub_name)+r"\s*$",x,re.I) for x in selected),
 "selected_before":selected_before,
 "selected_after":selected_after,
 "selected_changed":bool(selected_after is not None and (selected_before is None or selected_after!=selected_before)),
 "selected_lines":selected[-20:],
 "campaign_status":status[-100:],
 "marker_lines":marker[-50:],
 "hard_errors":hard[-200:],
 "commands":[x for x in lines if x.startswith(">>> ")],
 "tail":lines[-500:]
}
report["selection_confirmed"]=bool(report["selected_exact"] or report["selected_changed"])
report["pass"]=bool(report["server_started"] and report["campaign_started"] and report["round_started"] and report["selection_confirmed"] and not report["hard_errors"])
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="tail"},ensure_ascii=True,indent=2))
if not report["pass"]: sys.exit(2)
