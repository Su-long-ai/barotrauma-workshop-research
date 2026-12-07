import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
cmd=str(root/"DedicatedServer.exe")
p=PtyProcess.spawn(cmd,cwd=str(root),dimensions=(160,60))
buf=[]
lock=threading.Lock()
stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(4096)
            if s:
                with lock: buf.append(s)
        except Exception as e:
            with lock: buf.append("\n[PTY reader ended: "+repr(e)+"]\n")
            break

t=threading.Thread(target=reader,daemon=True)
t.start()

def wait(seconds):
    time.sleep(seconds)

def send(s,delay=2.5):
    with lock: buf.append("\n>>> "+s+"\n")
    try: p.write(s+"\r\n")
    except Exception as e:
        with lock: buf.append("\n[PTY write failed: "+repr(e)+"]\n")
    wait(delay)

wait(12)
commands=[
  ("gameversion",2),
  ("help gamemode",2),
  ("help startgame",2),
  ("gamemode campaign",3),
  ("campaigninfo",2),
  ("sub Azimuth",2),
  ("startgame",20),
  ("campaigninfo",4),
  ("campaigndestination 1",3),
  ("campaigninfo",3),
]
for c,w in commands:
    if p.isalive(): send(c,w)
if p.isalive():
    send("endgame",4)
    send("exit",3)
wait(2)
stop=True
try:
    if p.isalive(): p.terminate(force=True)
except Exception: pass
t.join(timeout=3)
with lock: text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
signals={
 "server_started": any("server started" in x.lower() for x in lines),
 "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:20],
 "commands":[x for x in lines if x.startswith(">>> ")],
 "campaign_words":[x for x in lines if re.search(r"campaign|round|level|startgame|gamemode|destination",x,re.I)][-300:],
 "errors":[x for x in lines if re.search(r"error|exception|failed|cannot|can't|not available|only be executed|no campaign|no clients|no players|unknown command",x,re.I)][-220:],
 "tail":lines[-300:]
}
(out.with_suffix(".json")).write_text(json.dumps(signals,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(signals,ensure_ascii=True,indent=2))
