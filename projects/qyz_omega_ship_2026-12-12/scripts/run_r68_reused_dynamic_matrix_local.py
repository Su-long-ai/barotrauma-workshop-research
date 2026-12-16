#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,pathlib,shutil,subprocess,sys

EXPECTED="18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"
if len(sys.argv)<3:
    raise SystemExit("usage: run_r68_reused_dynamic_matrix_local.py <server_root> <r68.sub>")
server=pathlib.Path(sys.argv[1]).resolve();sub=pathlib.Path(sys.argv[2]).resolve()
if hashlib.sha256(sub.read_bytes()).hexdigest()!=EXPECTED:raise SystemExit("R68 SHA mismatch")
repo_root=pathlib.Path(__file__).resolve().parents[1]
runner=repo_root/"scripts"/"local_probe_runner_r68.py"

runtime=server/"LocalMods"/"QYZ_OMEGA_R68_RUNTIME"
runtime.mkdir(parents=True,exist_ok=True)
shutil.copy2(sub,runtime/"QYZ-OMEGA-RUNTIME_R68.sub")
(runtime/"filelist.xml").write_text(
 '<?xml version="1.0" encoding="utf-8"?>\n'
 '<contentpackage name="QYZ OMEGA R68 Runtime" corepackage="false" modversion="R68" gameversion="1.15.38.1">'
 '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R68.sub" />'
 '</contentpackage>\n',encoding="utf-8")

tests=[
 ("QYZ_OMEGA_R68_SHOULDER_AI",0,80,"PASS="),
 ("QYZ_OMEGA_R68_MOBILITY",0,110,"PASS="),
 ("QYZ_OMEGA_R68_WEAPON16",1,275,"PASS="),
 ("QYZ_OMEGA_R38_NATIVE_AI_PROBE",6,70,"PASS="),
 ("QYZ_OMEGA_R40_COMPOUND_CLEAN_PROBE",6,145,"PASS="),
 ("QYZ_OMEGA_R41_SEVERE_BREACH_AI_PROBE",6,80,"PASS="),
 ("QYZ_OMEGA_R68_D5_PUMPS8",0,150,"DONE=true"),
 ("QYZ_OMEGA_R68_COOLING90",0,105,"DONE=true"),
 ("QYZ_OMEGA_R68_DRAINAGE90",0,112,"DONE=true"),
 ("QYZ_OMEGA_R68_POWER_STORAGE_REPAIR",0,95,"DONE=true"),
]
rows=[]
for probe,bots,wait,token in tests:
    src=repo_root/"probes"/probe;dst=server/"LocalMods"/probe
    if dst.exists():shutil.rmtree(dst)
    shutil.copytree(src,dst)
    cp=subprocess.run([
        sys.executable,str(runner),str(server),
        "QYZ_OMEGA_R68_RUNTIME",probe,"乾元·极 [R68 SHOULDER MAINT]",
        str(bots),str(wait),token,
    ],cwd=server)
    rep=server/f"{probe}_QYZ_OMEGA_R68_RUNTIME_r68_report.json"
    data=json.loads(rep.read_text(encoding="utf-8",errors="replace")) if rep.exists() else {}
    result=data.get("result","")
    passed=(
        cp.returncode==0 and data.get("server_started") is True and
        data.get("round_started") is True and "PASS=true" in result
    )
    rows.append({"probe":probe,"rc":cp.returncode,"pass":passed,"result":result})

summary={
    "candidate":"R68-SHOULDER-MAINT",
    "sha256":EXPECTED,
    "matrix":"licensed-local-complete-core-plus-power-storage-outliers",
    "tests":rows,
    "passed":sum(x["pass"] for x in rows),
    "total":len(rows),
    "PASS":all(x["pass"] for x in rows),
}
(server/"R68_REUSED_DYNAMIC_MATRIX.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
raise SystemExit(0 if summary["PASS"] else 2)
