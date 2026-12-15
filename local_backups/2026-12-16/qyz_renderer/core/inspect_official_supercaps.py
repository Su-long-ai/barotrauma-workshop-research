import pathlib,sys,json
sys.path.insert(0,r"D:\cpod\qyz_renderer")
import qyz_editor
roots=[pathlib.Path(r"D:\steam\steamapps\common\Barotrauma\Content\Submarines"), pathlib.Path(r"D:\steam\steamapps\common\Barotrauma\DLC\Home & Harbor")]
seen=[]
for root in roots:
  for p in root.rglob("*.sub"):
    try:r=qyz_editor._load_root(p)
    except Exception:continue
    for e in r:
      pc=e.find("PowerContainer")
      if pc is None:continue
      ident=e.attrib.get("identifier","")
      if "supercapacitor" in ident.lower():
        seen.append({
          "ship":p.name,"id":e.attrib.get("ID"),"ident":ident,
          "capacity":pc.attrib.get("Capacity"),"charge":pc.attrib.get("Charge"),
          "recharge":pc.attrib.get("RechargeSpeed"),"max_recharge":pc.attrib.get("MaxRechargeSpeed"),
          "max_output":pc.attrib.get("MaxOutPut")
        })
print(json.dumps(seen,ensure_ascii=False,indent=2))
