from __future__ import annotations
import json
import os
import pathlib
import pty
import re
import select
import signal
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET

server=pathlib.Path(sys.argv[1]).resolve()
base=pathlib.Path(__file__).resolve().parents[1]
probe=server/"LocalMods"/"QYZ_OMEGA_R53_MAIN_GRID_TRAVERSAL_COMBINED"
out=base/"evidence"/"cloud"/"r53_main_grid_dense"
out.mkdir(parents=True,exist_ok=True)

for n in ("RESULT.txt","boot.txt","roundstart.txt"):
    try:(probe/n).unlink()
    except FileNotFoundError:pass

root=ET.Element("config",{"version":"1.15.38.1","language":"Simplified Chinese","verboselogging":"false","savedebugconsolelogs":"true","autoordermodlist":"false"})
cps=ET.SubElement(root,"contentpackages")
ET.SubElement(cps,"corepackage",{"path":"Content/ContentPackages/Vanilla.xml"})
regs=ET.SubElement(cps,"regularpackages")
for x in [
    "LocalMods/Home & Harbor/filelist.xml",
    "LocalMods/LuaCsForBarotrauma/filelist.xml",
    "LocalMods/QYZ_OMEGA_R53_MAIN_GRID_TRAVERSAL_COMBINED/filelist.xml",
]:
    ET.SubElement(regs,"package",{"path":x,"enabled":"true"})
tree=ET.ElementTree(root);ET.indent(tree,space="  ");tree.write(server/"config_player.xml",encoding="utf-8",xml_declaration=True)

(server/"serversettings.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<serversettings ServerName="R53 main-grid traversal" name="R53 main-grid traversal" '
    'IsPublic="False" password="" port="28997" queryport="28998" enableupnp="false" '
    'RequireAuthentication="False" StartWhenClientsReady="False" MaxPlayers="4" '
    'AutoRestart="False" TickRate="30" BotCount="3" MaxBotCount="3" '
    'SelectedSubmarine="乾元·极 [R53 MAIN GRID DENSE]" Language="Chinese" />\n',
    encoding="utf-8",
)

master,slave=pty.openpty()
proc=subprocess.Popen([str(server/"DedicatedServer")],cwd=server,stdin=slave,stdout=slave,stderr=slave,close_fds=True,start_new_session=True)
os.close(slave)
buf=[]
stop=False

def reader():
    while not stop:
        try:
            r,_,_=select.select([master],[],[],0.2)
            if r:
                data=os.read(master,65536)
                if not data:break
                buf.append(data)
                for _ in range(data.count(b"\x1b[6n")):
                    try:os.write(master,b"\x1b[1;1R")
                    except OSError:break
            if proc.poll() is not None:break
        except OSError:break

threading.Thread(target=reader,daemon=True).start()

def text():
    return b"".join(buf).decode("utf-8","replace")

def wait(rx,seconds,start=0):
    end=time.time()+seconds
    while time.time()<end:
        if re.search(rx,text()[start:],re.I):return True
        if proc.poll() is not None:break
        time.sleep(0.2)
    return False

def send(cmd,delay=0.7):
    try:os.write(master,(cmd+"\n").encode())
    except OSError:pass
    time.sleep(delay)

report={}
try:
    report["server_started"]=wait("Server started",90)
    if not report["server_started"]:raise RuntimeError("server not started")
    send('sub "乾元·极 [R53 MAIN GRID DENSE]"')
    send("gamemode 0")
    send("botcount 3")
    send("start")
    end=time.time()+75
    while time.time()<end and not (probe/"roundstart.txt").exists():time.sleep(0.2)
    report["roundstart"]=(probe/"roundstart.txt").exists()
    if not report["roundstart"]:raise RuntimeError("roundStart not observed")
    deadline=time.time()+620
    last=""
    while time.time()<deadline and proc.poll() is None:
        try:
            s=(probe/"RESULT.txt").read_text(errors="replace")
            if s!=last:
                progress=[ln for ln in s.splitlines() if re.match(r"^(c\d+_.*_(reached|elapsed|error|unreachable)|passed=|total=|PASS=|driver_exception=)",ln)]
                print("PROGRESS"," | ".join(progress[-20:]),flush=True)
                last=s
            if re.search(r"^PASS=",s,re.M):break
        except FileNotFoundError:pass
        time.sleep(0.5)
    try:result=(probe/"RESULT.txt").read_text(errors="replace")
    except FileNotFoundError:result=""
    report["result"]=result
except Exception as e:
    report["runner_exception"]=repr(e)
finally:
    stop=True
    try:os.killpg(proc.pid,signal.SIGKILL)
    except OSError:pass
    try:proc.wait(timeout=4)
    except Exception:pass
    try:os.close(master)
    except OSError:pass

clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text())
(out/"TRAVERSAL_SERVER.log").write_text(clean,encoding="utf-8",errors="replace")
(out/"TRAVERSAL_RESULT.txt").write_text(report.get("result",""),encoding="utf-8")
report["dlc_loaded"]="[HomeAndHarborServer] DLC loaded" in clean
report["material_errors"]=[
    ln for ln in clean.splitlines()
    if re.search(r"Unhandled Exception|Fatal Error|failed to load content|could not load content|MoonSharp.*Exception|not found.*prefab|prefab.*not found",ln,re.I)
]
report["dynamic_pass"]=(
    "PASS=true" in report.get("result","")
    and report.get("server_started")
    and report.get("roundstart")
    and report["dlc_loaded"]
    and not report["material_errors"]
)
(out/"TRAVERSAL_RESULT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="result"},ensure_ascii=True,indent=2),flush=True)
