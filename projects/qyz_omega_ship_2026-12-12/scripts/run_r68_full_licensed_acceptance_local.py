#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,pathlib,subprocess,sys

EXPECTED="18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"
if len(sys.argv)<3:
    raise SystemExit("usage: run_r68_full_licensed_acceptance_local.py <server_root> <r68.sub>")

server=pathlib.Path(sys.argv[1]).resolve()
sub=pathlib.Path(sys.argv[2]).resolve()
if hashlib.sha256(sub.read_bytes()).hexdigest()!=EXPECTED:
    raise SystemExit("R68 SHA mismatch")

base=pathlib.Path(__file__).resolve().parent
out=server/"R68_FULL_LICENSED_ACCEPTANCE"
out.mkdir(parents=True,exist_ok=True)

cfg=server/"config_player.xml"
settings=server/"serversettings.xml"
cfg_before=cfg.read_bytes() if cfg.exists() else None
settings_before=settings.read_bytes() if settings.exists() else None

steps=[
    ("dynamic_matrix",
     [sys.executable,str(base/"run_r68_reused_dynamic_matrix_local.py"),str(server),str(sub)],
     server/"R68_REUSED_DYNAMIC_MATRIX.json"),
    ("campaign_reload",
     [sys.executable,str(base/"run_r68_campaign_reload_local.py"),str(server),str(sub),str(out/"campaign_reload")],
     out/"campaign_reload"/"R68_CAMPAIGN_RELOAD.json"),
    ("g6_transition",
     [sys.executable,str(base/"run_r68_g6_canonical_local.py"),str(server),str(sub),str(out/"g6")],
     out/"g6"/"R68_G6_RESULT.json"),
]

rows=[]
try:
    for name,cmd,result_path in steps:
        cp=subprocess.run(cmd,cwd=str(server))
        data={}
        if result_path.exists():
            try:
                data=json.loads(result_path.read_text(encoding="utf-8",errors="replace"))
            except Exception as e:
                data={"parse_error":repr(e)}
        passed=bool(cp.returncode==0 and (data.get("PASS") is True or data.get("pass") is True))
        rows.append({
            "name":name,
            "rc":cp.returncode,
            "pass":passed,
            "result_path":str(result_path),
            "result":data,
        })
finally:
    if cfg_before is not None:
        cfg.write_bytes(cfg_before)
    else:
        try: cfg.unlink()
        except FileNotFoundError: pass
    if settings_before is not None:
        settings.write_bytes(settings_before)
    else:
        try: settings.unlink()
        except FileNotFoundError: pass

dynamic_tests=[]
if rows and rows[0]["name"]=="dynamic_matrix":
    dynamic_tests=rows[0]["result"].get("tests",[]) if isinstance(rows[0]["result"],dict) else []

leaf_gates=[
    {
        "name":x.get("probe","dynamic_probe"),
        "pass":x.get("pass") is True,
        "source_group":"dynamic_matrix",
    }
    for x in dynamic_tests
]
for row in rows[1:]:
    leaf_gates.append({
        "name":row["name"],
        "pass":row["pass"],
        "source_group":row["name"],
    })

summary={
    "candidate":"R68-SHOULDER-MAINT",
    "sha256":EXPECTED,
    "environment":"licensed-local",
    "groups":rows,
    "group_passed":sum(x["pass"] for x in rows),
    "group_total":len(rows),
    "core_gates":leaf_gates,
    "core_gate_passed":sum(x["pass"] for x in leaf_gates),
    "core_gate_total":len(leaf_gates),
    "expected_core_gate_total":12,
    "PASS":(
        all(x["pass"] for x in rows)
        and len(leaf_gates)==12
        and all(x["pass"] for x in leaf_gates)
    ),
}
(out/"RESULT.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
raise SystemExit(0 if summary["PASS"] else 2)
