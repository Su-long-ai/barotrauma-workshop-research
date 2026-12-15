#!/usr/bin/env python3
from __future__ import annotations
import json,pathlib,re,subprocess,sys,threading,time,xml.etree.ElementTree as ET
from winpty import PtyProcess

if len(sys.argv)<8:
    raise SystemExit("usage: local_probe_runner_r68.py <server_root> <runtime> <probe> <subname> <botcount> <wait_s> <done_token>")

ROOT=pathlib.Path(sys.argv[1]).resolve()
runtime,probe_name,subname=sys.argv[2],sys.argv[3],sys.argv[4]
botcount=int(sys.argv[5]);wait_s=int(sys.argv[6]);done_token=sys.argv[7]
probe=ROOT/"LocalMods"/probe_name
for n in ("RESULT.txt","boot.txt","roundstart.txt"):
    try:(probe/n).unlink()
    except FileNotFoundError:pass

hh=ROOT/"DLC"/"Home & Harbor"/"filelist.xml"
if not hh.exists():
    raise SystemExit(f"licensed Home & Harbor missing: {hh}")
if not (ROOT/"LocalMods"/"LuaCsForBarotrauma"/"filelist.xml").exists():
    raise SystemExit("LuaCsForBarotrauma missing")

root=ET.Element("config",{"version":"1.15.38.1","language":"Simplified Chinese","verboselogging":"false","savedebugconsolelogs":"true","autoordermodlist":"false"})
cps=ET.SubElement(root,"contentpackages")
ET.SubElement(cps,"corepackage",{"path":"Content/ContentPackages/Vanilla.xml"})
rp=ET.SubElement(cps,"regularpackages")
for path in [
    "DLC/Home & Harbor/filelist.xml",
    "LocalMods/LuaCsForBarotrauma/filelist.xml",
    f"LocalMods/{runtime}/filelist.xml",
    f"LocalMods/{probe_name}/filelist.xml",
]:
    ET.SubElement(rp,"package",{"path":path,"enabled":"true"})
tree=ET.ElementTree(root);ET.indent(tree,space="  ");tree.write(ROOT/"config_player.xml",encoding="utf-8",xml_declaration=True)

exe=ROOT/"DedicatedServer.exe"
if not exe.exists():raise SystemExit(f"missing {exe}")
ps=f"$q=Get-Process DedicatedServer -ErrorAction SilentlyContinue | Where-Object {{$_.Path -eq '{str(exe)}'}}; if($q){{$q|Stop-Process -Force}}; Start-Sleep -Milliseconds 500"
subprocess.run(
    ["powershell","-NoProfile","-NonInteractive","-WindowStyle","Hidden","-Command",ps],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),
)

p=PtyProcess.spawn([str(exe),"-ownerkey","0"],cwd=str(ROOT),dimensions=(220,90))
chunks=[]
def read_until(rx,timeout,start=0):
    pat=re.compile(rx,re.I);end=time.time()+timeout
    while time.time()<end and p.isalive():
        try:
            s=p.read(8192)
            if s:
                chunks.append(s)
                if pat.search("".join(chunks)[start:]):return True
        except Exception:time.sleep(.05)
    return bool(pat.search("".join(chunks)[start:]))

server_started=read_until(r"Server started",80)
def send(cmd,delay=.5):
    p.write(cmd+"\r\n");time.sleep(delay)

if not server_started:
    try:
        if p.isalive():p.terminate(force=True)
    except:pass
    txt="".join(chunks)
    (ROOT/f"{probe_name}_{runtime}_r68.log").write_text(txt,encoding="utf-8",errors="replace")
    print(json.dumps({"server_started":False,"round_started":False,"tail":txt[-10000:]},ensure_ascii=False,indent=2))
    raise SystemExit(2)

send(f'sub "{subname}"')
send("gamemode 0")
send(f"botcount {botcount}")
mark=len("".join(chunks))
send("start",.7)
round_started=read_until(r"Round started\.",100,mark)
if not round_started:
    try:send("exit")
    except:pass
    try:
        if p.isalive():p.terminate(force=True)
    except:pass
    txt="".join(chunks)
    report={"server_started":True,"round_started":False,"done":False,"result":"","tail":txt[-12000:]}
    (ROOT/f"{probe_name}_{runtime}_r68_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(3)

stop=False
def drain():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:chunks.append(s)
        except:time.sleep(.05)
threading.Thread(target=drain,daemon=True).start()

deadline=time.time()+wait_s
result=""
while time.time()<deadline and p.isalive():
    try:result=(probe/"RESULT.txt").read_text(encoding="utf-8",errors="replace")
    except FileNotFoundError:result=""
    if done_token in result:break
    time.sleep(.2)

stop=True
try:send("exit")
except:pass
try:
    if p.isalive():p.terminate(force=True)
except:pass
txt="".join(chunks)
log=ROOT/f"{probe_name}_{runtime}_r68.log"
rep=ROOT/f"{probe_name}_{runtime}_r68_report.json"
log.write_text(txt,encoding="utf-8",errors="replace")
report={"server_started":server_started,"round_started":round_started,"done":done_token in result,"result":result,"tail":txt[-10000:]}
rep.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(0 if server_started and round_started and done_token in result else 4)
