import pathlib,sys,time,re,json,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
steps_before=int(sys.argv[3]) if len(sys.argv)>3 else 20
maps=int(sys.argv[4]) if len(sys.argv)>4 else 8
steps_after=int(sys.argv[5]) if len(sys.argv)>5 else 100
timeout=float(sys.argv[6]) if len(sys.argv)>6 else 360.0

p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(240,80))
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
server_started=wait_for(r"Server started",60)
cmd=f"testmapsdlc {steps_before} {maps} {steps_after}"
if server_started:
    with lock: buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n")
finished=wait_for(r"Testing finished successfully\.",timeout)
if p.isalive():
    try:p.write("exit\r\n");time.sleep(2)
    except Exception:pass
stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
text=snap();out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
ok=[x for x in lines if re.search(r"Map seed .* ok \(test #\d+\)",x)]
results=[x for x in lines if re.search(r"\[[A-Za-z0-9]+\].*shortcuts/total locations.*Descendant/total outposts",x,re.I)]
map_errors=[x for x in lines if "Error(s) found when generating a level." in x]
usage=[x for x in lines if "Usage: testmapsdlc" in x]
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
report={
 "schema":"qyz.hh-testmapsdlc.v1",
 "game_version":"1.15.38.1",
 "command":cmd,
 "server_started":server_started,
 "requested_maps":maps,
 "ok_map_count":len(ok),
 "result_line_count":len(results),
 "finished_marker":finished,
 "map_errors":map_errors[-200:],
 "usage_errors":usage[-20:],
 "severe":severe[-300:],
 "result_lines":results[-100:],
}
report["pass"]=bool(server_started and finished and len(ok)>=maps and len(results)>=maps and not map_errors and not usage and not severe)
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="result_lines"},ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
