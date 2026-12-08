#!/usr/bin/env python3
import argparse,json,pathlib,re

ap=argparse.ArgumentParser()
ap.add_argument("root",type=pathlib.Path)
ap.add_argument("--report",type=pathlib.Path,required=True)
args=ap.parse_args()
root=args.root
main=root/"Lua/PirateAI/Main.lua"
text=main.read_text(encoding="utf-8")
required=sorted(set(re.findall(r'require\(["\'](PirateAI\.[^"\']+)["\']\)',text)))
rows=[]
for mod in required:
    rel=pathlib.Path("Lua").joinpath(*mod.split(".")).with_suffix(".lua")
    rows.append({"module":mod,"path":rel.as_posix(),"exists":(root/rel).is_file()})
report={"required":len(rows),"missing":[r for r in rows if not r["exists"]],"rows":rows}
args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))

init=root/"Lua/Autorun/Init.lua"
traced="""print("[EP_G4_INIT] start initialized="..tostring(PirateAI_ModInitialized))
if PirateAI_ModInitialized then print("[EP_G4_INIT] skipped=already_initialized"); return end
PirateAI_ModInitialized = true
local okMain, mainOrErr = pcall(require, "PirateAI.Main")
print("[EP_G4_INIT] require_main_ok="..tostring(okMain).." result="..tostring(mainOrErr))
if not okMain then return end
local okInit, initErr = pcall(mainOrErr.Initialize)
print("[EP_G4_INIT] initialize_ok="..tostring(okInit).." err="..tostring(initErr))
"""
init.write_text(traced,encoding="utf-8")
