#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
sub_name=sys.argv[3];assert_token=sys.argv[4]
out.parent.mkdir(parents=True,exist_ok=True)

p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(230,95))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            x=p.read(8192)
            if x:
                with lock:buf.append(x)
        except Exception:break
threading.Thread(target=reader,daemon=True).start()

def snap():
    with lock:return "".join(buf)
def clean(x):return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",x)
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
    send('sub "'+sub_name.replace('"','\\\"')+'"',1.3)
    send("gamemode campaign",1.0)
    if wait_for(r"Do you want to start a new campaign",12):
        send("y",.5)
        if wait_for(r"Enter a save name",12):
            send("qyz-ship-fit",1.2)
            campaign_started=wait_for(r"Campaign started!",90)
            round_started=wait_for(r"Round started\.",120)
            if round_started:
                send("qyzfleetassert "+assert_token,.8)
                st=len(snap());send("qyzmilg3audit",1.0)
                wait_for(r"\[QYZ MIL G3\] SUMMARY",45,st)
    send("exit",1.0)

time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass

text=snap();out.with_suffix(".txt").write_text(text,encoding="utf-8",errors="replace")
lines=clean(text).splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception|\[QYZ MIL G3\] EXCEPTION",x,re.I)]
asserts=[x for x in lines if "[QYZ FLEET ASSERT]" in x]
shipfit=[x for x in lines if "[QYZ MIL G3] SHIPFIT " in x]
fitpkg=[x for x in lines if "[QYZ MIL G3] FITPKG " in x]
sm=None
if shipfit:
    sm=re.search(r"sub=(.*?) path=(.*?) items=(\d+) fabricators=(\d+) containers=(\d+) weaponContainers=(\d+) stores=(\d+) shipAmmo=(\d+) compatibleShipAmmo=(\d+) incompatibleShipAmmo=(\d+)",shipfit[-1])
packages={}
for line in fitpkg:
    m=re.search(r"FITPKG key=(\S+) shipAmmo=(\d+) compatible=(\d+)",line)
    if m:packages[m.group(1)]={"ship_ammo":int(m.group(2)),"compatible":int(m.group(3))}
report={
 "server_started":server_started,"campaign_started":campaign_started,"round_started":round_started,
 "path_assert_matched":any("matched=True" in x or "matched=true" in x for x in asserts),
 "shipfit_line":shipfit[-1] if shipfit else None,
 "sub":sm.group(1).strip() if sm else None,"path":sm.group(2).strip() if sm else None,
 "items":int(sm.group(3)) if sm else None,"fabricators":int(sm.group(4)) if sm else None,
 "containers":int(sm.group(5)) if sm else None,"weapon_containers":int(sm.group(6)) if sm else None,
 "stores":int(sm.group(7)) if sm else None,"ship_ammo":int(sm.group(8)) if sm else None,
 "compatible_ship_ammo":int(sm.group(9)) if sm else None,"incompatible_ship_ammo":int(sm.group(10)) if sm else None,
 "package_fit":packages,"hard_errors":hard[-200:]
}
report["pass"]=bool(server_started and campaign_started and round_started and report["path_assert_matched"] and
                    report["weapon_containers"] and report["weapon_containers"]>0 and
                    report["compatible_ship_ammo"] and report["compatible_ship_ammo"]>0 and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
