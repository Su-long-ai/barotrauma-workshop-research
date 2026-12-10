#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
sub_name=sys.argv[3] if len(sys.argv)>3 else "DTV-N"
save_name=sys.argv[4] if len(sys.argv)>4 else "qyz-r21-ntcs-semantic"
out.parent.mkdir(parents=True,exist_ok=True)
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,90))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock:buf.append(s)
        except Exception as e:
            with lock:buf.append("\n[PTY reader ended: "+repr(e)+"]\n")
            break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;r=re.compile(rx,re.I)
    while time.time()<end and p.isalive():
        if r.search(snap()[start:]):return True
        time.sleep(.2)
    return bool(r.search(snap()[start:]))
def send(cmd,delay=1.0):
    with lock:buf.append("\n>>> "+cmd+"\n")
    try:p.write(cmd+"\r\n")
    except Exception as e:
        with lock:buf.append("\n[PTY write failed: "+repr(e)+"]\n")
    time.sleep(delay)

server_started=wait_for(r"Server started",180)
campaign_started=round_started=False
if server_started:
    send("gameversion",1)
    send('sub "'+sub_name.replace('"','\\\"')+'"',1.5)
    send("gamemode campaign",1)
    wait_for(r"Do you want to start a new campaign",12);send("y",.7)
    wait_for(r"Enter a save name",12);send(save_name,1.5)
    campaign_started=wait_for(r"Campaign started!",90)
    round_started=wait_for(r"Round started\.",120)
    if round_started:
        time.sleep(6)
        for cmd in ("PrintNTHumans","PrintRegisteredAfflictions","PrintRegisteredItems"):
            send(cmd,2.5)
        send("setcampaignmetadata qyz_ntcs_semantic 2101",.8)
        send("getcampaignmetadata qyz_ntcs_semantic",.8)
        send("endgame",7)
    send("exit",1)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
text=snap();out.write_text(text,encoding="utf-8",errors="replace")
clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text); lines=clean.splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception|Trying to set an unknown (?:double|float|stat)|speedmultiplier",x,re.I)]
report={
 "server_started":server_started,"campaign_started":campaign_started,"round_started":round_started,
 "nt_humans_header":bool(re.search(r"Printing all NTHumans",clean,re.I)),
 "nt_human_seen":bool(re.search(r"NTHuman:\s*Character",clean,re.I)),
 "affliction_registry_header":bool(re.search(r"Here are all the registered afflictions",clean,re.I)),
 "affliction_markers":{x:bool(re.search(r"(?im)^\s*"+re.escape(x)+r"\s*$",clean)) for x in ("arterialcut","spinalcordinjury","brainremoved")},
 "item_registry_header":bool(re.search(r"Here are all the registered items",clean,re.I)),
 "item_registry_entries":len(re.findall(r"Defined by .*?: Data",clean,re.I)),
 "metadata_marker_seen":"qyz_ntcs_semantic" in clean and "2101" in clean,
 "hard_errors":hard[-200:],
 "commands":[x for x in lines if x.startswith(">>> ")],
 "tail":lines[-600:]
}
report["pass"]=bool(
 server_started and campaign_started and round_started and report["nt_humans_header"] and report["nt_human_seen"]
 and report["affliction_registry_header"] and all(report["affliction_markers"].values())
 and report["item_registry_header"] and report["item_registry_entries"]>0
 and report["metadata_marker_seen"] and not hard
)
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="tail"},ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
