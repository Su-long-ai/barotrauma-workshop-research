#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
sub_name=sys.argv[3] if len(sys.argv)>3 else "海夜曲级洋誓歌号"
assert_token=sys.argv[4] if len(sys.argv)>4 else "3330701878"
out.parent.mkdir(parents=True,exist_ok=True)

p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,90))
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
def clean(s):
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s)
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;r=re.compile(rx,re.I|re.S)
    while time.time()<end and p.isalive():
        if r.search(clean(snap()[start:])):return True
        time.sleep(.25)
    return bool(r.search(clean(snap()[start:])))
def send(cmd,delay=.8):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)

server_started=wait_for(r"Server started",70);campaign_started=False;round_started=False
if server_started:
    send('sub "'+sub_name.replace('"','\\\"')+'"',1.5)
    send("gamemode campaign",1.0)
    if wait_for(r"Do you want to start a new campaign",12):
        send("y",.6)
        if wait_for(r"Enter a save name",12):
            send("qyz-carrier-g4",1.5)
            campaign_started=wait_for(r"Campaign started!",90)
            round_started=wait_for(r"Round started\.",120)
            if round_started:
                send("qyzfleetassert "+assert_token,1.0)
                start=len(snap());send("qyzcarrierg4",1.0)
                wait_for(r"\[QYZ CARRIER G4\] RESULT",35,start)
    send("exit",1.0)

time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
text=snap();out.with_suffix(".txt").write_text(text,encoding="utf-8",errors="replace")
lines=clean(text).splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception|\[QYZ CARRIER G4\] EXCEPTION",x,re.I)]
asserts=[x for x in lines if "[QYZ FLEET ASSERT]" in x]
summary=[x for x in lines if "[QYZ CARRIER G4] SUMMARY" in x]
result=[x for x in lines if "[QYZ CARRIER G4] RESULT" in x]
links=[x for x in lines if "[QYZ CARRIER G4] LINK " in x]
connected=[x for x in lines if "[QYZ CARRIER G4] CONNECTED " in x]
m=None
if summary:
    m=re.search(r"linkedEntities=(\d+) loadedLinked=(\d+) connectedSubs=(\d+) nonOutpostLoaded=(\d+)",summary[-1])
r=None
if result:
    r=re.search(r"passEight=(True|False) distinctPositions=(\d+) allConnected=(True|False)",result[-1],re.I)
report={
 "server_started":server_started,"campaign_started":campaign_started,"round_started":round_started,
 "path_assert_matched":any("matched=True" in x or "matched=true" in x for x in asserts),
 "summary_line":summary[-1] if summary else None,
 "result_line":result[-1] if result else None,
 "linked_entities":int(m.group(1)) if m else None,
 "loaded_linked":int(m.group(2)) if m else None,
 "connected_subs":int(m.group(3)) if m else None,
 "non_outpost_loaded":int(m.group(4)) if m else None,
 "pass_eight":bool(r and r.group(1).lower()=="true"),
 "distinct_positions":int(r.group(2)) if r else None,
 "all_connected":bool(r and r.group(3).lower()=="true"),
 "link_lines":links[-40:],"connected_lines":connected[-40:],"hard_errors":hard[-200:]
}
report["pass"]=bool(server_started and campaign_started and round_started and report["path_assert_matched"] and report["pass_eight"] and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k not in {"link_lines","connected_lines"}},ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
