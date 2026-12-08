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
        self.buf=[]; self.lock=threading.Lock(); self.stop_flag=False
        self.t=threading.Thread(target=self._reader,daemon=True); self.t.start()
    def _reader(self):
        while not self.stop_flag and self.p.isalive():
            try:
                s=self.p.read(4096)
                if s:
                    with self.lock:self.buf.append(s)
            except Exception:break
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
    def command_wait(self,cmd,pat,timeout=15):
        m=self.mark(); self.send(cmd,.5)
        ok=self.wait(pat,timeout,m)
        return {"command":cmd,"matched":ok,"output":self.since(m)[-12000:]}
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

def severe(text):
    return [line for line in text.splitlines() if SEVERE_RE.search(line)][-200:]

def run(root,out):
    log=out/"BEACONS_SCOPED_G3_R4.log"; s=Server(root,log); err=None
    force=None; scan_output=""
    try:
        if not s.wait(r"Server started",90):raise RuntimeError("server did not start")
        for cmd in ["gameversion","sub Azimuth","seed QYZ-BEACON-G3","gamemode campaign"]:
            s.send(cmd,1)
        if not s.wait(r"Do you want to start a new campaign",15):raise RuntimeError("campaign prompt missing")
        s.send("y",1)
        if not s.wait(r"Enter a save name",15):raise RuntimeError("save-name prompt missing")
        m=s.mark(); s.send("qyz-g3-beacon-r4",1)
        if not s.wait(r"Campaign started!",80,m):raise RuntimeError("campaign did not start")
        if not s.wait(r"Round started\.?\s*$",80,m):raise RuntimeError("initial round did not start")
        s.send("enablecheats",1)

        # Select the next campaign connection while the current campaign is still
        # live. endgame saves this SelectedLocation; selecting only after endgame would
        # be discarded when startgame reloads the save and would reopen the current
        # outpost instead of generating a travel level.
        destination=s.command_wait(
            "campaigndestination 0",
            r"selected\.",
            15,
        )
        if not destination["matched"]:
            raise RuntimeError("campaign destination 0 was not selected before save")

        force=s.command_wait(
            "qyz_force_beacon BeaconCRO01",
            r"\[QYZ Scoped G3\] forcebeacon_set name=BeaconCRO01",
            20,
        )
        if not force["matched"]:
            raise RuntimeError("server-side force-beacon overlay did not bind BeaconCRO01")

        end_mark=s.mark(); s.send("endgame",2)
        # Wait until the old round has torn down and saved the selected destination.
        s.wait(r"Round ended|Ending the round|Campaign saved",35,end_mark)
        time.sleep(3)
        travel_mark=s.mark(); s.send("startgame",2)
        if not s.wait(r"Round started\.?\s*$",100,travel_mark):
            raise RuntimeError("travel round did not start")

        m=s.mark(); s.send("qyz_g3_scan beacon",1)
        s.wait(r"\[QYZ Scoped G3\].*sub_name=BeaconCRO01",20,m)
        scan_output=s.since(m)
    except Exception as e:
        err=repr(e)
    finally:
        s.close()

    text=log.read_text(encoding="utf-8",errors="replace")
    hits=[x for x in text.splitlines()
          if "[QYZ Scoped G3]" in x and "sub_name=BeaconCRO01" in x]
    bad=severe(text)
    result={
        "schema":"qyz.g3.beacons.scoped-runtime.v2",
        "game_version_seen":"1.15.34.1" if "1.15.34.1" in text else None,
        "beacons_loaded":"Loading content package Beacons Extended" in text,
        "luacs_loaded":"LuaCs" in text,
        "destination_receipt":destination if 'destination' in locals() else None,
        "force_receipt":force,
        "observer_hits":hits,
        "scan_output":scan_output[-12000:],
        "severe":bad,
        "probe_error":err,
    }
    result["pass"]=all([
        result["game_version_seen"],
        result["beacons_loaded"],
        result["luacs_loaded"],
        force and force.get("matched"),
        hits,
        not bad,
        err is None,
    ])
    (out/"BEACONS_SCOPED_G3_R4.json").write_text(
        json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=True,indent=2))
    raise SystemExit(0 if result["pass"] else 2)

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: probe_b0_beacons_g3_scoped_runtime.py SERVER_ROOT OUTDIR")
    out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    run(pathlib.Path(sys.argv[1]),out)
