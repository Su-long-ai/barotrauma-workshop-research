#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,pathlib,re,shutil,sys,threading,time,xml.etree.ElementTree as ET
from winpty import PtyProcess

EXPECTED="18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"
SUB_NAME="乾元·极 [R68 SHOULDER MAINT]"
if len(sys.argv)<3:
    raise SystemExit("usage: run_r68_campaign_reload_local.py <server_root> <r68.sub> [outdir]")
ROOT=pathlib.Path(sys.argv[1]).resolve()
SRC=pathlib.Path(sys.argv[2]).resolve()
OUT=pathlib.Path(sys.argv[3]).resolve() if len(sys.argv)>3 else ROOT/"r68_campaign_reload"
OUT.mkdir(parents=True,exist_ok=True)
if hashlib.sha256(SRC.read_bytes()).hexdigest()!=EXPECTED: raise SystemExit("R68 SHA mismatch")
if not (ROOT/"DLC"/"Home & Harbor"/"filelist.xml").exists(): raise SystemExit("licensed Home & Harbor missing")
if not (ROOT/"DedicatedServer.exe").exists(): raise SystemExit("DedicatedServer.exe missing")

MOD=ROOT/"LocalMods"/"QYZ_OMEGA_R68_CAMPAIGN_ACCEPT"
CFG=ROOT/"config_player.xml"
cfg_before=CFG.read_bytes() if CFG.exists() else None
SAVE_BASE="qyz-r68-campaign-accept"
save_root=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
result={"candidate":"R68-SHOULDER-MAINT","sha256":EXPECTED,"phases":{}}

def cleanup_saves():
    removed=[]
    if save_root.exists():
        for p in save_root.glob(SAVE_BASE+"*"):
            if p.is_file():
                removed.append(str(p))
                try:p.unlink()
                except Exception:pass
    return removed

def stage():
    if MOD.exists():shutil.rmtree(MOD)
    MOD.mkdir(parents=True)
    shutil.copy2(SRC,MOD/"QYZ-OMEGA-RUNTIME_R68.sub")
    (MOD/"filelist.xml").write_text(
      '<?xml version="1.0" encoding="utf-8"?>\n'
      '<contentpackage name="QYZ OMEGA R68 Campaign Accept" corepackage="false" modversion="R68" gameversion="1.15.38.1">'
      '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R68.sub" />'
      '</contentpackage>\n',encoding="utf-8")
    root=ET.Element("config",{"version":"1.15.38.1","language":"Simplified Chinese","verboselogging":"false","savedebugconsolelogs":"true","autoordermodlist":"false"})
    cps=ET.SubElement(root,"contentpackages")
    ET.SubElement(cps,"corepackage",{"path":"Content/ContentPackages/Vanilla.xml"})
    regs=ET.SubElement(cps,"regularpackages")
    for p in ["DLC/Home & Harbor/filelist.xml","LocalMods/LuaCsForBarotrauma/filelist.xml","LocalMods/QYZ_OMEGA_R68_CAMPAIGN_ACCEPT/filelist.xml"]:
        if "LuaCs" in p and not (ROOT/"LocalMods"/"LuaCsForBarotrauma"/"filelist.xml").exists(): continue
        ET.SubElement(regs,"package",{"path":p,"enabled":"true"})
    tree=ET.ElementTree(root);ET.indent(tree,space="  ");tree.write(CFG,encoding="utf-8",xml_declaration=True)

class Session:
    def __init__(self,name):
        self.name=name;self.p=None;self.buf=[];self.lock=threading.Lock();self.stop=False
    def snap(self):
        with self.lock:return "".join(self.buf)
    def reader(self):
        while not self.stop and self.p and self.p.isalive():
            try:
                s=self.p.read(8192)
                if s:
                    with self.lock:self.buf.append(s)
            except Exception:break
    def start(self):
        self.p=PtyProcess.spawn([str(ROOT/"DedicatedServer.exe"),"-ownerkey","0"],cwd=str(ROOT),dimensions=(220,90))
        threading.Thread(target=self.reader,daemon=True).start()
    def wait(self,rx,timeout=60,start=0):
        pat=re.compile(rx,re.I);end=time.time()+timeout
        while time.time()<end and self.p and self.p.isalive():
            if pat.search(self.snap()[start:]):return True
            time.sleep(.2)
        return bool(pat.search(self.snap()[start:]))
    def send(self,s,delay=.8):
        if not self.p or not self.p.isalive():return False
        try:self.p.write(s+"\r\n")
        except EOFError:return False
        time.sleep(delay);return True
    def close(self):
        self.stop=True
        try:
            if self.p and self.p.isalive():self.p.terminate(force=True)
        except Exception:pass
        txt=self.snap();(OUT/(self.name+".txt")).write_text(txt,encoding="utf-8",errors="replace")
        return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",txt)

def hard_errors(clean):
    rx=re.compile(r"Failed to load the submarine|submarine file might be corrupted|Unhandled Exception|Fatal Error|crash report|InvalidOperationException|Could not find .*prefab|not found in any content package|error in content package|failed to load content|Failed to load the campaign",re.I)
    return [x for x in clean.splitlines() if rx.search(x)][-100:]

rc=2
try:
    result["removed_stale_saves"]=cleanup_saves();stage()
    s=Session("phase1_create");s.start();p1={"server_started":s.wait(r"Server started",120)}
    if p1["server_started"]:
        mark=len(s.snap());s.send(f'sub "{SUB_NAME}"',1)
        p1["selection_confirmed"]=s.wait(r"Selected sub:\s*"+re.escape(SUB_NAME),20,mark)
        s.send("gamemode campaign",1)
        if s.wait(r"Do you want to start a new campaign",15):s.send("y",.5)
        if s.wait(r"Enter a save name",15):s.send(SAVE_BASE,1)
        p1["round_started"]=s.wait(r"Round started\.",180)
        if p1["round_started"]:
            time.sleep(5);s.send("endgame",3)
        s.send("exit",1)
    clean=s.close();p1["hard_errors"]=hard_errors(clean)
    p1["pass"]=bool(p1.get("server_started") and p1.get("selection_confirmed") and p1.get("round_started") and not p1["hard_errors"])
    result["phases"]["create"]=p1

    saves=sorted([p for p in save_root.glob(SAVE_BASE+"*") if p.is_file()],key=lambda p:p.stat().st_mtime,reverse=True)
    result["persisted_saves"]=[{"name":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"bytes":p.stat().st_size} for p in saves]
    if not saves:raise RuntimeError("no persisted campaign save")
    target=saves[0].name

    s=Session("phase2_reload");s.start();p2={"server_started":s.wait(r"Server started",120),"target_save":target}
    if p2["server_started"]:
        s.send("gamemode campaign",1)
        if s.wait(r"Do you want to start a new campaign",15):s.send("n",.6)
        p2["save_prompt"]=s.wait(r"Select a save file to load|Saved campaigns:",20)
        listing=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s.snap());idx=None
        for line in listing.splitlines():
            if target.lower() in line.lower():
                m=re.search(r"\b(\d+)\.\s+.*"+re.escape(target),line,re.I)
                if m:idx=int(m.group(1));break
        p2["selected_index"]=idx
        if idx is not None:
            mark=len(s.snap());s.send(str(idx),1)
            p2["campaign_loaded"]=s.wait(r"Campaign loaded!",120,mark)
            p2["round_started"]=s.wait(r"Round started\.",180,mark) if p2.get("campaign_loaded") else False
            full=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s.snap())
            p2["submarine_confirmed"]=bool(re.search(r"Submarine:\s*"+re.escape(SUB_NAME),full,re.I))
            if p2["round_started"]:time.sleep(4)
        s.send("exit",1)
    clean=s.close();p2["hard_errors"]=hard_errors(clean)
    p2["pass"]=bool(p2.get("server_started") and p2.get("save_prompt") and p2.get("selected_index") is not None and p2.get("campaign_loaded") and p2.get("round_started") and p2.get("submarine_confirmed") and not p2["hard_errors"])
    result["phases"]["reload"]=p2
    result["PASS"]=bool(p1["pass"] and p2["pass"]);rc=0 if result["PASS"] else 2
except Exception as e:
    result["runner_error"]=repr(e);result["PASS"]=False
finally:
    if cfg_before is not None:
        try:CFG.write_bytes(cfg_before)
        except Exception as e:result["config_restore_error"]=repr(e)
    else:
        try:CFG.unlink()
        except Exception:pass
    try:
        if MOD.exists():shutil.rmtree(MOD)
    except Exception as e:result["mod_cleanup_error"]=repr(e)
    result["removed_test_saves_after"]=cleanup_saves()
    (OUT/"R68_CAMPAIGN_RELOAD.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(rc)
