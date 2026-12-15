from __future__ import annotations
import json,pathlib,subprocess,sys
ROOT=pathlib.Path(r"D:\qyz_r25_server_iso")
T=(ROOT/"barotrauma_qyz_r64_vertical_edge.lua").read_text(encoding="utf-8")
runtime="QYZ_OMEGA_R65C_RUNTIME"; subname="乾元·极 [R65C Z1+Z5 CLEARANCE]"
edges=[2,4,13,14,15,16,17,18]
rows=[]
for edge in edges:
 p=ROOT/"LocalMods"/f"QYZ_R65C_FRESH_VEDGE_{edge}"
 (p/"Lua"/"Autorun").mkdir(parents=True,exist_ok=True)
 src=T.replace("__ROOT__",f"LocalMods/QYZ_R65C_FRESH_VEDGE_{edge}").replace("__EDGE_INDEX__",str(edge))
 (p/"Lua"/"Autorun"/"probe.lua").write_text(src,encoding="utf-8")
 (p/"filelist.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n'
 f'<contentpackage name="QYZ_R65C_FRESH_VEDGE_{edge}" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">'
 '<Dependency identifier="luacs" names="LuaCsForBarotrauma" ids="2559634234" isoptional="False" order="Below" />'
 '<Other file="%ModDir%/Lua/Autorun/probe.lua" /></contentpackage>\n',encoding="utf-8")
 cp=subprocess.run([sys.executable,str(ROOT/"barotrauma_local_probe_runner_v2.py"),runtime,f"QYZ_R65C_FRESH_VEDGE_{edge}",subname,"45","DONE=true"],cwd=ROOT,text=True,capture_output=True,encoding="utf-8",errors="replace",timeout=150)
 rep=ROOT/f"QYZ_R65C_FRESH_VEDGE_{edge}_{runtime}_v2_report.json"; d=json.loads(rep.read_text(encoding="utf-8")) if rep.exists() else {}
 result=d.get("result",""); pv=None
 for line in result.splitlines():
  if line.startswith("PASS="):pv=line.split("=",1)[1].strip().lower()=="true"
 row={"edge":edge,"rc":cp.returncode,"done":d.get("done"),"pass":pv,"result":result};rows.append(row)
 print(json.dumps({k:row[k] for k in ("edge","rc","done","pass")},ensure_ascii=False),flush=True)
 (ROOT/"R65C_FRESH_AFFECTED8.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
