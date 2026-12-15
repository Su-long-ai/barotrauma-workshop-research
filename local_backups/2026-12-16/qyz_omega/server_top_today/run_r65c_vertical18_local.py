from __future__ import annotations
import json,pathlib,subprocess,sys

ROOT=pathlib.Path(r"D:\qyz_r25_server_iso")
TEMPLATE=(ROOT/"barotrauma_qyz_r64_vertical_edge.lua").read_text(encoding="utf-8")
runtime="QYZ_OMEGA_R65C_RUNTIME"; subname="乾元·极 [R65C Z1+Z5 CLEARANCE]"
summary=[]
for edge in range(1,19):
    probe=f"QYZ_R65C_VEDGE_{edge}"
    p=ROOT/"LocalMods"/probe
    (p/"Lua"/"Autorun").mkdir(parents=True,exist_ok=True)
    lua=TEMPLATE.replace("__ROOT__",f"LocalMods/{probe}").replace("__EDGE_INDEX__",str(edge))
    (p/"Lua"/"Autorun"/"probe.lua").write_text(lua,encoding="utf-8")
    (p/"filelist.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<contentpackage name="{probe}" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">'
        '<Dependency identifier="luacs" names="LuaCsForBarotrauma" ids="2559634234" isoptional="False" order="Below" />'
        '<Other file="%ModDir%/Lua/Autorun/probe.lua" />'
        '</contentpackage>\n',encoding="utf-8")
    cp=subprocess.run([sys.executable,str(ROOT/"barotrauma_local_probe_runner_v2.py"),runtime,probe,subname,"45","DONE=true"],
                      cwd=ROOT,text=True,capture_output=True,encoding="utf-8",errors="replace",timeout=150)
    rep=ROOT/f"{probe}_{runtime}_v2_report.json"; data={}
    if rep.exists():
        try:data=json.loads(rep.read_text(encoding="utf-8"))
        except:pass
    result=data.get("result",""); passv=None
    for line in result.splitlines():
        if line.startswith("PASS="):passv=line.split("=",1)[1].strip().lower()=="true"
    row={"edge":edge,"runner_rc":cp.returncode,"done":data.get("done"),"pass":passv,"result":result}
    summary.append(row)
    print(json.dumps({k:row[k] for k in ("edge","runner_rc","done","pass")},ensure_ascii=False),flush=True)
    (ROOT/"R65C_VERTICAL18_LOCAL.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
