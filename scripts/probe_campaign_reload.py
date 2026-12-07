import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(180,60))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(4096)
            if s:
                with lock:buf.append(s)
        except Exception:break
t=threading.Thread(target=reader,daemon=True);t.start()
def send(s,delay):
    with lock:buf.append("\n>>> "+s+"\n")
    p.write(s+"\r\n");time.sleep(delay)

time.sleep(12)
for c,w in [
    ("gamemode campaign",2),
    ("n",2),
    ("0",15),
    ("campaigninfo",5),
    ("exit",3),
]:
    if p.isalive():send(c,w)
time.sleep(2);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
report={
 "server_started":any("server started" in x.lower() for x in lines),
 "saved_campaigns_prompt":any("Saved campaigns:" in x for x in lines),
 "load_failed":any("Failed to load the campaign" in x for x in lines),
 "campaign_status":any("CAMPAIGN STATUS" in x for x in lines),
 "current_location":[x for x in lines if "Current location:" in x][-20:],
 "support_loaded":any("[QYZ New Wrecks CN] runtime support loaded" in x for x in lines),
 "errors":[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)][-200:],
 "tail":lines[-260:]
}
report["pass"]=all([report["server_started"],report["saved_campaigns_prompt"],not report["load_failed"],report["campaign_status"],report["current_location"],report["support_loaded"],not report["errors"]])
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
