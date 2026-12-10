#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
sub_name=sys.argv[3] if len(sys.argv)>3 else "Black_Jackson_Revenge"
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(240,90))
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
    with lock:return "".join(buf)

def wait_for(rx,timeout=90,start=0):
    pat=re.compile(rx,re.I); end=time.time()+timeout
    while time.time()<end and p.isalive():
        if pat.search(snap()[start:]): return True
        time.sleep(.25)
    return bool(pat.search(snap()[start:]))

def send(cmd,delay=.8):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)

started=wait_for(r"Server started",180)
round_started=False
if started:
    send('sub "'+sub_name.replace('"','\\\"')+'"',1.2)
    send("gamemode campaign",.8)
    wait_for(r"Do you want to start a new campaign",15);send("y",.5)
    wait_for(r"Enter a save name",15);send("qyz-mcfe-cn-runtime",1)
    pos=len(snap())
    round_started=wait_for(r"Round started\.",120,pos)
    if round_started:
        wait_for(r"\[QYZ MCFE CN\] residual targeted ItemLabels=",25,pos)
    send("exit",1)

time.sleep(1); stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
text=snap(); out.with_suffix(".txt").write_text(text,encoding="utf-8",errors="replace")
clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text)
lines=clean.splitlines()
loaded=[x for x in lines if "[QYZ MCFE CN] runtime support loaded v1.1" in x]
patched=[x for x in lines if "[QYZ MCFE CN] patched ItemLabels=" in x]
residual=[x for x in lines if "[QYZ MCFE CN] residual targeted ItemLabels=" in x]
circuit_patched=[x for x in lines if "[QYZ MCFE CN] patched CircuitBox labels=" in x]
circuit_residual=[x for x in lines if "[QYZ MCFE CN] residual targeted CircuitBox labels=" in x]
selected=[x for x in lines if "Selected sub:" in x]
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Compilation failed|error CS\d{4}|MoonSharp.*Exception|\[Lua.*ERROR",x,re.I)]

patched_total=0
for x in patched:
    m=re.search(r"cumulative=(\d+)",x)
    if m:patched_total=max(patched_total,int(m.group(1)))
residual_count=None
for x in residual:
    m=re.search(r"residual targeted ItemLabels=(\d+)",x)
    if m:residual_count=int(m.group(1))

circuit_patched_total=0
for x in circuit_patched:
    m=re.search(r"cumulative=(\d+)",x)
    if m:circuit_patched_total=max(circuit_patched_total,int(m.group(1)))
circuit_residual_count=None
for x in circuit_residual:
    m=re.search(r"residual targeted CircuitBox labels=(\d+)",x)
    if m:circuit_residual_count=int(m.group(1))

report={
 "schema":"qyz.mcfe-cn-runtime.v1",
 "submarine":sub_name,
 "server_started":started,
 "round_started":round_started,
 "selected_lines":selected[-20:],
 "support_loaded":bool(loaded),
 "patched_cumulative":patched_total,
 "residual_targeted":residual_count,
 "loaded_lines":loaded[-10:],
 "patched_lines":patched[-20:],
 "residual_lines":residual[-10:],
 "circuit_patched_cumulative":circuit_patched_total,
 "circuit_residual_targeted":circuit_residual_count,
 "circuit_patched_lines":circuit_patched[-20:],
 "circuit_residual_lines":circuit_residual[-10:],
 "hard_errors":hard[-200:]
}
report["pass"]=bool(started and round_started and report["support_loaded"] and patched_total>0 and residual_count==0 and circuit_patched_total>0 and circuit_residual_count==0 and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
