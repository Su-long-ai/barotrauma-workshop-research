import gzip,xml.etree.ElementTree as ET,collections,pathlib,json
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in r.iter('Item') if e.attrib.get('ID')}
wm=collections.defaultdict(list)
for iid,e in items.items():
 cp=e.find('ConnectionPanel')
 if cp is None: continue
 for port in list(cp):
  if port.tag not in ('input','output'): continue
  for lk in port.findall('link'):
   w=lk.attrib.get('w')
   if w: wm[w].append((iid,e.attrib.get('identifier',''),port.attrib.get('name',''),port.tag))
for iid,e in sorted(items.items(),key=lambda kv:int(kv[0])):
 pc=e.find('PowerContainer')
 if pc is None or e.attrib.get('identifier')!='descendantbattery': continue
 row={"id":iid,"pos":e.attrib.get('rect'),"power":pc.attrib}
 peers={}
 cp=e.find('ConnectionPanel')
 if cp is not None:
  for port in list(cp):
   q=[]
   for lk in port.findall('link'):
    q += [x for x in wm[lk.attrib.get('w')] if x[0]!=iid]
   if q: peers[port.attrib.get('name','')]=q
 row["peers"]=peers
 print(json.dumps(row,ensure_ascii=False))
