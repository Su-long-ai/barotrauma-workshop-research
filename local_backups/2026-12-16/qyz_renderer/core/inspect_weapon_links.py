import gzip,xml.etree.ElementTree as ET,pathlib,json,re,collections
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in r.iter('Item') if e.attrib.get('ID')}
want=set(map(str,range(1597,1629)))|set(map(str,range(2100,2110)))
for iid in sorted(want,key=int):
 e=items.get(iid)
 if not e:continue
 ident=e.attrib.get('identifier','')
 if any(k in ident.lower() for k in ('gun','laser','thales','loader','ammo','shell')):
  print("ITEM",iid,ident,"linked=",e.attrib.get('linked'),"contained=",e.attrib.get('contained'),"rect=",e.attrib.get('rect'))
  for c in list(e):
   if c.tag in ('ItemContainer','Turret'):
    print(" ",c.tag,json.dumps(c.attrib,ensure_ascii=False))
