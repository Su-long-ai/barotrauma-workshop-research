import json,pathlib
root=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")
s=json.loads((root/"state.json").read_text(encoding="utf-8"))
print("accepted",s.get("accepted_revision"))
for k in sorted(s.get("candidates",{})):
    if k in ("c0024","c0025","c0026"):
        print(k,json.dumps(s["candidates"][k],ensure_ascii=False))
for name in ("power_probe_c0025_split","power_probe_c0025_hold","power_probe_c0026_hold"):
 p=root/name/"RESULT.json"
 if p.exists():
  o=json.loads(p.read_text(encoding="utf-8"))
  print("\n",name,"pass",o.get("pass"),"runner_error",o.get("runner_error"),"hard_errors",o.get("hard_errors"))
  # Summarize final main/reactor/engine lines.
  lines=o.get("power_lines",[])
  for line in lines[-80:]:
   if any(x in line for x in ("ENGINE runtimeId=1440","ENGINE runtimeId=1441","ENGINE runtimeId=1442","REACTOR runtimeId=1429","REACTOR runtimeId=1430")):
    print(line.strip())
