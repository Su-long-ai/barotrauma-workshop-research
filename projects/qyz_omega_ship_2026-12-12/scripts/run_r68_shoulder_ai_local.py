#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,pathlib,shutil,subprocess,sys

EXPECTED="18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"

if len(sys.argv)<3:
    raise SystemExit("usage: run_r68_shoulder_ai_local.py <server_root> <r68.sub>")

server=pathlib.Path(sys.argv[1]).resolve()
src=pathlib.Path(sys.argv[2]).resolve()
if hashlib.sha256(src.read_bytes()).hexdigest()!=EXPECTED:
    raise SystemExit("R68 SHA mismatch")

runner=server/"barotrauma_local_probe_runner_v2.py"
if not runner.exists():
    raise SystemExit(f"missing existing local runner: {runner}")

runtime=server/"LocalMods"/"QYZ_OMEGA_R68_RUNTIME"
runtime.mkdir(parents=True,exist_ok=True)
shutil.copy2(src,runtime/"QYZ-OMEGA-RUNTIME_R68.sub")
(runtime/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R68 Runtime" corepackage="false" modversion="R68" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R68.sub" />'
    '</contentpackage>\n',
    encoding="utf-8"
)

repo_probe=pathlib.Path(__file__).resolve().parents[1]/"probes"/"QYZ_OMEGA_R68_SHOULDER_AI"
dst_probe=server/"LocalMods"/"QYZ_OMEGA_R68_SHOULDER_AI"
if dst_probe.exists():shutil.rmtree(dst_probe)
shutil.copytree(repo_probe,dst_probe)

cmd=[
    sys.executable,str(runner),
    "QYZ_OMEGA_R68_RUNTIME",
    "QYZ_OMEGA_R68_SHOULDER_AI",
    "乾元·极 [R68 SHOULDER MAINT]",
    "80",
    "DONE=true",
]
cp=subprocess.run(cmd,cwd=server)
report=server/"QYZ_OMEGA_R68_SHOULDER_AI_QYZ_OMEGA_R68_RUNTIME_v2_report.json"
data=json.loads(report.read_text(encoding="utf-8",errors="replace")) if report.exists() else {}
result=data.get("result","")
passed=(
    cp.returncode==0
    and data.get("server_started") is True
    and data.get("round_started") is True
    and "PASS=true" in result
    and "case1_success=true" in result
    and "case2_success=true" in result
)
out={
    "candidate":"R68-SHOULDER-MAINT",
    "sha256":EXPECTED,
    "runner_rc":cp.returncode,
    "server_started":data.get("server_started"),
    "round_started":data.get("round_started"),
    "probe_result":result,
    "PASS":passed,
}
(server/"R68_SHOULDER_AI_ACCEPTANCE.json").write_text(
    json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8"
)
print(json.dumps(out,ensure_ascii=False,indent=2))
raise SystemExit(0 if passed else 2)
