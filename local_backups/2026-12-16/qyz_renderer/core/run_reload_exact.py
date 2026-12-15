#!/usr/bin/env python3
import json, os, pathlib, re, shutil, sys, threading, time
from winpty import PtyProcess
sys.path.insert(0, r"D:\cpod\qyz_renderer")
import qyz_editor, qyz_iterate

GAME=pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
ITER=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")
REV=pathlib.Path(os.environ.get("QYZ_RELOAD_SOURCE", str(ITER/"revisions"/"r0010"/"ship.sub")))
OUT=pathlib.Path(os.environ.get("QYZ_RELOAD_OUT", str(ITER/"runtime_reload_r0010")))
MOD=GAME/"LocalMods"/"QYZReloadExactVessel"
CFG=GAME/"config_player.xml"; SETTINGS=GAME/"serversettings.xml"
SAVE_DIR=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
SAVE_NAME=os.environ.get("QYZ_RELOAD_SAVE","qyz-r0010-reload-exact")
SUB_NAME=os.environ.get("QYZ_RELOAD_SUB","QYZ OMEGA R0010 RELOAD EXACT")
OUT.mkdir(parents=True,exist_ok=True)
cfg0=CFG.read_bytes(); settings0=SETTINGS.read_bytes()

def cleanup_saves():
    rows=[]
    for p in SAVE_DIR.glob(SAVE_NAME+"*"):
        if p.is_file():
            rows.append(str(p))
            try:p.unlink()
            except Exception:pass
    return rows

def setup():
    if MOD.exists(): shutil.rmtree(MOD)
    MOD.mkdir(parents=True)
    root=qyz_editor._load_root(REV)
    root.set("name",SUB_NAME)
    qyz_iterate.assign_stable_checkval(root)
    qyz_editor._write_sub(MOD/"ship.sub",root)
    (MOD/"filelist.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<contentpackage name="QYZ Reload Exact Vessel" corepackage="false" modversion="1.0" gameversion="1.15.38.1">\n'
        '  <Submarine file="%ModDir%/ship.sub" />\n'
        '</contentpackage>\n',encoding="utf-8")
    txt=cfg0.decode("utf-8-sig")
    regular=(
        "    <regularpackages>\n"
        "      <package path=\"DLC/Home &amp; Harbor/filelist.xml\" />\n"
        "      <package path=\"LocalMods/QYZReloadExactVessel/filelist.xml\" />\n"
        "    </regularpackages>"
    )
    txt,n=re.subn(r"\s*<regularpackages>.*?</regularpackages>","\n"+regular,txt,count=1,flags=re.S)
    if n!=1: raise RuntimeError("regularpackages block not found")
    CFG.write_text(txt,encoding="utf-8")
    st=settings0.decode("utf-8-sig")
    st=re.sub(r'RequireAuthentication="[^"]*"', 'RequireAuthentication="False"', st,count=1,flags=re.I)
    st=re.sub(r'IsPublic="[^"]*"', 'IsPublic="False"', st,count=1,flags=re.I)
    SETTINGS.write_text(st,encoding="utf-8")

def run_phase(name, drive):
    log=[];lock=threading.Lock();stop=False
    p=PtyProcess.spawn(str(GAME/"DedicatedServer.exe"),cwd=str(GAME),dimensions=(240,100))
    def snap():
        with lock:return "".join(log)
    def reader():
        while not stop and p.isalive():
            try:
                s=p.read(8192)
                if s:
                    with lock:log.append(s)
                    (OUT/f"{name}.live.txt").write_text(snap(),encoding="utf-8",errors="replace")
            except Exception:break
    threading.Thread(target=reader,daemon=True).start()
    def wait_for(rx,timeout=60,start=0):
        pat=re.compile(rx,re.I);end=time.time()+timeout
        while time.time()<end and p.isalive():
            if pat.search(snap()[start:]):return True
            time.sleep(.2)
        return bool(pat.search(snap()[start:]))
    def send(s,d=.7):
        with lock:log.append("\n>>> "+s+"\n")
        if p.isalive():p.write(s+"\r\n")
        time.sleep(d)
    out={"server_started":wait_for(r"Server started",180)}
    try:
        drive(out,snap,wait_for,send)
    finally:
        try:send("exit",.5)
        except Exception:pass
        nonlocal_stop={"v":False}
        stop=True
        try:
            if p.isalive():p.terminate(force=True)
        except Exception:pass
        text=snap()
        (OUT/f"{name}.txt").write_text(text,encoding="utf-8",errors="replace")
        clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text)
        out["hard_errors"]=[x for x in clean.splitlines() if re.search(
            r"Unhandled Exception|Fatal Error|crash report|InvalidOperationException|Failed to load the submarine|submarine file might be corrupted|Failed to load the campaign",
            x,re.I)][-100:]
    return out

result={"source":str(REV),"sub":SUB_NAME,"save":SAVE_NAME}
try:
    result["removed_stale_saves"]=cleanup_saves()
    setup()
    def create_phase(out,snap,wait_for,send):
        if not out["server_started"]:return
        send(f'sub "{SUB_NAME}"',1.2)
        out["selection_confirmed"]=wait_for(r"Selected sub:\s*"+re.escape(SUB_NAME),15)
        send("gamemode campaign",1.0)
        if wait_for(r"Do you want to start a new campaign",12):send("y",.4)
        if wait_for(r"Enter a save name",12):send(SAVE_NAME,.8)
        out["campaign_started"]=wait_for(r"Campaign started!",40)
        out["round_started"]=wait_for(r"Round started\.",150)
        if out["round_started"]:
            time.sleep(5)
            send("endgame",3.0)
    result["create"]=run_phase("phase1_create",create_phase)

    saves=sorted(SAVE_DIR.glob(SAVE_NAME+"*"))
    result["save_files_after_create"]=[str(x) for x in saves if x.is_file()]

    def reload_phase(out,snap,wait_for,send):
        if not out["server_started"]:return
        send("gamemode campaign",1.0)
        if wait_for(r"Do you want to start a new campaign",12):send("n",.5)
        out["save_prompt"]=wait_for(r"Select a save file to load",15)
        clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",snap())
        idx=None;line=None
        for ln in clean.splitlines():
            if SAVE_NAME.lower() in ln.lower():
                m=re.search(r"\b(\d+)\.\s+",ln)
                if m:
                    idx=int(m.group(1));line=ln.strip();break
        out["selected_index"]=idx;out["target_line"]=line
        if idx is None:return
        start=len(snap());send(str(idx),1.0)
        out["campaign_loaded"]=wait_for(r"Campaign loaded!",100,start)
        out["round_started"]=wait_for(r"Round started\.",150,start)
        full=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",snap())
        out["submarine_confirmed"]=bool(re.search(r"Submarine:\s*"+re.escape(SUB_NAME),full,re.I))
        if out["round_started"]:time.sleep(4)
    result["reload"]=run_phase("phase2_reload",reload_phase)
    result["pass"]=bool(
        result["create"].get("server_started") and result["create"].get("selection_confirmed") and
        result["create"].get("campaign_started") and result["create"].get("round_started") and
        not result["create"].get("hard_errors") and
        result["reload"].get("server_started") and result["reload"].get("save_prompt") and
        result["reload"].get("selected_index") is not None and result["reload"].get("campaign_loaded") and
        result["reload"].get("round_started") and result["reload"].get("submarine_confirmed") and
        not result["reload"].get("hard_errors")
    )
except Exception as e:
    result["runner_error"]=repr(e);result["pass"]=False
finally:
    try:CFG.write_bytes(cfg0)
    except Exception as e:result["config_restore_error"]=repr(e)
    try:SETTINGS.write_bytes(settings0)
    except Exception as e:result["settings_restore_error"]=repr(e)
    try:
        if MOD.exists():shutil.rmtree(MOD)
    except Exception as e:result["mod_cleanup_error"]=repr(e)
    result["removed_test_saves"]=cleanup_saves()
    (OUT/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=True,indent=2))
sys.exit(0 if result.get("pass") else 2)
