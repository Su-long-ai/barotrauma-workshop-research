import json,os,pathlib,re,subprocess,sys,threading,time
from winpty import PtyProcess

server_root=pathlib.Path(sys.argv[1])
client_root=pathlib.Path(sys.argv[2])
out=pathlib.Path(sys.argv[3])
out.parent.mkdir(parents=True,exist_ok=True)

server=PtyProcess.spawn(str(server_root/"DedicatedServer.exe"),cwd=str(server_root),dimensions=(200,80))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and server.isalive():
        try:
            s=server.read(4096)
            if s:
                with lock:buf.append(s)
        except Exception as e:
            with lock:buf.append("\n[server-reader "+repr(e)+"]\n")
            break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;p=re.compile(rx,re.I)
    while time.time()<end and server.isalive():
        if p.search(snap()[start:]):return True
        time.sleep(.25)
    return bool(p.search(snap()[start:]))
def send(cmd,delay=1.0):
    with lock:buf.append("\n>>> "+cmd+"\n")
    server.write(cmd+"\r\n");time.sleep(delay)

server_started=wait_for(r"Server started",60)
client=None
connected=False
client_exit=None
client_log_candidates=[]
if server_started:
    exe=client_root/"Barotrauma.exe"
    if not exe.exists():
        exes=list(client_root.rglob("Barotrauma.exe"))
        if len(exes)!=1: raise SystemExit("Barotrauma.exe not uniquely found: "+repr(exes[:10]))
        exe=exes[0]
    env=os.environ.copy()
    env["SDL_AUDIODRIVER"]="dummy"
    env["FNA_AUDIO_DISABLE_SOUND"]="1"
    args=[str(exe),"-connect","QYZ G6 Probe","127.0.0.1:27015","-username","QYZBOT"]
    start=len(snap())
    client=subprocess.Popen(args,cwd=str(exe.parent),env=env)
    deadline=time.time()+100
    while time.time()<deadline and server.isalive():
        send("clientlist",0.8)
        s=snap()[start:]
        if re.search(r"QYZBOT|joined.*QYZBOT|client.*QYZBOT",s,re.I):
            connected=True;break
        if client.poll() is not None:
            client_exit=client.returncode;break
        time.sleep(1.2)
    if client_exit is None and client.poll() is not None:client_exit=client.returncode
    for pattern in ["crashreport*.log","DebugConsoleLogs/*.txt","DebugConsoleLogs/*.log","*.log"]:
        client_log_candidates += [str(q) for q in exe.parent.glob(pattern)]
    copied=[]
    for q in sorted(set(client_log_candidates)):
        try:
            src=pathlib.Path(q)
            dst=out.parent/("CLIENT_"+src.name)
            dst.write_bytes(src.read_bytes())
            copied.append(str(dst))
        except Exception:
            pass
    if client.poll() is None:
        client.terminate()
        try: client.wait(10)
        except subprocess.TimeoutExpired: client.kill()
    send("exit",1.0)

time.sleep(1);stop=True
try:
    if server.isalive():server.terminate(force=True)
except Exception:pass
text=snap()
(out.with_suffix(".server.txt")).write_text(text,encoding="utf-8",errors="replace")
clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text)
lines=clean.splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|Compilation failed|error CS\d{4}",x,re.I)]
report={
 "server_started":server_started,
 "client_connected":connected,
 "client_exit_before_connect":client_exit,
 "client_log_candidates":client_log_candidates[-50:],
 "copied_client_logs":copied if server_started else [],
 "server_match_lines":[x for x in lines if re.search(r"QYZBOT|JoinedServer|clients",x,re.I)][-100:],
 "hard_errors":hard[-100:],
 "pass":bool(server_started and connected and not hard)
}
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
