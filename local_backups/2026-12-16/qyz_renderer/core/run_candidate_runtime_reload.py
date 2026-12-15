#!/usr/bin/env python3
from __future__ import annotations
import json, os, pathlib, re, shutil, sys, threading, time
from winpty import PtyProcess
sys.path.insert(0, r"D:\cpod\qyz_renderer")
import qyz_editor, qyz_iterate

GAME=pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
SOURCE=pathlib.Path(os.environ["QYZ_CANDIDATE_SOURCE"])
OUT=pathlib.Path(os.environ["QYZ_CANDIDATE_OUT"])
SUB_NAME=os.environ.get("QYZ_CANDIDATE_SUB","QYZ OMEGA CANDIDATE RUNTIME")
SAVE_BASE=os.environ.get("QYZ_CANDIDATE_SAVE","qyz-candidate-runtime")
MOD=GAME/"LocalMods"/"QYZCandidateRuntimeVessel"
CFG=GAME/"config_player.xml"
SAVE_DIR=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
OUT.mkdir(parents=True,exist_ok=True)

cfg_bytes=CFG.read_bytes()
result={"source":str(SOURCE),"sub":SUB_NAME,"save_base":SAVE_BASE,"phases":{}}

def cleanup_saves():
    removed=[]
    for p in SAVE_DIR.glob(SAVE_BASE+"*"):
        if p.is_file():
            removed.append(str(p))
            try:p.unlink()
            except Exception:pass
    return removed

def setup_mod():
    if MOD.exists(): shutil.rmtree(MOD)
    MOD.mkdir(parents=True)
    root=qyz_editor._load_root(SOURCE)
    root.set("name",SUB_NAME)
    qyz_iterate.assign_stable_checkval(root)
    qyz_editor._write_sub(MOD/"ship.sub",root)
    (MOD/"filelist.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<contentpackage name="QYZ Candidate Runtime Vessel" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">\n'
        '  <Submarine file="%ModDir%/ship.sub" />\n'
        '</contentpackage>\n',encoding="utf-8")
    txt=cfg_bytes.decode("utf-8-sig")
    regular=(
      "    <regularpackages>\n"
      "      <!--Home & Harbor Expansion-->\n"
      "      <package path=\"DLC/Home &amp; Harbor/filelist.xml\" />\n"
      "      <!--QYZ Candidate Runtime Vessel-->\n"
      "      <package path=\"LocalMods/QYZCandidateRuntimeVessel/filelist.xml\" />\n"
      "    </regularpackages>"
    )
    txt,n=re.subn(r"\s*<regularpackages>.*?</regularpackages>","\n"+regular,txt,count=1,flags=re.S)
    if n!=1: raise RuntimeError("regularpackages block not found")
    CFG.write_text(txt,encoding="utf-8")

class Session:
    def __init__(self,name):
        self.name=name; self.p=None; self.buf=[]; self.lock=threading.Lock(); self.stop=False
    def snap(self):
        with self.lock:return "".join(self.buf)
    def reader(self):
        while not self.stop and self.p and self.p.isalive():
            try:
                s=self.p.read(8192)
                if s:
                    with self.lock:self.buf.append(s)
                    (OUT/f"{self.name}.live.txt").write_text(self.snap(),encoding="utf-8",errors="replace")
            except Exception:break
    def start(self):
        self.p=PtyProcess.spawn(str(GAME/"DedicatedServer.exe"),cwd=str(GAME),dimensions=(240,100))
        threading.Thread(target=self.reader,daemon=True).start()
    def wait(self,rx,timeout=60,start=0):
        end=time.time()+timeout; pat=re.compile(rx,re.I)
        while time.time()<end and self.p and self.p.isalive():
            if pat.search(self.snap()[start:]):return True
            time.sleep(.2)
        return bool(pat.search(self.snap()[start:]))
    def send(self,s,delay=1.0):
        with self.lock:self.buf.append("\n>>> "+s+"\n")
        if not self.p or not self.p.isalive():return False
        try:self.p.write(s+"\r\n")
        except EOFError:return False
        time.sleep(delay);return True
    def close(self):
        self.stop=True
        try:
            if self.p and self.p.isalive():self.p.terminate(force=True)
        except Exception:pass
        txt=self.snap()
        (OUT/f"{self.name}.txt").write_text(txt,encoding="utf-8",errors="replace")
        return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",txt)

def hard_errors(clean):
    pat=r"Failed to load the submarine|Failed to load submarine|submarine file might be corrupted|Object reference not set|Unhandled Exception|Fatal Error|crash report|InvalidOperationException|Could not find .*prefab|not found in any content package|error in content package|failed to load content|Failed to load the campaign|Exception:"
    return [x for x in clean.splitlines() if re.search(pat,x,re.I)][-100:]

rc=2
try:
    result["removed_stale_saves"]=cleanup_saves()
    setup_mod()

    # Phase 1: fresh campaign round and persisted save.
    s=Session("phase1_create"); s.start()
    p1={"server_started":s.wait(r"Server started",180)}
    if p1["server_started"]:
        mark=len(s.snap()); s.send(f'sub "{SUB_NAME}"',1.0)
        p1["selection_confirmed"]=s.wait(r"Selected sub:\s*"+re.escape(SUB_NAME),20,mark)
        s.send("gamemode campaign",1.0)
        if s.wait(r"Do you want to start a new campaign",12):s.send("y",.5)
        if s.wait(r"Enter a save name",12):s.send(SAVE_BASE,1.0)
        p1["round_started"]=s.wait(r"Round started\.",180)
        if p1["round_started"]:
            time.sleep(6)
            s.send("endgame",4.0)
        s.send("exit",1.0)
    clean1=s.close(); p1["hard_errors"]=hard_errors(clean1)
    p1["pass"]=bool(p1.get("server_started") and p1.get("selection_confirmed") and p1.get("round_started") and not p1["hard_errors"])
    result["phases"]["create"]=p1

    # Identify persisted save after clean process exit.
    saves=sorted([p for p in SAVE_DIR.glob(SAVE_BASE+"*") if p.is_file()],key=lambda p:p.stat().st_mtime,reverse=True)
    result["persisted_saves"]=[str(p) for p in saves]
    if not saves: raise RuntimeError("no persisted campaign save created")
    target=saves[0].name

    # Phase 2: fresh server process, select persisted save, reload round.
    s2=Session("phase2_reload"); s2.start()
    p2={"server_started":s2.wait(r"Server started",180),"target_save":target}
    if p2["server_started"]:
        s2.send("gamemode campaign",1.0)
        if s2.wait(r"Do you want to start a new campaign",12):s2.send("n",.7)
        p2["save_prompt"]=s2.wait(r"Select a save file to load",20)
        listing=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s2.snap())
        idx=None; target_line=None
        for line in listing.splitlines():
            if target.lower() in line.lower():
                m=re.search(r"\b(\d+)\.\s+.*"+re.escape(target),line,re.I)
                if m:idx=int(m.group(1));target_line=line.strip();break
        p2["selected_index"]=idx; p2["target_line"]=target_line
        if idx is not None:
            mark=len(s2.snap()); s2.send(str(idx),1.0)
            p2["campaign_loaded"]=s2.wait(r"Campaign loaded!",120,mark)
            p2["round_started"]=s2.wait(r"Round started\.",180,mark) if p2["campaign_loaded"] else False
            full=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s2.snap())
            p2["submarine_confirmed"]=bool(re.search(r"Submarine:\s*"+re.escape(SUB_NAME),full,re.I))
            if p2["round_started"]:time.sleep(5)
        s2.send("exit",1.0)
    clean2=s2.close(); p2["hard_errors"]=hard_errors(clean2)
    p2["pass"]=bool(p2.get("server_started") and p2.get("save_prompt") and p2.get("selected_index") is not None and p2.get("campaign_loaded") and p2.get("round_started") and p2.get("submarine_confirmed") and not p2["hard_errors"])
    result["phases"]["reload"]=p2

    result["pass"]=bool(p1["pass"] and p2["pass"])
    rc=0 if result["pass"] else 2
except Exception as e:
    result["runner_error"]=repr(e); result["pass"]=False
finally:
    try:CFG.write_bytes(cfg_bytes)
    except Exception as e:result["config_restore_error"]=repr(e)
    try:
        if MOD.exists():shutil.rmtree(MOD)
    except Exception as e:result["mod_cleanup_error"]=repr(e)
    result["removed_test_saves_after"]=cleanup_saves()
    (OUT/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=True,indent=2))
sys.exit(rc)
