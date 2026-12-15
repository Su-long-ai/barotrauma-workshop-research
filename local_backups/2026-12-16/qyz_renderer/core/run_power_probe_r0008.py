#!/usr/bin/env python3
import json, os, pathlib, re, shutil, sys, threading, time
from winpty import PtyProcess
sys.path.insert(0, r"D:\cpod\qyz_renderer")
import qyz_editor, qyz_iterate

GAME=pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
ITER=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")
REV=pathlib.Path(os.environ.get("QYZ_POWER_SOURCE", str(ITER/"revisions"/"r0008"/"ship.sub")))
SOURCE_MOD=pathlib.Path(r"D:\cpod\qyz_renderer\power_probe_mod")
PROBE_MOD=GAME/"LocalMods"/"QYZPowerRuntimeProbe"
VESSEL_MOD=GAME/"LocalMods"/"QYZPowerRuntimeVessel"
CFG=GAME/"config_player.xml"
SETTINGS=GAME/"serversettings.xml"
LUA_SETTINGS=GAME/"Data"/"Mods"/"LuaCsForBarotrauma"/"SettingsData.xml"
LUACS=pathlib.Path(r"C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed\2559634234\filelist.xml")
OUT=pathlib.Path(os.environ.get("QYZ_POWER_OUT", str(ITER/"power_probe_r0008_baseline")))
SAVE_DIR=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
SAVE_NAME=os.environ.get("QYZ_POWER_SAVE", "qyz-power-r0008-baseline")
SUB_NAME=os.environ.get("QYZ_POWER_SUB", "QYZ OMEGA R0008 POWER BASELINE")

OUT.mkdir(parents=True,exist_ok=True)
cfg_bytes=CFG.read_bytes()
settings_bytes=SETTINGS.read_bytes()
lua_bytes=LUA_SETTINGS.read_bytes()
log=[];lock=threading.Lock();stop=False

def cleanup_saves():
    for p in SAVE_DIR.glob(SAVE_NAME+"*"):
        try:
            if p.is_file(): p.unlink()
        except Exception: pass

def setup():
    for d in (PROBE_MOD,VESSEL_MOD):
        if d.exists(): shutil.rmtree(d)
    shutil.copytree(SOURCE_MOD,PROBE_MOD)
    VESSEL_MOD.mkdir(parents=True)
    root=qyz_editor._load_root(REV)
    root.set("name",SUB_NAME)
    qyz_iterate.assign_stable_checkval(root)
    qyz_editor._write_sub(VESSEL_MOD/"ship.sub",root)
    (VESSEL_MOD/"filelist.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<contentpackage name="QYZ Power Runtime Vessel" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">\n'
        '  <Submarine file="%ModDir%/ship.sub" />\n'
        '</contentpackage>\n',encoding="utf-8")

    txt=cfg_bytes.decode("utf-8-sig")
    regular=(
        "    <regularpackages>\n"
        "      <!--Home & Harbor Expansion-->\n"
        "      <package path=\"DLC/Home &amp; Harbor/filelist.xml\" />\n"
        "      <!--LuaCsForBarotrauma-->\n"
        f"      <package path=\"{str(LUACS).replace('&','&amp;').replace(chr(92),'/')}\" />\n"
        "      <!--QYZ Power Runtime Probe-->\n"
        "      <package path=\"LocalMods/QYZPowerRuntimeProbe/filelist.xml\" />\n"
        "      <!--QYZ Power Runtime Vessel-->\n"
        "      <package path=\"LocalMods/QYZPowerRuntimeVessel/filelist.xml\" />\n"
        "    </regularpackages>"
    )
    txt,n=re.subn(r"\s*<regularpackages>.*?</regularpackages>","\n"+regular,txt,count=1,flags=re.S)
    if n!=1: raise RuntimeError("regularpackages block not found")
    CFG.write_text(txt,encoding="utf-8")

    # Keep C# explicitly enabled for this isolated test.
    LUA_SETTINGS.write_text(
        '<Configuration>\n  <LuaCsForBarotrauma>\n'
        '    <CsRunPolicy Value="Enabled" />\n'
        '    <IsCsEnabledForSession Value="True" />\n'
        '  </LuaCsForBarotrauma>\n</Configuration>\n',encoding="utf-8")

    st=settings_bytes.decode("utf-8-sig")
    st=re.sub(r'RequireAuthentication="[^"]*"', 'RequireAuthentication="False"', st, count=1, flags=re.I)
    st=re.sub(r'IsPublic="[^"]*"', 'IsPublic="False"', st, count=1, flags=re.I)
    SETTINGS.write_text(st,encoding="utf-8")

def snap():
    with lock:return "".join(log)
def reader(p):
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock:log.append(s)
                (OUT/"server.live.txt").write_text(snap(),encoding="utf-8",errors="replace")
        except Exception: break
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout; pat=re.compile(rx,re.I)
    while time.time()<end and p.isalive():
        if pat.search(snap()[start:]): return True
        time.sleep(.2)
    return bool(pat.search(snap()[start:]))
def send(s,delay=1.0):
    with lock:log.append("\n>>> "+s+"\n")
    p.write(s+"\r\n"); time.sleep(delay)

result={"source":str(REV),"sub":SUB_NAME,"save":SAVE_NAME}
p=None
try:
    setup(); cleanup_saves()
    p=PtyProcess.spawn(str(GAME/"DedicatedServer.exe"),cwd=str(GAME),dimensions=(240,100))
    threading.Thread(target=reader,args=(p,),daemon=True).start()
    result["server_started"]=wait_for(r"Server started",180)
    result["probe_ready"]=wait_for(r"\[QYZ POWER\] READY",180)
    if not result["server_started"]:
        raise RuntimeError("server did not start")
    send(f'sub "{SUB_NAME}"',1.5)
    result["selection_confirmed"]=wait_for(r"Selected sub:\s*"+re.escape(SUB_NAME),15)
    send("gamemode campaign",1.0)
    if wait_for(r"Do you want to start a new campaign",12): send("y",.5)
    if wait_for(r"Enter a save name",12): send(SAVE_NAME,1.0)
    result["round_started"]=wait_for(r"Round started\.",150)
    if not result["round_started"]: raise RuntimeError("round did not start")
    time.sleep(5)
    m=snap().__len__(); send("qyzpowerstatus",1.0); send("qyzvitalstatus",1.0); time.sleep(2)
    result["idle_status_seen"]=wait_for(r"\[QYZ POWER\] STATUS_END",10,m)
    result["idle_vital_seen"]=wait_for(r"\[QYZ POWER\] VITAL_END",10,m)

    # Actively trigger all automatic damage-control small pumps once so a
    # zero-voltage idle reading cannot hide a disconnected power branch.
    m=snap().__len__(); send("qyzbilgeforce 1",2.0); send("qyzvitalstatus",1.0)
    result["bilge_command_seen"]=wait_for(r"\[QYZ POWER\] BILGE_END",10,m)
    result["bilge_vital_seen"]=wait_for(r"\[QYZ POWER\] VITAL_END",10,m)
    result["bilge_all_powered"]=wait_for(r"\[QYZ POWER\] VITAL_SUMMARY small_total=([1-9]\d*) active_small=\1 powered_small=\1",10,m)
    send("qyzbilgeforce 0",1.0)

    m=snap().__len__()
    # The test plugin now holds the requested force in an Engine.Update prefix,
    # so one command is enough to sustain a real steady-state propulsion load.
    send("qyzpowerforce 100",8.0)
    send("qyzpowerstatus",0.5)
    send("qyzvitalstatus",0.5)
    result["full_status_seen"]=wait_for(r"\[QYZ POWER\] STATUS_END",10,m)
    result["full_vital_seen"]=wait_for(r"\[QYZ POWER\] VITAL_END",10,m)
    time.sleep(2)
    send("qyzpowerforce 0",1.0)
    send("exit",1.0)
    result["pass"]=bool(result["server_started"] and result["probe_ready"] and result["selection_confirmed"] and result["round_started"] and result["idle_status_seen"] and result["idle_vital_seen"] and result["bilge_command_seen"] and result["bilge_vital_seen"] and result["bilge_all_powered"] and result["full_status_seen"] and result["full_vital_seen"])
except Exception as e:
    result["runner_error"]=repr(e); result["pass"]=False
finally:
    stop=True
    try:
        if p is not None and p.isalive(): p.terminate(force=True)
    except Exception: pass
    text=snap()
    (OUT/"server.txt").write_text(text,encoding="utf-8",errors="replace")
    clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text)
    power=[x for x in clean.splitlines() if "[QYZ POWER]" in x]
    result["power_lines"]=power[-300:]
    result["hard_errors"]=[x for x in clean.splitlines() if re.search(r"Unhandled Exception|Fatal Error|Compilation failed|error CS\d+|Failed to load the submarine|submarine file might be corrupted",x,re.I)][-100:]
    if result["hard_errors"]: result["pass"]=False
    (OUT/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    try:CFG.write_bytes(cfg_bytes)
    except Exception as e:result["config_restore_error"]=repr(e)
    try:SETTINGS.write_bytes(settings_bytes)
    except Exception as e:result["settings_restore_error"]=repr(e)
    try:LUA_SETTINGS.write_bytes(lua_bytes)
    except Exception as e:result["lua_restore_error"]=repr(e)
    for d in (PROBE_MOD,VESSEL_MOD):
        try:
            if d.exists(): shutil.rmtree(d)
        except Exception: pass
    cleanup_saves()
    print(json.dumps(result,ensure_ascii=True,indent=2))
sys.exit(0 if result.get("pass") else 2)
