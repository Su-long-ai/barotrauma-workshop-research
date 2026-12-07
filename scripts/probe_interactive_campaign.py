import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
cmd=str(root/"DedicatedServer.exe")
p=PtyProcess.spawn(cmd,cwd=str(root),dimensions=(180,60))
buf=[];lock=threading.Lock();stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(4096)
            if s:
                with lock:buf.append(s)
        except Exception as e:
            with lock:buf.append("\n[PTY reader ended: "+repr(e)+"]\n")
            break

t=threading.Thread(target=reader,daemon=True);t.start()
def wait(s):time.sleep(s)
def send(s,delay=2.5):
    with lock:buf.append("\n>>> "+s+"\n")
    try:p.write(s+"\r\n")
    except Exception as e:
        with lock:buf.append("\n[PTY write failed: "+repr(e)+"]\n")
    wait(delay)

wait(12)
# Campaign setup is a two-question console wizard:
# 1) start new campaign? -> Y
# 2) save name -> qyz-world-ci
for c,w in [
    ("gameversion",2),
    ("sub Azimuth",2),
    ("gamemode campaign",2),
    ("y",2),
    ("qyz-world-ci",35),
    ("campaigninfo",5),
]:
    if p.isalive():send(c,w)

# End the generated initial round, then verify that the campaign object still exists.
if p.isalive():
    send("endgame",8)
    send("campaigninfo",5)
    send("exit",3)
wait(2);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
signals={
 "server_started":any("server started" in x.lower() for x in lines),
 "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:20],
 "commands":[x for x in lines if x.startswith(">>> ")],
 "campaign_started":any("Campaign started!" in x for x in lines),
 "round_started":any("Round started." in x for x in lines),
 "campaign_info_lines":[x for x in lines if re.search(r"campaign|current location|bank:|destination|money|credits",x,re.I)][-300:],
 "new_wrecks_cn_lines":[x for x in lines if "[QYZ New Wrecks CN]" in x][-100:],
 "msw_lines":[x for x in lines if re.search(r"movablewrecks|sellablewrecks|unlockedwrecks|Movable and Sellable",x,re.I)][-160:],
 "thalamus_lines":[x for x in lines if re.search(r"Thalamus",x,re.I)][-120:],
 "errors":[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)][-220:],
 "tail":lines[-320:]
}
(out.with_suffix(".json")).write_text(json.dumps(signals,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(signals,ensure_ascii=True,indent=2))
