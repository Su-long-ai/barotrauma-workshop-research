import json, pathlib, re, sys, threading, time
from winpty import PtyProcess

SEVERE_RE = re.compile(
    r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|"
    r"failed to add the prefab|\\[Lua.*ERROR|MoonSharp.*Exception|ScriptStackOverflowException",
    re.I,
)

class Server:
    def __init__(self, root, log_path):
        self.root=pathlib.Path(root)
        self.log_path=pathlib.Path(log_path)
        self.log_path.parent.mkdir(parents=True,exist_ok=True)
        self.p=PtyProcess.spawn(str(self.root/"DedicatedServer.exe"),cwd=str(self.root),dimensions=(220,80))
        self.buf=[]; self.lock=threading.Lock(); self.stop_flag=False
        self.t=threading.Thread(target=self._reader,daemon=True); self.t.start()
    def _reader(self):
        while not self.stop_flag and self.p.isalive():
            try:
                s=self.p.read(4096)
                if s:
                    with self.lock:self.buf.append(s)
            except Exception: break
    def text(self):
        with self.lock:return "".join(self.buf)
    def mark(self):return len(self.text())
    def since(self,m):return self.text()[m:]
    def wait(self,pat,timeout,mark=0):
        rx=re.compile(pat,re.I|re.M); end=time.monotonic()+timeout
        while time.monotonic()<end and self.p.isalive():
            if rx.search(self.since(mark)):return True
            time.sleep(.25)
        return bool(rx.search(self.since(mark)))
    def send(self,cmd,settle=1.0):
        with self.lock:self.buf.append("\n>>> "+cmd+"\n")
        self.p.write(cmd+"\r\n"); time.sleep(settle)
    def command(self,cmd,settle=1.0):
        m=self.mark(); self.send(cmd,settle); return self.since(m)
    def close(self):
        try:
            if self.p.isalive():self.send("exit",1)
        except Exception:pass
        self.stop_flag=True
        try:
            if self.p.isalive():self.p.terminate(force=True)
        except Exception:pass
        self.t.join(timeout=3)
        self.log_path.write_text(self.text(),encoding="utf-8",errors="replace")

def start_travel(s, save_name, pre_start=None):
    if not s.wait(r"Server started",90):raise RuntimeError("server did not start")
    for cmd in ["gameversion","sub Azimuth","seed QYZ-SCOPED-G3","gamemode campaign"]:
        s.send(cmd,1)
    if not s.wait(r"Do you want to start a new campaign",15):raise RuntimeError("campaign prompt missing")
    s.send("y",1)
    if not s.wait(r"Enter a save name",15):raise RuntimeError("save-name prompt missing")
    mark=s.mark(); s.send(save_name,1)
    if not s.wait(r"Campaign started!",80,mark):raise RuntimeError("campaign did not start")
    if not s.wait(r"Round started\\.?\\s*$",80,mark):raise RuntimeError("initial round did not start")
    s.send("enablecheats",1)
    s.send("endgame",5)
    s.send("campaigndestination 0",2)
    s.send("campaigninfo",2)
    receipts=[]
    for cmd in pre_start or []:
        out=s.command(cmd,2); receipts.append({"command":cmd,"output":out[-8000:]})
    travel_mark=s.mark(); s.send("startgame",2)
    if not s.wait(r"Round started\\.?\\s*$",90,travel_mark):
        raise RuntimeError("travel round did not start")
    return receipts

def severe(text):
    return [line for line in text.splitlines() if SEVERE_RE.search(line)][-200:]

def run_astro(root,out):
    log=out/"ASTRO_SCOPED_G3.log"; s=Server(root,log); err=None; spawn_output=""
    try:
        start_travel(s,"qyz-g3-astro-scoped")
        spawn_output=s.command("spawn Pelagica outside",4)
        if re.search(r"can't find|could not find|invalid parameters|unknown command",spawn_output,re.I):
            raise RuntimeError("Pelagica spawn command rejected: "+spawn_output[-3000:])
        m=s.mark(); s.send("qyz_g3_scan astro",2)
        s.wait(r"\\[QYZ Scoped G3\\].*astro_species=pelagica",15,m)
    except Exception as e:err=repr(e)
    finally:s.close()
    text=log.read_text(encoding="utf-8",errors="replace")
    hits=[x for x in text.splitlines() if "[QYZ Scoped G3]" in x and "astro_species=pelagica" in x.lower()]
    bad=severe(text)
    result={
        "schema":"qyz.g3.astrobiology.scoped-runtime.v1",
        "game_version_seen":"1.15.34.1" if "1.15.34.1" in text else None,
        "astrobiology_loaded":"Loading content package Astrobiology" in text,
        "luacs_loaded":"LuaCs" in text,
        "command":"spawn Pelagica outside",
        "spawn_output":spawn_output[-8000:],
        "observer_hits":hits,
        "severe":bad,
        "probe_error":err,
    }
    result["pass"]=all([result["game_version_seen"],result["astrobiology_loaded"],hits,not bad,err is None])
    (out/"ASTRO_SCOPED_G3.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result

def run_beacons(root,out):
    log=out/"BEACONS_SCOPED_G3.log"; s=Server(root,log); err=None; force=[]
    try:
        force=start_travel(s,"qyz-g3-beacons-scoped",["forcebeacon BeaconCRO01"])
        forced="".join(x["output"] for x in force)
        if not re.search(r"Setting ForceBeaconStation to:.*BeaconCRO01",forced,re.I|re.S):
            raise RuntimeError("forcebeacon did not accept BeaconCRO01: "+forced[-5000:])
        m=s.mark(); s.send("qyz_g3_scan beacon",2)
        s.wait(r"\\[QYZ Scoped G3\\].*(BeaconCRO01|type=.*Beacon)",15,m)
    except Exception as e:err=repr(e)
    finally:s.close()
    text=log.read_text(encoding="utf-8",errors="replace")
    force_text="".join(x.get("output","") for x in force)
    hits=[x for x in text.splitlines() if "[QYZ Scoped G3]" in x and re.search(r"BeaconCRO01|beacon",x,re.I)]
    bad=severe(text)
    result={
        "schema":"qyz.g3.beacons.scoped-runtime.v1",
        "game_version_seen":"1.15.34.1" if "1.15.34.1" in text else None,
        "beacons_loaded":"Loading content package Beacons Extended" in text,
        "luacs_loaded":"LuaCs" in text,
        "force_receipts":force,
        "force_accepted":bool(re.search(r"Setting ForceBeaconStation to:.*BeaconCRO01",force_text,re.I|re.S)),
        "observer_hits":hits,
        "severe":bad,
        "probe_error":err,
    }
    result["pass"]=all([result["game_version_seen"],result["beacons_loaded"],result["force_accepted"],hits,not bad,err is None])
    (out/"BEACONS_SCOPED_G3.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result

def main():
    if len(sys.argv)!=4:
        raise SystemExit("usage: probe_b0_g3_scoped_runtime.py ASTRO_ROOT BEACON_ROOT OUTDIR")
    out=pathlib.Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
    a=run_astro(pathlib.Path(sys.argv[1]),out)
    b=run_beacons(pathlib.Path(sys.argv[2]),out)
    agg={
        "schema":"qyz.b0.g3.scoped-runtime.v1",
        "proof_boundary":{
            "astrobiology":"representative current-package monster instantiated in a real travel round by the official spawn command; static audit separately binds Pelagica to AstrobiologyEvents.xml. This does not prove natural event frequency.",
            "beacons":"current-package BeaconStation selected through the official forcebeaconstation level-generation path and observed in the real generated travel round."
        },
        "astrobiology":a,"beacons":b,
        "pass":bool(a.get("pass") and b.get("pass")),
    }
    (out/"RESULT.json").write_text(json.dumps(agg,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(agg,ensure_ascii=True,indent=2))
    raise SystemExit(0 if agg["pass"] else 2)

if __name__=="__main__":main()
