#!/usr/bin/env python3
import json,os,pathlib,re,subprocess,sys,threading,time
import psutil
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
cycles=int(sys.argv[3]) if len(sys.argv)>3 else 4
sub_name=sys.argv[4] if len(sys.argv)>4 else "[LRSS] D-15歼星舰"
assert_token=sys.argv[5] if len(sys.argv)>5 else ""
save_name=sys.argv[6] if len(sys.argv)>6 else "qyz-fm-g7"
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,90))
proc=psutil.Process(p.pid)
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock:buf.append(s)
        except Exception:break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;r=re.compile(rx,re.I)
    while time.time()<end and p.isalive():
        if r.search(snap()[start:]):return True
        time.sleep(.2)
    return bool(r.search(snap()[start:]))
ansi_re=re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
def selected_names():
    clean=ansi_re.sub("",snap())
    out=[]
    for line in clean.splitlines():
        m=re.search(r"Selected sub:\s*(.+?)\s*$",line,re.I)
        if m:out.append(m.group(1).strip())
    return out
def wait_selection_change(before,timeout=20):
    end=time.time()+timeout
    while time.time()<end and p.isalive():
        names=selected_names()
        if names and (before is None or names[-1]!=before):return names[-1]
        time.sleep(.2)
    return None
def send(cmd,delay=.8):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)
def metrics():
    try:
        m=proc.memory_info()
        return {"rss":m.rss,"vms":m.vms,"cpu_time":sum(proc.cpu_times()[:2]),"threads":proc.num_threads(),"handles":proc.num_handles()}
    except Exception as e:return {"error":repr(e)}

server_started=wait_for(r"Server started",180)
records=[];selected_before=None;selected_after=None
if server_started:
    names=selected_names();selected_before=names[-1] if names else None
    send('sub "'+sub_name.replace('"','\\\"')+'"',.4)
    selected_after=wait_selection_change(selected_before,20)
    send("gamemode campaign",.8)
    wait_for(r"Do you want to start a new campaign",10);send("y",.5)
    wait_for(r"Enter a save name",10);send(save_name,1.0)
    start0=len(snap())
    ok=wait_for(r"Round started\.",100,start0)
    if ok and assert_token: send("qyzfleetassert "+assert_token,.7)
    records.append({"cycle":1,"round_started":ok,"metrics_after_start":metrics()})
    for c in range(2,cycles+1):
        before_end=len(snap());send("endgame",4.0)
        end_slice=snap()[before_end:]
        rec={"cycle":c-1,"end_command_seen":">>> endgame" in end_slice,"metrics_after_end":metrics()}
        records[-1].update(rec)
        before_start=len(snap());send("start",1.0)
        ok=wait_for(r"Round started\.",100,before_start)
        if ok and assert_token: send("qyzfleetassert "+assert_token,.7)
        records.append({"cycle":c,"round_started":ok,"metrics_after_start":metrics()})
    before_end=len(snap());send("endgame",4.0)
    records[-1]["end_command_seen"]=">>> endgame" in snap()[before_end:]
    records[-1]["metrics_after_end"]=metrics()
    send("exit",1.0)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
text=snap();out.with_suffix(".txt").write_text(text,encoding="utf-8",errors="replace")
save_identity={"checked":False,"match":False,"expected_submarine":sub_name,"save_name":save_name}
localappdata=os.environ.get("LOCALAPPDATA")
if localappdata:
    try:
        save_dir=pathlib.Path(localappdata)/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
        saves=sorted(save_dir.glob(save_name+"*.save"),key=lambda x:x.stat().st_mtime,reverse=True)
        if saves:
            inspect_out=out.with_name(out.stem+"_SAVE_INSPECT.json")
            inspector=pathlib.Path(__file__).with_name("inspect_barotrauma_save.py")
            cp=subprocess.run([sys.executable,str(inspector),str(saves[0]),"--out",str(inspect_out)],
                              stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace")
            inspected=json.loads(inspect_out.read_text(encoding="utf-8")) if cp.returncode==0 and inspect_out.exists() else {}
            actual=inspected.get("submarine","")
            save_identity.update({"checked":True,"match":actual==sub_name,"actual_submarine":actual,
                                  "save":str(saves[0]),"inspect_rc":cp.returncode})
        else: save_identity["reason"]="save_not_found"
    except Exception as e: save_identity["reason"]=repr(e)
else: save_identity["reason"]="LOCALAPPDATA_unset"
clean=ansi_re.sub("",text);lines=clean.splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
round_count=sum(1 for x in lines if re.search(r"Round started\.",x,re.I))
path_assert=[x for x in lines if "[QYZ FLEET ASSERT]" in x]
path_assert_count=sum(1 for x in path_assert if "matched=True" in x or "matched=true" in x)
selected=[x for x in lines if "Selected sub:" in x]
selected_exact=any(re.search(r"Selected sub:\s*"+re.escape(sub_name)+r"\s*$",x,re.I) for x in selected)
m=re.match(r"^[\\x00-\\x7f]+",sub_name)
prefix=(m.group(0).rstrip() if m else "")
selected_console_prefix_match=bool(prefix and any(("Selected sub: "+prefix).lower() in x.lower() for x in selected))
selected_changed=bool(selected_after is not None and (selected_before is None or selected_after!=selected_before))
identity_confirmed=(path_assert_count>=cycles if assert_token else (selected_exact or selected_console_prefix_match or selected_changed))
rss=[r.get("metrics_after_start",{}).get("rss") for r in records if isinstance(r.get("metrics_after_start",{}).get("rss"),int)]
report={
 "server_started":server_started,"requested_cycles":cycles,"records":records,
 "observed_round_started_lines":round_count,"hard_errors":hard[-300:],
 "submarine":sub_name,"path_assert_token":assert_token,"save_name":save_name,"path_assert_count":path_assert_count,"path_assert_lines":path_assert[-50:],
 "selected_lines":selected[-30:],"selected_exact":selected_exact,
 "selected_before":selected_before,"selected_after":selected_after,"selected_changed":selected_changed,
 "selected_console_prefix_match":selected_console_prefix_match,"console_identity_confirmed":identity_confirmed,"save_identity":save_identity,"identity_confirmed":(identity_confirmed or save_identity.get("match",False)),
 "rss_start_bytes":rss[0] if rss else None,"rss_end_bytes":rss[-1] if rss else None,
 "rss_growth_bytes":(rss[-1]-rss[0]) if len(rss)>=2 else None
}
report["pass"]=bool(server_started and len(records)==cycles and all(r.get("round_started") and r.get("end_command_seen") for r in records) and round_count>=cycles and (identity_confirmed or save_identity.get("match",False)) and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
