#!/usr/bin/env python3
import json, pathlib, re, shutil, sys, threading, time, os
from winpty import PtyProcess
sys.path.insert(0,r"D:\cpod\qyz_renderer")
import qyz_editor,qyz_iterate

GAME=pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
ITER=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")
REV=ITER/"revisions"/"r0009"/"ship.sub"
SRC=pathlib.Path(r"D:\cpod\qyz_renderer\power_probe_mod")
PROBE=GAME/"LocalMods"/"QYZPowerRuntimeProbe"; VESSEL=GAME/"LocalMods"/"QYZFailoverVessel"
CFG=GAME/"config_player.xml"; SETTINGS=GAME/"serversettings.xml"; LUA=GAME/"Data"/"Mods"/"LuaCsForBarotrauma"/"SettingsData.xml"
LUACS=pathlib.Path(r"C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed\2559634234\filelist.xml")
OUT=ITER/"reactor_failover_r0009"; OUT.mkdir(exist_ok=True)
SAVE_DIR=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
SAVE="qyz-r0009-failover"; SUB="QYZ OMEGA R0009 FAILOVER"
cfg0=CFG.read_bytes(); set0=SETTINGS.read_bytes(); lua0=LUA.read_bytes()
buf=[]; lock=threading.Lock(); stop=False; p=None

def cleanup():
    for x in SAVE_DIR.glob(SAVE+"*"):
        try:
            if x.is_file(): x.unlink()
        except: pass
def setup():
    for d in (PROBE,VESSEL):
        if d.exists(): shutil.rmtree(d)
    shutil.copytree(SRC,PROBE); VESSEL.mkdir(parents=True)
    root=qyz_editor._load_root(REV); root.set("name",SUB); qyz_iterate.assign_stable_checkval(root)
    qyz_editor._write_sub(VESSEL/"ship.sub",root)
    (VESSEL/"filelist.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<contentpackage name="QYZ Failover Vessel" corepackage="false" modversion="1.0" gameversion="1.15.38.1">\n<Submarine file="%ModDir%/ship.sub" />\n</contentpackage>\n',encoding="utf-8")
    txt=cfg0.decode("utf-8-sig")
    reg="    <regularpackages>\n      <package path=\"DLC/Home &amp; Harbor/filelist.xml\" />\n      <package path=\""+str(LUACS).replace("\\","/").replace("&","&amp;")+"\" />\n      <package path=\"LocalMods/QYZPowerRuntimeProbe/filelist.xml\" />\n      <package path=\"LocalMods/QYZFailoverVessel/filelist.xml\" />\n    </regularpackages>"
    txt,n=re.subn(r"\s*<regularpackages>.*?</regularpackages>","\n"+reg,txt,count=1,flags=re.S)
    if n!=1: raise RuntimeError("regularpackages not found")
    CFG.write_text(txt,encoding="utf-8")
    LUA.write_text('<Configuration>\n  <LuaCsForBarotrauma>\n    <CsRunPolicy Value="Enabled" />\n    <IsCsEnabledForSession Value="True" />\n  </LuaCsForBarotrauma>\n</Configuration>\n',encoding="utf-8")
    st=set0.decode("utf-8-sig")
    st=re.sub(r'RequireAuthentication="[^"]*"', 'RequireAuthentication="False"', st,count=1,flags=re.I)
    st=re.sub(r'IsPublic="[^"]*"', 'IsPublic="False"', st,count=1,flags=re.I)
    SETTINGS.write_text(st,encoding="utf-8")
def snap():
    with lock:return "".join(buf)
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock:buf.append(s)
                (OUT/"server.live.txt").write_text(snap(),encoding="utf-8",errors="replace")
        except: break
def wait(rx,t=60,start=0):
    pat=re.compile(rx,re.I); end=time.time()+t
    while time.time()<end and p.isalive():
        if pat.search(snap()[start:]): return True
        time.sleep(.2)
    return bool(pat.search(snap()[start:]))
def send(s,d=.7):
    with lock:buf.append("\n>>> "+s+"\n")
    p.write(s+"\r\n"); time.sleep(d)
def clean(s):return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s)
def sample(name):
    m=len(snap()); send("qyzpowerstatus",.5); a=wait(r"\[QYZ POWER\] STATUS_END",10,m)
    m2=len(snap()); send("qyzvitalstatus",.5); b=wait(r"\[QYZ POWER\] VITAL_END",10,m2)
    seg=clean(snap()[m:])
    eng=[]
    for x in re.findall(r"\[QYZ POWER\] ENGINE runtimeId=(\d+) ident=([^\s]+).*?voltage=([0-9.]+) relative=([0-9.]+) curr=([0-9.]+) force=([-0-9.]+)",seg):
        eng.append({"runtime_id":int(x[0]),"ident":x[1],"voltage":float(x[2]),"relative":float(x[3]),"curr":float(x[4]),"force":float(x[5])})
    reactors=[]
    for x in re.findall(r"\[QYZ POWER\] REACTOR runtimeId=(\d+) ident=([^\s]+).*?voltage=([0-9.]+) curr=([-0-9.]+) max=([0-9.]+)",seg):
        reactors.append({"runtime_id":int(x[0]),"ident":x[1],"voltage":float(x[2]),"curr":float(x[3]),"max":float(x[4])})
    vital=[]
    for ln in seg.splitlines():
        if "[QYZ POWER] VITAL kind=" in ln: vital.append(ln.strip())
    oxy=[]
    pumps=[]
    for ln in vital:
        m=re.search(r"kind=(\w+).*?ident=([^\s]+).*?voltage=([0-9.]+) relative=([0-9.]+).*?minV=([0-9.]+)",ln)
        if not m:continue
        row={"kind":m.group(1),"ident":m.group(2),"voltage":float(m.group(3)),"relative":float(m.group(4)),"minV":float(m.group(5))}
        if row["kind"]=="OXYGEN":oxy.append(row)
        elif row["kind"]=="PUMP":pumps.append(row)
    out={"power_seen":a,"vital_seen":b,"engines":eng,"reactors":reactors,"oxygen":oxy,
         "oxygen_powered":sum(1 for z in oxy if z["relative"]>=1.0),
         "pumps_powered":sum(1 for z in pumps if z["relative"]>=1.0),"pumps_total":len(pumps)}
    result["phases"][name]=out

result={"source":str(REV),"phases":{}}
try:
    setup();cleanup()
    p=PtyProcess.spawn(str(GAME/"DedicatedServer.exe"),cwd=str(GAME),dimensions=(240,100))
    threading.Thread(target=reader,daemon=True).start()
    result["server_started"]=wait(r"Server started",180); result["probe_ready"]=wait(r"\[QYZ POWER\] READY",180)
    if not result["server_started"]:raise RuntimeError("server start failed")
    send(f'sub "{SUB}"',1.2); result["selected"]=wait(r"Selected sub:\s*"+re.escape(SUB),15)
    send("gamemode campaign",1)
    if wait(r"Do you want to start a new campaign",12):send("y",.4)
    if wait(r"Enter a save name",12):send(SAVE,.7)
    result["round_started"]=wait(r"Round started\.",150)
    if not result["round_started"]:raise RuntimeError("round start failed")
    time.sleep(5); send("qyzpowerforce 100",.5); time.sleep(12); sample("baseline_full")

    m=len(snap());send("qyzreactorstate 0 reactor1",.5);result["main_off_ack"]=wait(r"REACTOR_STATE .*ident=reactor1.*on=0",5,m)
    time.sleep(12);sample("main_reactor_off")
    send("qyzreactorstate 1 reactor1",.5);time.sleep(12);sample("main_recovered")

    m=len(snap());send("qyzreactorstate 0 singularityreactor",.5);result["singularity_off_ack"]=wait(r"REACTOR_STATE .*ident=singularityreactor.*on=0",5,m)
    time.sleep(12);sample("singularity_reactor_off")
    send("qyzreactorstate 1 singularityreactor",.5);time.sleep(8)
    send("qyzpowerforce 0",.3);send("exit",.5)
    result["pass"]=bool(result.get("probe_ready") and result.get("selected") and result.get("round_started") and result.get("main_off_ack") and result.get("singularity_off_ack") and all(v["power_seen"] and v["vital_seen"] for v in result["phases"].values()))
except Exception as e:
    result["runner_error"]=repr(e);result["pass"]=False
finally:
    stop=True
    try:
        if p is not None and p.isalive():p.terminate(force=True)
    except:pass
    txt=snap();(OUT/"server.txt").write_text(txt,encoding="utf-8",errors="replace")
    c=clean(txt);result["hard_errors"]=[x for x in c.splitlines() if re.search(r"Unhandled Exception|Fatal Error|Compilation failed|error CS\d+|Failed to load the submarine|submarine file might be corrupted",x,re.I)][-50:]
    if result["hard_errors"]:result["pass"]=False
    (OUT/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    try:CFG.write_bytes(cfg0)
    except Exception as e:result["config_restore_error"]=repr(e)
    try:SETTINGS.write_bytes(set0)
    except Exception as e:result["settings_restore_error"]=repr(e)
    try:LUA.write_bytes(lua0)
    except Exception as e:result["lua_restore_error"]=repr(e)
    for d in (PROBE,VESSEL):
        try:
            if d.exists():shutil.rmtree(d)
        except:pass
    cleanup()
    print(json.dumps(result,ensure_ascii=True,indent=2))
sys.exit(0 if result.get("pass") else 2)
