#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)

p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(240,100))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock:buf.append(s)
        except Exception as e:
            with lock:buf.append("\n[reader "+repr(e)+"]\n")
            break
threading.Thread(target=reader,daemon=True).start()

def snap():
    with lock:return "".join(buf)
def clean(s):
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s)
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;r=re.compile(rx,re.I|re.S)
    while time.time()<end and p.isalive():
        if r.search(clean(snap()[start:])):return True
        time.sleep(.25)
    return bool(r.search(clean(snap()[start:])))
def send(cmd,delay=.8):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)

server_started=wait_for(r"Server started",70)
campaign_started=False;round_started=False;selection_confirmed=False;audit_seen=False
if server_started:
    send('sub "[LRSS] D-15歼星舰"',1.5)
    send("gamemode campaign",1.0)
    if wait_for(r"Do you want to start a new campaign",12):
        send("y",.6)
        if wait_for(r"Enter a save name",12):
            send("qyz-fm-g3-econ",1.5)
            campaign_started=wait_for(r"Campaign started!",90)
            round_started=wait_for(r"Round started\.",120)
            selection_confirmed=bool(re.search(r"Selected sub:\s*\[LRSS\]\s+D-15",clean(snap()),re.I))
            if round_started:
                start=len(snap())
                send("qyzmilg3audit",1.0)
                audit_seen=wait_for(r"\[QYZ MIL G3\] SUMMARY",45,start)
    send("exit",1.0)

time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass

text=snap();out.with_suffix(".txt").write_text(text,encoding="utf-8",errors="replace")
lines=clean(text).splitlines()
hard=[x for x in lines if re.search(
    r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception|\[QYZ MIL G3\] EXCEPTION",
    x,re.I)]
pkg_rx=re.compile(
    r"\[QYZ MIL G3\] PKG key=(\S+) prefabs=(\d+) recipePrefabs=(\d+) recipes=(\d+) "
    r"missingIngredients=(\d+) compatibleRecipes=(\d+) priced=(\d+) buyableHere=(\d+) adjustedBuyPositive=(\d+)",re.I)
d15_rx=re.compile(
    r"\[QYZ MIL G3\] D15 sub=(.*?) items=(\d+) fabricators=(\d+) containers=(\d+) "
    r"weaponContainers=(\d+) stores=(\d+) shipAmmo=(\d+) compatibleShipAmmo=(\d+) incompatibleShipAmmo=(\d+)",re.I)
sum_rx=re.compile(r"\[QYZ MIL G3\] SUMMARY pass=(True|False) recipeTotal=(\d+) recipeMissing=(\d+) compatibleShipAmmo=(\d+)",re.I)

packages={}
d15=None;summary=None;fits=[];nofits=[]
for line in lines:
    m=pkg_rx.search(line)
    if m:
        packages[m.group(1).upper()]={
            "prefabs":int(m.group(2)),"recipe_prefabs":int(m.group(3)),"recipes":int(m.group(4)),
            "missing_ingredients":int(m.group(5)),"compatible_recipes":int(m.group(6)),
            "priced":int(m.group(7)),"buyable_here":int(m.group(8)),"adjusted_buy_positive":int(m.group(9))
        }
    m=d15_rx.search(line)
    if m:
        d15={"sub":m.group(1).strip(),"items":int(m.group(2)),"fabricators":int(m.group(3)),
             "containers":int(m.group(4)),"weapon_containers":int(m.group(5)),"stores":int(m.group(6)),
             "ship_ammo":int(m.group(7)),"compatible_ship_ammo":int(m.group(8)),"incompatible_ship_ammo":int(m.group(9))}
    m=sum_rx.search(line)
    if m:
        summary={"plugin_pass":m.group(1).lower()=="true","recipe_total":int(m.group(2)),
                 "recipe_missing":int(m.group(3)),"compatible_ship_ammo":int(m.group(4))}
    if "[QYZ MIL G3] FIT " in line:fits.append(line.strip())
    if "[QYZ MIL G3] NOFIT " in line:nofits.append(line.strip())

expected=set(sys.argv[3].split(",")) if len(sys.argv)>3 else {"EA","SAFS","AA","GUNNERY","AMMOSTORAGE"}
structural_recipe_ok=bool(summary and summary["recipe_total"]>0 and summary["recipe_missing"]==0)
package_surface_ok=expected.issubset(packages) and all(packages[k]["prefabs"]>0 for k in expected)
d15_fit_ok=bool(d15 and d15["fabricators"]>0 and d15["weapon_containers"]>0 and d15["compatible_ship_ammo"]>0)
economy_observed=bool(d15 and d15["stores"]>0)
economy_positive_packages=sorted(k for k,v in packages.items() if v["adjusted_buy_positive"]>0)

report={
 "server_started":server_started,"campaign_started":campaign_started,"round_started":round_started,
 "selection_confirmed":selection_confirmed,"audit_seen":audit_seen,
 "packages":packages,"d15":d15,"summary":summary,
 "fit_lines":fits[-60:],"nofit_lines":nofits[-40:],
 "structural_recipe_runtime_ok":structural_recipe_ok,
 "package_surface_ok":package_surface_ok,
 "d15_fit_ok":d15_fit_ok,
 "economy_observed":economy_observed,
 "economy_positive_packages":economy_positive_packages,
 "expected_packages":sorted(expected),
 "hard_errors":hard[-200:]
}
report["pass"]=bool(server_started and campaign_started and round_started and selection_confirmed and audit_seen
                    and summary and summary["plugin_pass"] and structural_recipe_ok and package_surface_ok
                    and d15_fit_ok and economy_observed and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k not in {"fit_lines","nofit_lines"}},ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
