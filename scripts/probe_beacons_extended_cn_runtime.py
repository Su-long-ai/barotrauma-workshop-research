import pathlib,time,json,re,sys,threading
from winpty import PtyProcess
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True)
seeds=[f"QYZ-BEACONS-CN-V1-{i}" for i in range(1,13)]
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(200,70))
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
time.sleep(12);send("sub Azimuth",2)
for seed in seeds:
    if not p.isalive():break
    send("seed "+seed,1);send("startgame",38);send("endgame",6)
if p.isalive():send("exit",2)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()

audit=[]
patch_counts=[]
cumulative=[]
for x in lines:
    m=re.search(r"\\[QYZ BEACONS CN\\] patched ItemLabel count=(\\d+) cumulative=(\\d+)",x)
    if m:
        patch_counts.append(int(m.group(1)));cumulative.append(int(m.group(2)))
    m=re.search(r"\\[QYZ BEACONS CN\\] target labels observed=(\\d+) residual=(\\d+) cumulative=(\\d+)",x)
    if m:
        audit.append({"observed":int(m.group(1)),"residual":int(m.group(2)),"cumulative":int(m.group(3))})
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\\[Lua.*ERROR",x,re.I)]
report={
 "schema":"qyz.beacons-extended-cn-runtime.v2",
 "seeds":seeds,
 "rounds_started":sum("Round started." in x for x in lines),
 "beacons_loaded":any("Loading content package Beacons Extended" in x for x in lines),
 "luacs_loaded":any("Loading content package LuaCsForBarotrauma" in x for x in lines),
 "support_loaded":any(re.search(r"\\[QYZ BEACONS CN\\] runtime support loaded v\\d+(?:\\.\\d+)*",x) for x in lines),
 "patch_sweeps":len(patch_counts),
 "patch_counts":patch_counts,
 "max_cumulative":max(cumulative or [0]),
 "audit_samples":len(audit),
 "max_observed":max([a["observed"] for a in audit] or [0]),
 "max_residual":max([a["residual"] for a in audit] or [0]),
 "audit":audit,
 "severe":severe
}
report["runtime_stability_pass"]=all([
 report["rounds_started"]==len(seeds),
 report["beacons_loaded"],
 report["luacs_loaded"],
 report["support_loaded"],
 report["patch_sweeps"]>=len(seeds),
 report["audit_samples"]==len(seeds),
 report["max_residual"]==0,
 not severe
])
# A stable run with zero naturally spawned target labels proves lifecycle safety only.
# It does NOT prove that any of the eight exact target instances was translated.
report["semantic_target_hit"]=report["max_cumulative"]>0
report["semantic_target_hit_count"]=report["max_cumulative"]
report["translation_semantics_proven"]=bool(report["runtime_stability_pass"] and report["semantic_target_hit"])
report["pass"]=report["runtime_stability_pass"]
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
