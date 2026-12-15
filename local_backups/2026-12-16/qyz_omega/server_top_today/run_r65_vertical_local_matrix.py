from __future__ import annotations
import json, pathlib, subprocess, sys, time

ROOT=pathlib.Path(r"D:\qyz_r25_server_iso")
TEMPLATE=(ROOT/"barotrauma_qyz_r64_vertical_edge.lua").read_text(encoding="utf-8")

cases=[
    ("R65A","QYZ_OMEGA_R65A_RUNTIME","乾元·极 [R65A Z1 CLEARANCE]",[1,2,3,4,5,6]),
    ("R65B","QYZ_OMEGA_R65B_RUNTIME","乾元·极 [R65B Z5 CLEARANCE]",[13,14,15,16,17,18]),
]
summary=[]
for label,runtime,subname,edges in cases:
    for edge in edges:
        probe=f"QYZ_{label}_VEDGE_{edge}"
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
        cmd=[sys.executable,str(ROOT/"barotrauma_local_probe_runner_v2.py"),runtime,probe,subname,"45","DONE=true"]
        cp=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True,encoding="utf-8",errors="replace",timeout=150)
        rep=ROOT/f"{probe}_{runtime}_v2_report.json"
        data={}
        if rep.exists():
            try:data=json.loads(rep.read_text(encoding="utf-8"))
            except Exception:pass
        result=data.get("result","")
        passv=None
        for line in result.splitlines():
            if line.startswith("PASS="): passv=line.split("=",1)[1].strip().lower()=="true"
        row={"candidate":label,"edge":edge,"runner_rc":cp.returncode,"done":data.get("done"),"pass":passv,"result":result}
        summary.append(row)
        print(json.dumps({k:row[k] for k in ("candidate","edge","runner_rc","done","pass")},ensure_ascii=False),flush=True)
        (ROOT/"R65_VERTICAL_LOCAL_MATRIX.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print("FINAL")
print(json.dumps(summary,ensure_ascii=False,indent=2))
