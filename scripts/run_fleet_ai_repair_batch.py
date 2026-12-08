#!/usr/bin/env python3
import argparse,json,pathlib,subprocess,sys
ap=argparse.ArgumentParser()
ap.add_argument("--root",required=True);ap.add_argument("--config",required=True);ap.add_argument("--out",required=True)
ap.add_argument("--observe-seconds",type=int,default=75)
a=ap.parse_args()
cfg=json.loads(pathlib.Path(a.config).read_text(encoding="utf-8"))
out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
rows=[]
for ship in cfg["ships"]:
    d=out/ship["key"];d.mkdir(parents=True,exist_ok=True)
    result=d/"RESULT.json"
    cp=subprocess.run([
      sys.executable,"scripts/probe_fleet_ai_repair.py",a.root,str(result),
      ship["submarine"],ship["path_token"],str(a.observe_seconds)
    ])
    rec=None
    if result.exists():
        rec=json.loads(result.read_text(encoding="utf-8"))
    rows.append({"key":ship["key"],"submarine":ship["submarine"],"returncode":cp.returncode,"result":rec,"pass":bool(cp.returncode==0 and rec and rec.get("pass"))})
final={"schema":cfg["schema"],"ships":rows,"pass":len(rows)==len(cfg["ships"]) and all(x["pass"] for x in rows)}
(out/"RESULT.json").write_text(json.dumps(final,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"pass":final["pass"],"ships":[{"key":x["key"],"pass":x["pass"],"target":(x["result"] or {}).get("target_prefab"),"growth":(x["result"] or {}).get("condition_growth")} for x in rows]},ensure_ascii=True,indent=2))
if not final["pass"]:sys.exit(2)
