import json, pathlib, re, sys, threading, time
from winpty import PtyProcess

SEVERE_RE=re.compile(
    r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|"
    r"failed to add the prefab|\[Lua.*ERROR|MoonSharp.*Exception|ScriptStackOverflowException",
    re.I,
)

class Server:
    def __init__(self,root,log_path):
        self.root=pathlib.Path(root); self.log_path=pathlib.Path(log_path)
        self.log_path.parent.mkdir(parents=True,exist_ok=True)
        self.p=PtyProcess.spawn(str(self.root/"DedicatedServer.exe"),cwd=str(self.root),dimensions=(220,80))
        self.buf=[]; self.lock=threading.Lock(); self.stop=False
        self.thread=threading.Thread(target=self._reader,daemon=True); self.thread.start()
    def _reader(self):
        while not self.stop and self.p.isalive():
            try:
                chunk=self.p.read(4096)
                if chunk:
                    with self.lock:self.buf.append(chunk)
            except Exception: break
    def text(self):
        with self.lock:return "".join(self.buf)
    def mark(self):return len(self.text())
    def since(self,m):return self.text()[m:]
    def wait(self,pattern,timeout,mark=0):
        rx=re.compile(pattern,re.I|re.M); end=time.monotonic()+timeout
        while time.monotonic()<end and self.p.isalive():
            if rx.search(self.since(mark)): return True
            time.sleep(.25)
        return bool(rx.search(self.since(mark)))
    def send(self,cmd,settle=.7):
        with self.lock:self.buf.append("\n>>> "+cmd+"\n")
        self.p.write(cmd+"\r\n"); time.sleep(settle)
    def command_wait(self,cmd,pattern,timeout=15):
        m=self.mark(); self.send(cmd,.4)
        ok=self.wait(pattern,timeout,m)
        return {"command":cmd,"matched":ok,"output":self.since(m)[-12000:]}
    def close(self):
        try:
            if self.p.isalive():self.send("exit",1)
        except Exception:pass
        self.stop=True
        try:
            if self.p.isalive():self.p.terminate(force=True)
        except Exception:pass
        self.thread.join(timeout=3)
        self.log_path.write_text(self.text(),encoding="utf-8",errors="replace")

def severe(text):
    return [line for line in text.splitlines() if SEVERE_RE.search(line)][-200:]

def run(root,out):
    log=out/"BEACONS_SCOPED_G3_R7.log"; s=Server(root,log)
    err=None; spawn=None; scan=None
    try:
        if not s.wait(r"Server started",90): raise RuntimeError("server did not start")
        for cmd in ["gameversion","sub Azimuth","seed QYZ-BEACON-G3-R7","gamemode campaign"]:
            s.send(cmd,1)
        if not s.wait(r"Do you want to start a new campaign",15): raise RuntimeError("campaign prompt missing")
        s.send("y",1)
        if not s.wait(r"Enter a save name",15): raise RuntimeError("save name prompt missing")
        m=s.mark(); s.send("qyz-g3-beacon-r7",1)
        if not s.wait(r"Campaign started!",80,m): raise RuntimeError("campaign did not start")
        if not s.wait(r"Round started\.?\s*$",80,m): raise RuntimeError("real round did not start")
        s.send("enablecheats",1)

        spawn=s.command_wait(
            "qyz_spawn_beacon_content BeaconCRO01",
            r"\[QYZ Scoped G3\] spawnsub_equiv_loaded name=BeaconCRO01",
            25,
        )
        if not spawn["matched"]:
            raise RuntimeError("Submarine.Load equivalent did not instantiate BeaconCRO01")

        scan=s.command_wait(
            "qyz_g3_scan beacon",
            r"\[QYZ Scoped G3\].*sub_name=BeaconCRO01",
            20,
        )
        if not scan["matched"]:
            raise RuntimeError("observer did not find BeaconCRO01 in Submarine.Loaded")
    except Exception as e:
        err=repr(e)
    finally:
        s.close()

    text=log.read_text(encoding="utf-8",errors="replace")
    hits=[line for line in text.splitlines()
          if "[QYZ Scoped G3]" in line and "sub_name=BeaconCRO01" in line]
    loaded=[line for line in text.splitlines()
            if "[QYZ Scoped G3]" in line and "spawnsub_equiv_loaded name=BeaconCRO01" in line]
    bad=severe(text)
    result={
        "schema":"qyz.g3.beacons.scoped-runtime.v3",
        "game_version_seen":"1.15.34.1" if "1.15.34.1" in text else None,
        "beacons_loaded":"Loading content package Beacons Extended" in text,
        "luacs_loaded":"LuaCs" in text,
        "official_spawnsub_core_path":"SubmarineInfo.SavedSubmarines lookup -> Submarine.Load(subInfo, false)",
        "spawn_receipt":spawn,
        "spawn_loaded_lines":loaded,
        "observer_receipt":scan,
        "observer_hits":hits,
        "severe":bad,
        "probe_error":err,
        "proof_boundary":"Representative BeaconCRO01 content instance loads in a real round through the same core engine path used by the official offline spawnsub command. Natural beacon-station selection frequency/path-waypoint generation is not claimed by G3.",
    }
    result["pass"]=all([
        result["game_version_seen"],
        result["beacons_loaded"],
        result["luacs_loaded"],
        loaded,
        hits,
        not bad,
        err is None,
    ])
    (out/"BEACONS_SCOPED_G3_R7.json").write_text(
        json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=True,indent=2))
    raise SystemExit(0 if result["pass"] else 2)

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: probe_b0_beacons_g3_spawnsub_equiv.py SERVER_ROOT OUTDIR")
    out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    run(pathlib.Path(sys.argv[1]),out)
