import json,pathlib,re,subprocess,sys,threading,time
from winpty import PtyProcess

server_root=pathlib.Path(sys.argv[1])
headless_dll=pathlib.Path(sys.argv[2])
out=pathlib.Path(sys.argv[3])
out.parent.mkdir(parents=True,exist_ok=True)

server=PtyProcess.spawn(str(server_root/"DedicatedServer.exe"),cwd=str(server_root),dimensions=(180,70))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and server.isalive():
        try:
            s=server.read(4096)
            if s:
                with lock:buf.append(s)
        except Exception:break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def wait(rx,timeout=60,start=0):
    p=re.compile(rx,re.I);end=time.time()+timeout
    while time.time()<end and server.isalive():
        if p.search(snap()[start:]):return True
        time.sleep(.2)
    return bool(p.search(snap()[start:]))
def send(cmd,delay=.6):
    server.write(cmd+"\r\n");time.sleep(delay)

server_started=wait(r"Server started",60)
headless=None;headless_text="";connected=False;clientlist_seen=False
try:
    if not server_started: raise RuntimeError("server did not start")
    headless=subprocess.Popen(
        ["dotnet",str(headless_dll),"127.0.0.1","27015","60"],
        cwd=str(headless_dll.parent),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
        text=True,encoding="utf-8",errors="replace")
    deadline=time.time()+45
    while time.time()<deadline:
        line=headless.stdout.readline() if headless.stdout else ""
        if line:
            headless_text+=line
            if "initialization complete" in line.lower(): connected=True;break
        if headless.poll() is not None:break
    if connected:
        for _ in range(5):
            m=len(snap());send("clientlist",1.0)
            tail=snap()[m:]
            if re.search(r"-\s*\d+:",tail):
                clientlist_seen=True;break
        time.sleep(3)
finally:
    if headless and headless.poll() is None:
        headless.terminate()
        try:headless.wait(8)
        except subprocess.TimeoutExpired:headless.kill()
    if headless and headless.stdout:
        try:headless_text+=headless.stdout.read()
        except Exception:pass
    try:send("exit",.5)
    except Exception:pass
    stop=True
    try:
        if server.isalive():server.terminate(force=True)
    except Exception:pass

server_text=snap()
out.with_suffix(".server.txt").write_text(server_text,encoding="utf-8",errors="replace")
out.with_suffix(".client.txt").write_text(headless_text,encoding="utf-8",errors="replace")
report={
 "schema":"qyz.performance.upstream-headless-connect.v1",
 "server_started":server_started,
 "headless_initialization_complete":connected,
 "server_clientlist_seen":clientlist_seen,
 "headless_exit":None if headless is None else headless.poll(),
 "headless_tail":headless_text[-12000:],
 "server_client_lines":[x for x in re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",server_text).splitlines() if re.search(r"client|connected",x,re.I)][-100:],
}
report["pass"]=bool(server_started and connected and clientlist_seen)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
sys.exit(0 if report["pass"] else 2)
