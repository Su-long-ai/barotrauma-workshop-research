from __future__ import annotations
import json,pathlib,re,subprocess,sys,threading,time,xml.etree.ElementTree as ET
from winpty import PtyProcess

ROOT=pathlib.Path(r"D:\qyz_r25_server_iso")
if len(sys.argv)<6:
    raise SystemExit("usage: runner_v2.py <runtime> <probe> <subname> <wait_s> <done_token>")
runtime,probe_name,subname=sys.argv[1],sys.argv[2],sys.argv[3]
wait_s=int(sys.argv[4]);done_token=sys.argv[5]
probe=ROOT/"LocalMods"/probe_name
for n in ("RESULT.txt","boot.txt","roundstart.txt"):
    try:(probe/n).unlink()
    except FileNotFoundError:pass

# config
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

subprocess.run(["powershell","-NoProfile","-NonInteractive","-Command",
 r"$q=Get-Process DedicatedServer -ErrorAction SilentlyContinue | Where-Object {$_.Path -eq 'D:\qyz_r25_server_iso\DedicatedServer.exe'}; if($q){$q|Stop-Process -Force}; Start-Sleep -Milliseconds 400"],
 stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

p=PtyProcess.spawn([str(ROOT/"DedicatedServer.exe"),"-ownerkey","0"],cwd=str(ROOT),dimensions=(220,90))
chunks=[]
def read_until(rx,timeout):
    pat=re.compile(rx,re.I);end=time.time()+timeout
    while time.time()<end and p.isalive():
        try:
            s=p.read(8192)
            if s:
                chunks.append(s)
                if pat.search("".join(chunks)):return True
        except Exception:
            time.sleep(.05)
    return bool(pat.search("".join(chunks)))

server_started=read_until(r"Server started",80)
if not server_started:
    try:
        if p.isalive():p.terminate(force=True)
    except:pass
    txt="".join(chunks)
    (ROOT/f"{probe_name}_{runtime}_v2.log").write_text(txt,encoding="utf-8",errors="replace")
    print(json.dumps({"server_started":False,"tail":txt[-8000:]},ensure_ascii=False,indent=2))
    raise SystemExit(2)

def send(cmd):
    p.write(cmd+"\r\n");time.sleep(.5)

send(f'sub "{subname}"')
send("gamemode 0")
send("botcount 0")
startpos=len("".join(chunks))
send("start")
round_started=read_until(r"Round started\.",90)
if not round_started:
    send("exit")
    try:
        if p.isalive():p.terminate(force=True)
    except:pass
    txt="".join(chunks)
    (ROOT/f"{probe_name}_{runtime}_v2.log").write_text(txt,encoding="utf-8",errors="replace")
    print(json.dumps({"server_started":True,"round_started":False,"tail":txt[-10000:]},ensure_ascii=False,indent=2))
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
    try: result=(probe/"RESULT.txt").read_text(encoding="utf-8",errors="replace")
    except FileNotFoundError: result=""
    if done_token in result:break
    time.sleep(.2)

stop=True
try:send("exit")
except:pass
try:
    if p.isalive():p.terminate(force=True)
except:pass
txt="".join(chunks)
(ROOT/f"{probe_name}_{runtime}_v2.log").write_text(txt,encoding="utf-8",errors="replace")
report={"server_started":server_started,"round_started":round_started,"done":done_token in result,"result":result,"tail":txt[-6000:]}
(ROOT/f"{probe_name}_{runtime}_v2_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(0 if server_started and round_started and done_token in result else 4)
