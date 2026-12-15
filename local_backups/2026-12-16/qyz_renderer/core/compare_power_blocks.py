import json,re,pathlib
for name in ("c0025_hold","c0026_hold"):
 p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")/("power_probe_"+name)/"RESULT.json"
 d=json.loads(p.read_text(encoding="utf-8"))
 lines=d["power_lines"]
 blocks=[]; cur=[]
 for x in lines:
  s=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",x)
  if "STATUS_BEGIN" in s: cur=[s]
  elif cur:
   cur.append(s)
   if "STATUS_END" in s: blocks.append(cur);cur=[]
 print("===",name,"blocks",len(blocks))
 for bi,b in enumerate(blocks):
  print("--block",bi)
  for l in b:
   if "STATUS_BEGIN" in l or "ENGINE runtimeId=1440" in l or "REACTOR runtimeId=1429" in l or "REACTOR runtimeId=1430" in l or "JUNCTION runtimeId=1625" in l or "JUNCTION runtimeId=1629" in l or "JUNCTION runtimeId=1632" in l:
    print(l.strip())
