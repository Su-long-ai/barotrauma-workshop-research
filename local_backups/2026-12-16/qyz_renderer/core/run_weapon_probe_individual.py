#!/usr/bin/env python3
import json, os, pathlib, re, shutil, sys, threading, time
from winpty import PtyProcess
sys.path.insert(0, r"D:\cpod\qyz_renderer")
import qyz_editor, qyz_iterate

GAME=pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
ITER=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")
REV=pathlib.Path(os.environ.get("QYZ_WEAPON_SOURCE", str(ITER/"revisions"/"r0009"/"ship.sub")))
SOURCE_MOD=pathlib.Path(r"D:\cpod\qyz_renderer\power_probe_mod")
PROBE_MOD=GAME/"LocalMods"/"QYZPowerRuntimeProbe"
VESSEL_MOD=GAME/"LocalMods"/"QYZPowerRuntimeVessel"
CFG=GAME/"config_player.xml"
SETTINGS=GAME/"serversettings.xml"
LUA_SETTINGS=GAME/"Data"/"Mods"/"LuaCsForBarotrauma"/"SettingsData.xml"
LUACS=pathlib.Path(r"C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed\2559634234\filelist.xml")
OUT=pathlib.Path(os.environ.get("QYZ_WEAPON_OUT", str(ITER/"weapon_probe_r0009")))
SAVE_DIR=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
SAVE_NAME=os.environ.get("QYZ_WEAPON_SAVE","qyz-weapon-r0009")
SUB_NAME=os.environ.get("QYZ_WEAPON_SUB","QYZ OMEGA R0009 WEAPON")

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
        '<contentpackage name="QYZ Weapon Runtime Vessel" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">\n'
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
        if pat.search(snap()[start:]):return True
        time.sleep(.2)
    return bool(pat.search(snap()[start:]))
def send(s,delay=1.0):
    with lock:log.append("\n>>> "+s+"\n")
    p.write(s+"\r\n"); time.sleep(delay)

storage_rx=re.compile(
    r"\[QYZ POWER\] STORAGE runtimeId=(\d+) ident=([^\s]+) pos=([^\s]+) "
    r"charge=([0-9.]+) cap=([0-9.]+).*?recharge=([0-9.]+)",re.I)
def parse_storage(segment):
    out={}
    clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",segment)
    for m in storage_rx.finditer(clean):
        rid,ident,pos,charge,cap,recharge=m.groups()
        out[rid]={"ident":ident,"pos":pos,"charge":float(charge),"cap":float(cap),"recharge":float(recharge)}
    return out

result={"source":str(REV),"sub":SUB_NAME,"save":SAVE_NAME}
p=None
try:
    setup();cleanup_saves()
    p=PtyProcess.spawn(str(GAME/"DedicatedServer.exe"),cwd=str(GAME),dimensions=(240,100))
    threading.Thread(target=reader,args=(p,),daemon=True).start()
    result["server_started"]=wait_for(r"Server started",180)
    result["probe_ready"]=wait_for(r"\[QYZ POWER\] READY",180)
    if not result["server_started"]:raise RuntimeError("server did not start")
    send(f'sub "{SUB_NAME}"',1.5)
    result["selection_confirmed"]=wait_for(r"Selected sub:\s*"+re.escape(SUB_NAME),15)
    send("gamemode campaign",1.0)
    if wait_for(r"Do you want to start a new campaign",12):send("y",.5)
    if wait_for(r"Enter a save name",12):send(SAVE_NAME,1.0)
    result["round_started"]=wait_for(r"Round started\.",150)
    if not result["round_started"]:raise RuntimeError("round did not start")
    time.sleep(6)

    mark=len(snap()); send("qyzweaponlist",1.0)
    result["weapon_list_seen"]=wait_for(r"\[QYZ POWER\] WEAPON_LIST_END",10,mark)
    seg=snap()[mark:]
    clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",seg)
    mm=re.search(r"\[QYZ POWER\] WEAPON_LIST_BEGIN count=(\d+)",clean)
    count=int(mm.group(1)) if mm else 0
    result["weapon_count"]=count
    result["weapon_rows"]=[
        {"index":int(a),"runtime_id":int(b),"ident":c,"pos":d}
        for a,b,c,d in re.findall(r"\[QYZ POWER\] WEAPON index=(\d+) runtimeId=(\d+) ident=([^\s]+) pos=([^\s]+)",clean)
    ]

    # Attribute every added bank turret individually. Stable weapon-list indices
    # 1..12 are the twelve added bank turrets; 0,13,14 are inherited weapons.
    row_by_index={x["index"]:x for x in result["weapon_rows"]}
    per_weapon=[]
    for i in range(1,13):
        mark_pre=len(snap()); send("qyzpowerstatus",0.8)
        pre_seen=wait_for(r"\[QYZ POWER\] STATUS_END",10,mark_pre)
        pre=parse_storage(snap()[mark_pre:])
        pre_large={rid:x for rid,x in pre.items() if x["ident"].lower()=="descendantsupercapacitor" and x["cap"]>=4999}

        mark_fire=len(snap()); send(f"qyzweaponfire {i}",3.2)
        fire_seen=wait_for(rf"\[QYZ POWER\] WEAPON_FIRE index={i}\b",5,mark_fire)

        mark_post=len(snap()); send("qyzpowerstatus",0.8)
        post_seen=wait_for(r"\[QYZ POWER\] STATUS_END",10,mark_post)
        post=parse_storage(snap()[mark_post:])

        cap_deltas=[]
        for rid,a in pre_large.items():
            b=post.get(rid)
            if b is None: continue
            cap_deltas.append({
                "runtime_id":int(rid),"pos":a["pos"],"before":a["charge"],"after":b["charge"],
                "delta":b["charge"]-a["charge"]
            })
        discharged=[x for x in cap_deltas if x["delta"] < -1e-4]
        row=row_by_index.get(i,{})
        per_weapon.append({
            "index":i,"runtime_id":row.get("runtime_id"),"ident":row.get("ident"),"pos":row.get("pos"),
            "pre_status_seen":pre_seen,"fire_seen":fire_seen,"post_status_seen":post_seen,
            "discharged_caps":discharged,"all_cap_deltas":cap_deltas,
            "pass":bool(pre_seen and fire_seen and post_seen and len(discharged)==1)
        })

    result["per_weapon"]=per_weapon
    result["added_weapon_count"]=len(per_weapon)
    result["added_weapons_passed"]=sum(1 for x in per_weapon if x["pass"])
    result["failed_added_weapons"]=[x for x in per_weapon if not x["pass"]]

    send("exit",1.0)
    result["pass"]=bool(
        result["server_started"] and result["probe_ready"] and result["selection_confirmed"] and
        result["round_started"] and result["weapon_list_seen"] and count==15 and
        result["added_weapon_count"]==12 and result["added_weapons_passed"]==12
    )
except Exception as e:
    result["runner_error"]=repr(e);result["pass"]=False
finally:
    stop=True
    try:
        if p is not None and p.isalive():p.terminate(force=True)
    except Exception:pass
    textlog=snap()
    (OUT/"server.txt").write_text(textlog,encoding="utf-8",errors="replace")
    clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",textlog)
    result["hard_errors"]=[x for x in clean.splitlines() if re.search(r"Unhandled Exception|Fatal Error|Compilation failed|error CS\d+|Failed to load the submarine|submarine file might be corrupted",x,re.I)][-100:]
    if result["hard_errors"]:result["pass"]=False
    (OUT/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    try:CFG.write_bytes(cfg_bytes)
    except Exception as e:result["config_restore_error"]=repr(e)
    try:SETTINGS.write_bytes(settings_bytes)
    except Exception as e:result["settings_restore_error"]=repr(e)
    try:LUA_SETTINGS.write_bytes(lua_bytes)
    except Exception as e:result["lua_restore_error"]=repr(e)
    for d in (PROBE_MOD,VESSEL_MOD):
        try:
            if d.exists():shutil.rmtree(d)
        except Exception:pass
    cleanup_saves()
    print(json.dumps(result,ensure_ascii=True,indent=2))
sys.exit(0 if result.get("pass") else 2)
