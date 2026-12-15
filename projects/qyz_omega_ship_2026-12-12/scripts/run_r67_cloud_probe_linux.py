#!/usr/bin/env python3
from __future__ import annotations
import json, os, pathlib, pty, re, select, subprocess, sys, threading, time
import xml.etree.ElementTree as ET

server=pathlib.Path(sys.argv[1]).resolve()
base=pathlib.Path(__file__).resolve().parents[1]
probe=server/"LocalMods"/"QYZ_OMEGA_R67_CLOUD_D5"
evidence=base/"evidence"/"cloud"/"r67_d5_dynamic"
evidence.mkdir(parents=True,exist_ok=True)

for n in ("RESULT.txt","boot.txt","roundstart.txt"):
    try:(probe/n).unlink()
    except FileNotFoundError:pass

root=ET.Element("config",{
    "version":"1.15.38.1","language":"Simplified Chinese",
    "verboselogging":"true","savedebugconsolelogs":"true","autoordermodlist":"false"
})
cps=ET.SubElement(root,"contentpackages")
ET.SubElement(cps,"corepackage",{"path":"Content/ContentPackages/Vanilla.xml"})
regs=ET.SubElement(cps,"regularpackages")
packages=[]
hh=server/"DLC"/"Home & Harbor"/"filelist.xml"
if hh.exists():
    packages.append("DLC/Home & Harbor/filelist.xml")
packages.extend([
    "LocalMods/LuaCsForBarotrauma/filelist.xml",
    "LocalMods/QYZ_OMEGA_R67_CLOUD_D5/filelist.xml",
])
for x in packages:
    ET.SubElement(regs,"package",{"path":x,"enabled":"true"})
tree=ET.ElementTree(root);ET.indent(tree,space="  ")
tree.write(server/"config_player.xml",encoding="utf-8",xml_declaration=True)

(server/"serversettings.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<serversettings ServerName="QYZ OMEGA R67 Cloud" name="QYZ OMEGA R67 Cloud" '
    'IsPublic="False" password="" port="28997" queryport="28998" enableupnp="false" '
    'RequireAuthentication="False" StartWhenClientsReady="False" AllowSpectating="True" '
    'MaxPlayers="4" AutoRestart="False" SaveServerLogs="True" TickRate="30" '
    'BotCount="0" MaxBotCount="0" GameModeIdentifier="sandbox" '
    'SelectedSubmarine="QYZ_R67_CLOUD" Language="Chinese" />\n',
    encoding="utf-8"
)

exe=server/"DedicatedServer"
if not exe.exists(): exe=server/"DedicatedServer.dll"
cmd=[str(exe)] if exe.suffix!=".dll" else ["dotnet",str(exe)]

master,slave=pty.openpty()
proc=subprocess.Popen(cmd,cwd=server,stdin=slave,stdout=slave,stderr=slave,close_fds=True)
os.close(slave)
buf=[];stop=False
def reader():
    while not stop and proc.poll() is None:
        try:
            r,_,_=select.select([master],[],[],0.25)
            if r:
                b=os.read(master,65536)
                if not b: break
                buf.append(b.decode("utf-8","replace"))
        except OSError: break
threading.Thread(target=reader,daemon=True).start()

def text(): return "".join(buf)
def wait(rx,timeout,start=0):
    pat=re.compile(rx,re.I);end=time.time()+timeout
    while time.time()<end and proc.poll() is None:
        if pat.search(text()[start:]): return True
        time.sleep(.25)
    return bool(pat.search(text()[start:]))
def send(s,delay=.8):
    try: os.write(master,(s+"\n").encode())
    except OSError: pass
    time.sleep(delay)

server_started=wait(r"Server started",180)
round_started=False
if server_started:
    send('sub "QYZ_R67_CLOUD"',1.0)
    send("gamemode 0",.8)
    send("botcount 0",.8)
    mark=len(text());send("start",1.0)
    round_started=wait(r"Round started\.",150,mark)
    if round_started:
        end=time.time()+190
        while time.time()<end and proc.poll() is None:
            try:
                result=(probe/"RESULT.txt").read_text(encoding="utf-8",errors="replace")
                if "DONE=true" in result: break
            except FileNotFoundError: result=""
            time.sleep(.5)

send("exit",.5);stop=True
try: proc.wait(timeout=8)
except subprocess.TimeoutExpired: proc.kill()
try: os.close(master)
except OSError: pass

clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text())
(evidence/"SERVER.log").write_text(clean,encoding="utf-8",errors="replace")
try: probe_result=(probe/"RESULT.txt").read_text(encoding="utf-8",errors="replace")
except FileNotFoundError: probe_result=""

material=[
    line for line in clean.splitlines()
    if re.search(
        r"Unhandled Exception|Fatal Error|failed to load content|could not load content|"
        r"duplicate identifier|Compilation failed|error CS\d+|MoonSharp.*Exception|"
        r"not found.*prefab|prefab.*not found|missing.*content|Could not find prefab",
        line,re.I
    )
]
dynamic_pass=("PASS=true" in probe_result) and server_started and round_started and not material
report={
    "candidate":"R67-D5-MAINT-TOPOLOGY",
    "home_harbor_file_present":hh.exists(),
    "enabled_packages":packages,
    "server_started":server_started,
    "round_started":round_started,
    "probe_boot":(probe/"boot.txt").exists(),
    "probe_roundstart":(probe/"roundstart.txt").exists(),
    "probe_result":probe_result,
    "material_errors":material[-200:],
    "dynamic_pass":dynamic_pass,
    "note":"Cloud acceptance uses the exact R67 .sub copied from backup/local-artifacts-20261216-0002; no paid DLC bytes are committed or reconstructed.",
    "tail":clean.splitlines()[-350:],
}
(evidence/"DYNAMIC_RESULT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="tail"},ensure_ascii=True,indent=2))
raise SystemExit(0 if dynamic_pass else 2)
