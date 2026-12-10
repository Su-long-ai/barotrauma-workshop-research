import pathlib,sys,time,re,json,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
amount=int(sys.argv[3]) if len(sys.argv)>3 else 30
timeout=float(sys.argv[4]) if len(sys.argv)>4 else 240.0

p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,70))
buf=[]; lock=threading.Lock(); stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock: buf.append(s)
        except Exception:
            break
threading.Thread(target=reader,daemon=True).start()

def snapshot():
    with lock: return "".join(buf)

def wait_for(rx,timeout=60,start=0):
    pat=re.compile(rx,re.I); end=time.time()+timeout
    while time.time()<end and p.isalive():
        if pat.search(snapshot()[start:]): return True
        time.sleep(.25)
    return bool(pat.search(snapshot()[start:]))

server_started=wait_for(r"Server started",60)
cmd=f"testmaps {amount}"
if server_started:
    with lock: buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n")
deadline=time.time()+timeout
finished=False
while time.time()<deadline and p.isalive():
    s=snapshot()
    if "Testing finished successfully." in s:
        finished=True
        break
    time.sleep(1)
if p.isalive():
    try: p.write("exit\r\n"); time.sleep(2)
    except Exception: pass
stop=True
try:
    if p.isalive(): p.terminate(force=True)
except Exception: pass
text=snapshot()
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
ok_lines=[x for x in lines if re.search(r"Map seed .* ok \(test #\d+\)",x)]
map_errors=[x for x in lines if "Error(s) found when generating a level." in x]
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
report={
  "schema":"qyz.native-testmaps.v1",
  "game_version":"1.15.38.1",
  "requested_maps":amount,
  "server_started":server_started,
  "finished_marker":finished,
  "ok_map_count":len(ok_lines),
  "map_errors":map_errors[-200:],
  "severe":severe[-300:],
  "pass":server_started and finished and len(ok_lines)>=amount and not map_errors and not severe,
  "tail":lines[-220:]
}
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="tail"},ensure_ascii=True,indent=2))
if not report["pass"]: sys.exit(1)
