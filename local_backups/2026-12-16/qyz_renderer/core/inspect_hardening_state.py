import json,pathlib
root=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")
for p in [root/"state.json",root/"power_probe_c0025_split"/"RESULT.json",root/"power_probe_c0025_hold"/"RESULT.json",root/"power_probe_c0026_hold"/"RESULT.json"]:
 print("\n###",p)
 try:
  o=json.loads(p.read_text(encoding="utf-8"))
  if p.name=="state.json":
   print(json.dumps({"accepted_revision":o.get("accepted_revision"),"candidates":o.get("candidates"),"history_tail":o.get("history",[])[-30:]},ensure_ascii=False,indent=2)[:30000])
  else:
   keep={k:v for k,v in o.items() if k in ("pass","source","sub","save","hard_errors","runner_error","server_started","round_started","selection_confirmed","power_lines")}
   print(json.dumps(keep,ensure_ascii=False,indent=2)[:25000])
 except Exception as e: print(repr(e))
