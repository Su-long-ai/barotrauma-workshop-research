#!/usr/bin/env python3
import json, os, pathlib, re, shutil, sys, threading, time
from winpty import PtyProcess
sys.path.insert(0, r"D:\cpod\qyz_renderer")
import qyz_editor, qyz_iterate

GAME=pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
ITER=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")
REV=ITER/"revisions"/"r0009"/"ship.sub"
SOURCE_MOD=pathlib.Path(r"D:\cpod\qyz_renderer\power_probe_mod")
PROBE_MOD=GAME/"LocalMods"/"QYZPowerRuntimeProbe"
VESSEL_MOD=GAME/"LocalMods"/"QYZPowerRuntimeVessel"
CFG=GAME/"config_player.xml"; SETTINGS=GAME/"serversettings.xml"
LUA_SETTINGS=GAME/"Data"/"Mods"/"LuaCsForBarotrauma"/"SettingsData.xml"
LUACS=pathlib.Path(r"C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed\2559634234\filelist.xml")
OUT=ITER/"cuttinglaser_realpath_probe_r0009"
SAVE_DIR=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
SAVE_NAME="qyz-cuttinglaser-realpath-r0009"; SUB_NAME="QYZ OMEGA R0009 CUTTING LASER REALPATH"

OUT.mkdir(parents=True,exist_ok=True)
cfg_bytes=CFG.read_bytes(); settings_bytes=SETTINGS.read_bytes(); lua_bytes=LUA_SETTINGS.read_bytes()
log=[]; lock=threading.Lock(); stop=False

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
    root=qyz_editor._load_root(REV); root.set("name",SUB_NAME); qyz_iterate.assign_stable_checkval(root)
    qyz_editor._write_sub(VESSEL_MOD/"ship.sub",root)
    (VESSEL_MOD/"filelist.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<contentpackage name="QYZ Cutting Laser Probe Vessel" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">\n'
        '  <Submarine file="%ModDir%/ship.sub" />\n'
        '</contentpackage>\n',encoding="utf-8")
    txt=cfg_bytes.decode("utf-8-sig")
    regular=(
        "    <regularpackages>\n"
        "      <package path=\"DLC/Home &amp; Harbor/filelist.xml\" />\n"
        f"      <package path=\"{str(LUACS).replace('&','&amp;').replace(chr(92),'/')}\" />\n"
        "      <package path=\"LocalMods/QYZPowerRuntimeProbe/filelist.xml\" />\n"
        "      <package path=\"LocalMods/QYZPowerRuntimeVessel/filelist.xml\" />\n"
        "    </regularpackages>"
    )
    txt,n=re.subn(r"\s*<regularpackages>.*?</regularpackages>","\n"+regular,txt,count=1,flags=re.S)
    if n!=1: raise RuntimeError("regularpackages block not found")
    CFG.write_text(txt,encoding="utf-8")
    LUA_SETTINGS.write_text('<Configuration>\n  <LuaCsForBarotrauma>\n    <CsRunPolicy Value="Enabled" />\n    <IsCsEnabledForSession Value="True" />\n  </LuaCsForBarotrauma>\n</Configuration>\n',encoding="utf-8")
    st=settings_bytes.decode("utf-8-sig")
    st=re.sub(r'RequireAuthentication="[^"]*"', 'RequireAuthentication="False"', st, count=1, flags=re.I)
    st=re.sub(r'IsPublic="[^"]*"', 'IsPublic="False"', st, count=1, flags=re.I)
    SETTINGS.write_text(st,encoding="utf-8")

def snap():
    with lock: return "".join(log)
def reader(p):
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock: log.append(s)
                (OUT/"server.live.txt").write_text(snap(),encoding="utf-8",errors="replace")
        except Exception: break
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout; pat=re.compile(rx,re.I)
    while time.time()<end and p.isalive():
        if pat.search(snap()[start:]): return True
        time.sleep(.2)
    return bool(pat.search(snap()[start:]))
def send(s,delay=1.0):
    with lock: log.append("\n>>> "+s+"\n")
    p.write(s+"\r\n"); time.sleep(delay)

storage_rx=re.compile(r"\[QYZ POWER\] STORAGE runtimeId=(\d+) ident=([^\s]+) pos=([^\s]+) charge=([0-9.]+) cap=([0-9.]+).*?curr=([-0-9.]+) voltage=([-0-9.]+)",re.I)
weapon_rx=re.compile(r"\[QYZ POWER\] WEAPON index=(\d+) runtimeId=(\d+) ident=([^\s]+) pos=([^\s]+) voltage=([-0-9.]+) relative=([-0-9.]+) curr=([-0-9.]+)",re.I)
def clean(s): return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s)
def parse_storage(seg):
    out={}
    for m in storage_rx.finditer(clean(seg)):
        rid,ident,pos,charge,cap,curr,volt=m.groups()
        out[int(rid)]={"ident":ident,"pos":pos,"charge":float(charge),"cap":float(cap),"curr":float(curr),"voltage":float(volt)}
    return out
def parse_weapon(seg,index=9):
    rows=[]
    for m in weapon_rx.finditer(clean(seg)):
        idx,rid,ident,pos,v,rv,curr=m.groups()
        if int(idx)==index:
            rows.append({"index":int(idx),"runtime_id":int(rid),"ident":ident,"pos":pos,"voltage":float(v),"relative":float(rv),"curr":float(curr)})
    return rows[-1] if rows else None

result={"source":str(REV),"sub":SUB_NAME,"save":SAVE_NAME}
p=None
try:
    setup(); cleanup_saves()
    p=PtyProcess.spawn(str(GAME/"DedicatedServer.exe"),cwd=str(GAME),dimensions=(240,100))
    threading.Thread(target=reader,args=(p,),daemon=True).start()
    result["server_started"]=wait_for(r"Server started",180)
    result["probe_ready"]=wait_for(r"\[QYZ POWER\] READY",180)
    if not result["server_started"]: raise RuntimeError("server did not start")
    send(f'sub "{SUB_NAME}"',1.5); result["selection_confirmed"]=wait_for(r"Selected sub:\s*"+re.escape(SUB_NAME),15)
    send("gamemode campaign",1.0)
    if wait_for(r"Do you want to start a new campaign",12): send("y",.5)
    if wait_for(r"Enter a save name",12): send(SAVE_NAME,1.0)
    result["round_started"]=wait_for(r"Round started\.",150)
    if not result["round_started"]: raise RuntimeError("round did not start")
    time.sleep(5)

    mark=len(snap()); send("qyzpowerstatus",0.8); result["pre_power_seen"]=wait_for(r"\[QYZ POWER\] STATUS_END",10,mark)
    pre_store=parse_storage(snap()[mark:])
    mark=len(snap()); send("qyzweaponlist",0.8); result["pre_weapon_seen"]=wait_for(r"\[QYZ POWER\] WEAPON_LIST_END",10,mark)
    result["pre_weapon"]=parse_weapon(snap()[mark:])
    mark=len(snap()); send("qyzweapondebug 9",0.5); result["pre_debug_seen"]=wait_for(r"\[QYZ POWER\] WEAPON_DEBUG_END",10,mark); result["pre_debug"]=clean(snap()[mark:])

    mark=len(snap()); send("qyzweaponfire 9 8.0 270",0.5); result["fire_seen"]=wait_for(r"\[QYZ POWER\] WEAPON_FIRE index=9\b",5,mark)
    time.sleep(3.0)

    mark=len(snap()); send("qyzweaponlist",0.5); result["mid_weapon_seen"]=wait_for(r"\[QYZ POWER\] WEAPON_LIST_END",10,mark)
    result["mid_weapon"]=parse_weapon(snap()[mark:])
    mark=len(snap()); send("qyzweapondebug 9",0.5); result["mid_debug_seen"]=wait_for(r"\[QYZ POWER\] WEAPON_DEBUG_END",10,mark); result["mid_debug"]=clean(snap()[mark:])
    mark=len(snap()); send("qyzpowerstatus",0.5); result["mid_power_seen"]=wait_for(r"\[QYZ POWER\] STATUS_END",10,mark)
    mid_store=parse_storage(snap()[mark:])

    time.sleep(5.0)
    mark=len(snap()); send("qyzweaponlist",0.5); result["post_weapon_seen"]=wait_for(r"\[QYZ POWER\] WEAPON_LIST_END",10,mark)
    result["post_weapon"]=parse_weapon(snap()[mark:])
    mark=len(snap()); send("qyzweapondebug 9",0.5); result["post_debug_seen"]=wait_for(r"\[QYZ POWER\] WEAPON_DEBUG_END",10,mark); result["post_debug"]=clean(snap()[mark:])
    mark=len(snap()); send("qyzpowerstatus",0.5); result["post_power_seen"]=wait_for(r"\[QYZ POWER\] STATUS_END",10,mark)
    post_store=parse_storage(snap()[mark:])

    # The cutting laser is saved-ID 1608 wired to saved supercap 1465, which maps to runtime 1449 in this round.
    cap_id=1449
    result["cap_runtime_id"]=cap_id
    result["cap_pre"]=pre_store.get(cap_id)
    result["cap_mid"]=mid_store.get(cap_id)
    result["cap_post"]=post_store.get(cap_id)
    if result["cap_pre"] and result["cap_mid"]:
        result["cap_delta_mid"]=result["cap_mid"]["charge"]-result["cap_pre"]["charge"]
    if result["cap_pre"] and result["cap_post"]:
        result["cap_delta_post"]=result["cap_post"]["charge"]-result["cap_pre"]["charge"]

    send("exit",1.0)
    result["pass"]=bool(
        result["server_started"] and result["probe_ready"] and result["selection_confirmed"] and result["round_started"] and
        result["fire_seen"] and result["mid_weapon"] and result["cap_pre"] and result["cap_mid"] and
        (result.get("cap_delta_mid",0) < -1e-4 or result["mid_weapon"].get("curr",0) > 0 or result["mid_weapon"].get("voltage",0) > 0.1)
    )
except Exception as e:
    result["runner_error"]=repr(e); result["pass"]=False
finally:
    stop=True
    try:
        if p is not None and p.isalive(): p.terminate(force=True)
    except Exception: pass
    textlog=snap(); (OUT/"server.txt").write_text(textlog,encoding="utf-8",errors="replace")
    cl=clean(textlog)
    result["hard_errors"]=[x for x in cl.splitlines() if re.search(r"Unhandled Exception|Fatal Error|Compilation failed|error CS\d+|Failed to load the submarine|submarine file might be corrupted",x,re.I)][-100:]
    if result["hard_errors"]: result["pass"]=False
    (OUT/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    try: CFG.write_bytes(cfg_bytes)
    except Exception as e: result["config_restore_error"]=repr(e)
    try: SETTINGS.write_bytes(settings_bytes)
    except Exception as e: result["settings_restore_error"]=repr(e)
    try: LUA_SETTINGS.write_bytes(lua_bytes)
    except Exception as e: result["lua_restore_error"]=repr(e)
    for d in (PROBE_MOD,VESSEL_MOD):
        try:
            if d.exists(): shutil.rmtree(d)
        except Exception: pass
    cleanup_saves()
    print(json.dumps(result,ensure_ascii=True,indent=2))
sys.exit(0 if result.get("pass") else 2)
