import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
sub_name=sys.argv[3] if len(sys.argv)>3 else "[LRSS] D-15歼星舰"
save_name=sys.argv[4] if len(sys.argv)>4 else "qyz-fm-g5"
assert_token=sys.argv[5] if len(sys.argv)>5 else ""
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
def send(s,delay=1.5):
    with lock: buf.append("\n>>> "+s+"\n")
    try: p.write(s+"\r\n")
    except Exception as e:
        with lock: buf.append("\n[PTY write failed: "+repr(e)+"]\n")
    time.sleep(delay)

server_started=wait_for(r"Server started",45)
if server_started:
    send("gameversion",1.5)
    send('sub "'+sub_name.replace('"','\\\"')+'"',2.0)
    send("gamemode campaign",1.5)
    wait_for(r"Do you want to start a new campaign",10)
    send("y",1.0)
    wait_for(r"Enter a save name",10)
    send(save_name,2.0)
    campaign_started=wait_for(r"Campaign started!",80)
    round_started=wait_for(r"Round started\.",100)
    if round_started and assert_token:
        send("qyzfleetassert "+assert_token,1.0)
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
clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text)
lines=clean.splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
selected=[x for x in lines if "Selected sub:" in x]
status=[x for x in lines if re.search(r"CAMPAIGN STATUS|Current location:|Available destinations:|Money:",x,re.I)]
marker=[x for x in lines if "qyz_fm_marker" in x or "60826" in x]
path_assert=[x for x in lines if "[QYZ FLEET ASSERT]" in x]
report={
 "server_started":server_started,
 "campaign_started":campaign_started,
 "round_started":round_started,
 "submarine":sub_name,
 "selected_exact":any(re.search(r"Selected sub:\s*"+re.escape(sub_name)+r"\s*$",x,re.I) for x in selected),
 "selected_console_prefix_match":(
     (lambda m: bool(m and m.group(0).rstrip()) and any(
         ("Selected sub: "+m.group(0).rstrip()).lower() in x.lower() for x in selected
     ))(re.match(r"^[\\x00-\\x7f]+",sub_name))
 ),
 "selected_lines":selected[-20:],
 "campaign_status":status[-100:],
 "marker_lines":marker[-50:],
 "path_assert_lines":path_assert[-30:],
 "path_assert_matched":any("matched=True" in x or "matched=true" in x for x in path_assert),
 "hard_errors":hard[-200:],
 "commands":[x for x in lines if x.startswith(">>> ")],
 "tail":lines[-500:]
}
report["selection_confirmed"]=bool(report["path_assert_matched"] if assert_token else (report["selected_exact"] or report["selected_console_prefix_match"]))
report["pass"]=bool(report["server_started"] and report["campaign_started"] and report["round_started"] and report["selection_confirmed"] and not report["hard_errors"])
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="tail"},ensure_ascii=True,indent=2))
if not report["pass"]: sys.exit(2)
