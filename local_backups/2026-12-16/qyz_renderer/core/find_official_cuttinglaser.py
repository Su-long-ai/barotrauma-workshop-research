import pathlib,sys,json
sys.path.insert(0,r"D:\cpod\qyz_renderer")
import qyz_editor
roots=[pathlib.Path(r"D:\steam\steamapps\common\Barotrauma\Content\Submarines"),pathlib.Path(r"D:\steam\steamapps\common\Barotrauma\DLC\Home & Harbor\Content\Submarines")]
for root in roots:
 for p in root.rglob("*.sub"):
  try:r=qyz_editor._load_root(p)
  except Exception:continue
  items={e.attrib.get('ID'):e for e in r if e.tag=='Item' and e.attrib.get('ID')}
  for iid,e in items.items():
   if e.attrib.get('identifier')!='cuttinglaserturret':continue
   print("SHIP",p)
   print("TURRET_ITEM",iid,json.dumps(e.attrib,ensure_ascii=False))
   t=e.find('Turret')
   print("TURRET_COMP",json.dumps(t.attrib if t is not None else {},ensure_ascii=False))
   linked=e.attrib.get('linked','')
   print("LINKED",linked)
   for lid in linked.split(','):
    le=items.get(lid.strip())
    if le is not None:
     print(" LINKITEM",lid,le.attrib.get('identifier'),json.dumps(le.attrib,ensure_ascii=False))
     for c in le.findall('ItemContainer'):
      print("  CONTAINER",json.dumps(c.attrib,ensure_ascii=False))
   cp=e.find('ConnectionPanel')
   if cp is not None:
    print("CONNECTIONS",[(c.tag,c.attrib.get('name'),[(l.attrib.get('w'),l.attrib.get('i')) for l in c.findall('link')]) for c in list(cp) if c.tag in ('input','output')])
   print('---')
