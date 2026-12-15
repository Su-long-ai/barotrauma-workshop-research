#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,pathlib,subprocess,sys
EXPECTED="18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"
if len(sys.argv)<3:raise SystemExit("usage: run_r68_full_licensed_acceptance_local.py <server_root> <r68.sub>")
server=pathlib.Path(sys.argv[1]).resolve();sub=pathlib.Path(sys.argv[2]).resolve()
if hashlib.sha256(sub.read_bytes()).hexdigest()!=EXPECTED:raise SystemExit("R68 SHA mismatch")
base=pathlib.Path(__file__).resolve().parent
out=server/"R68_FULL_LICENSED_ACCEPTANCE";out.mkdir(parents=True,exist_ok=True)
steps=[
 ("dynamic_matrix",[sys.executable,str(base/"run_r68_reused_dynamic_matrix_local.py"),str(server),str(sub)],server/"R68_REUSED_DYNAMIC_MATRIX.json"),
 ("campaign_reload",[sys.executable,str(base/"run_r68_campaign_reload_local.py"),str(server),str(sub),str(out/"campaign_reload")],out/"campaign_reload"/"R68_CAMPAIGN_RELOAD.json"),
 ("g6_transition",[sys.executable,str(base/"run_r68_g6_canonical_local.py"),str(server),str(sub),str(out/"g6")],out/"g6"/"R68_G6_RESULT.json"),
]
rows=[]
for name,cmd,result_path in steps:
    cp=subprocess.run(cmd,cwd=str(server))
    data={}
    if result_path.exists():
        try:data=json.loads(result_path.read_text(encoding="utf-8",errors="replace"))
        except Exception as e:data={"parse_error":repr(e)}
    passed=bool(cp.returncode==0 and (data.get("PASS") is True or data.get("pass") is True))
    rows.append({"name":name,"rc":cp.returncode,"pass":passed,"result_path":str(result_path),"result":data})
summary={"candidate":"R68-SHOULDER-MAINT","sha256":EXPECTED,"environment":"licensed-local","groups":rows,"passed":sum(x["pass"] for x in rows),"total":len(rows),"PASS":all(x["pass"] for x in rows)}
(out/"RESULT.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
raise SystemExit(0 if summary["PASS"] else 2)
