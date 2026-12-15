from __future__ import annotations
import json,pathlib,subprocess,sys
ROOT=pathlib.Path(r"D:\qyz_r25_server_iso")
runtime="QYZ_OMEGA_R65C_RUNTIME"; subname="乾元·极 [R65C Z1+Z5 CLEARANCE]"
route_template=(ROOT/"barotrauma_qyz_r61_route_fresh_one.lua").read_text(encoding="utf-8")
svc_template=(ROOT/"barotrauma_qyz_r64_d5_service.lua").read_text(encoding="utf-8")
def run(probe,src,wait=75):
 p=ROOT/"LocalMods"/probe;(p/"Lua"/"Autorun").mkdir(parents=True,exist_ok=True)
 (p/"Lua"/"Autorun"/"probe.lua").write_text(src,encoding="utf-8")
 (p/"filelist.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n'
 f'<contentpackage name="{probe}" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">'
 '<Dependency identifier="luacs" names="LuaCsForBarotrauma" ids="2559634234" isoptional="False" order="Below" />'
 '<Other file="%ModDir%/Lua/Autorun/probe.lua" /></contentpackage>\n',encoding="utf-8")
 cp=subprocess.run([sys.executable,str(ROOT/"barotrauma_local_probe_runner_v2.py"),runtime,probe,subname,str(wait),"DONE=true"],cwd=ROOT,text=True,capture_output=True,encoding="utf-8",errors="replace",timeout=180)
 rep=ROOT/f"{probe}_{runtime}_v2_report.json"; d=json.loads(rep.read_text(encoding="utf-8")) if rep.exists() else {}
 result=d.get("result",""); pv=None
 for line in result.splitlines():
  if line.startswith("PASS="): pv=line.split("=",1)[1].strip().lower()=="true"
 return {"probe":probe,"rc":cp.returncode,"done":d.get("done"),"pass":pv,"result":result}

rows=[]
for i in range(1,17):
 src=route_template.replace("__ROOT__",f"LocalMods/QYZ_R65C_ROUTE_{i}").replace("__ROUTE_INDEX__",str(i))
 row=run(f"QYZ_R65C_ROUTE_{i}",src,75);rows.append(row);print(json.dumps({k:row[k] for k in ("probe","rc","done","pass")},ensure_ascii=False),flush=True)
 (ROOT/"R65C_ROUTE16_LOCAL.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
for i in range(1,7):
 src=svc_template.replace("__ROOT__",f"LocalMods/QYZ_R65C_SERVICE_{i}").replace("__ROUTE_INDEX__",str(i))
 row=run(f"QYZ_R65C_SERVICE_{i}",src,55);rows.append(row);print(json.dumps({k:row[k] for k in ("probe","rc","done","pass")},ensure_ascii=False),flush=True)
 (ROOT/"R65C_ROUTE16_SERVICE6_LOCAL.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
