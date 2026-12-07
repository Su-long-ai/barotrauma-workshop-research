import pathlib,time,json,re,sys
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
cmd=str(root/"DedicatedServer.exe")
p=PtyProcess.spawn(cmd,cwd=str(root),dimensions=(160,60))
buf=[]
def pump(seconds):
    end=time.time()+seconds
    while time.time()<end and p.isalive():
        try:
            s=p.read(4096)
            if s: buf.append(s)
        except Exception:
            time.sleep(0.1)
def send(s,wait=2.5):
    p.write(s+"\r\n");buf.append("\n>>> "+s+"\n");pump(wait)

pump(12)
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
pump(3)
try:
    p.terminate(force=True)
except Exception: pass
text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
signals={
 "server_started": "Server started" in text,
 "campaign_words": [x for x in text.splitlines() if re.search(r"campaign|round|level|startgame|gamemode|destination",x,re.I)][-240:],
 "errors":[x for x in text.splitlines() if re.search(r"error|exception|failed|cannot|can't|not available|only be executed|no campaign|no clients|no players",x,re.I)][-180:],
 "tail":text.splitlines()[-240:]
}
(out.with_suffix(".json")).write_text(json.dumps(signals,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(signals,ensure_ascii=True,indent=2))
