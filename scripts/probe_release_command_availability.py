import pathlib,sys,time,re,json,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,70))
buf=[]; lock=threading.Lock(); stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock: buf.append(s)
        except Exception: break
threading.Thread(target=reader,daemon=True).start()

def snap():
    with lock: return "".join(buf)

def wait_for(rx,seconds=60,start=0):
    pat=re.compile(rx,re.I); end=time.time()+seconds
    while time.time()<end and p.isalive():
        if pat.search(snap()[start:]): return True
        time.sleep(.25)
    return bool(pat.search(snap()[start:]))

def send(cmd,delay=2):
    pos=len(snap())
    with lock: buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n")
    time.sleep(delay)
    return snap()[pos:]

started=wait_for(r"Server started",120)
records={}
if started:
    records["testmaps_noarg"]=send("testmaps",3)
    records["testmapsdlc_noarg"]=send("testmapsdlc",3)
    records["help_testmapsdlc"]=send("help testmapsdlc",3)
    send("exit",1)
stop=True
try:
    if p.isalive(): p.terminate(force=True)
except Exception: pass
text=snap(); out.write_text(text,encoding="utf-8",errors="replace")

def classify(s,cmd):
    lo=s.lower()
    return {
      "usage": "usage:" in lo,
      "unknown": any(x in lo for x in ("command not found","not a valid command","could not find command","unknown command")),
      "mentions_command": cmd.lower() in lo,
      "excerpt": s[-3000:]
    }
report={
 "schema":"qyz.release-command-availability.v1",
 "server_started":started,
 "testmaps":classify(records.get("testmaps_noarg",""),"testmaps"),
 "testmapsdlc":classify(records.get("testmapsdlc_noarg",""),"testmapsdlc"),
 "help_testmapsdlc":classify(records.get("help_testmapsdlc",""),"testmapsdlc"),
}
report["testmaps_expected_debug_only"]=report["testmaps"]["unknown"] or not report["testmaps"]["usage"]
report["testmapsdlc_available"]=report["testmapsdlc"]["usage"] or (report["help_testmapsdlc"]["mentions_command"] and not report["help_testmapsdlc"]["unknown"])
report["pass"]=bool(started)
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k not in ("testmaps","testmapsdlc","help_testmapsdlc")} | {
 "testmaps":{x:report["testmaps"][x] for x in ("usage","unknown","mentions_command")},
 "testmapsdlc":{x:report["testmapsdlc"][x] for x in ("usage","unknown","mentions_command")},
 "help_testmapsdlc":{x:report["help_testmapsdlc"][x] for x in ("usage","unknown","mentions_command")}
},ensure_ascii=True,indent=2))
if not report["pass"]: sys.exit(1)
