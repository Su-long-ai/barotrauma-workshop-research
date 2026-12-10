import pathlib,sys,time,re,json,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
event_id=sys.argv[3] if len(sys.argv)>3 else "MCFE_Bandit_Vessels"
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
def send(cmd,delay):
    with lock: buf.append("\n>>> "+cmd+"\n")
    try: p.write(cmd+"\r\n")
    except Exception: return False
    time.sleep(delay); return p.isalive()
time.sleep(10)
send("sub Azimuth",1)
send("startgame",35)
send("triggerevent "+event_id,12)
send("debugevent "+event_id,6)
if p.isalive(): send("exit",2)
stop=True
try:
    if p.isalive(): p.terminate(force=True)
except Exception: pass
text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
init=[x for x in lines if f"Initialized event {event_id}".lower() in x.lower()]
debug=[x for x in lines if event_id.lower() in x.lower() and "debugevent" not in x.lower()]
rejected=[x for x in lines if re.search(r"Could not initialize event|not a valid event identifier|Failed to trigger event",x,re.I)]
hard=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
report={
  "schema":"qyz.mcfe-g4-event.v1",
  "event_id":event_id,
  "round_started":any("Round started." in x for x in lines),
  "initialized":bool(init),
  "initialized_lines":init[-20:],
  "debug_mentions":debug[-100:],
  "rejected":rejected[-50:],
  "hard_errors":hard[-200:],
}
report["pass"]=report["round_started"] and report["initialized"] and not report["rejected"] and not report["hard_errors"]
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="debug_mentions"},ensure_ascii=True,indent=2))
if not report["pass"]: sys.exit(1)
