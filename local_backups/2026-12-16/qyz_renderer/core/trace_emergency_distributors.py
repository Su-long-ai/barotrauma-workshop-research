import gzip,xml.etree.ElementTree as ET,collections,pathlib
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in r.iter('Item') if e.attrib.get('ID')}
refs=collections.defaultdict(list)
for iid,e in items.items():
 cp=e.find('ConnectionPanel')
 if cp is None:continue
 for port in list(cp):
  if port.tag not in ('input','output'):continue
  for lk in port.findall('link'):
   w=lk.attrib.get('w')
   if w:refs[w].append((iid,e.attrib.get('identifier',''),port.attrib.get('name',''),port.tag))
for iid in ['2171','2244']:
 e=items[iid];print('\nDIST',iid,e.attrib.get('name'),e.attrib.get('rect'))
 cp=e.find('ConnectionPanel')
 for port in list(cp):
  if port.attrib.get('name')=='power_in':
   for lk in port.findall('link'):
    w=lk.attrib.get('w');print(' input wire',w,'peers',[x for x in refs[w] if x[0]!=iid])
for iid,e in sorted(items.items(), key=lambda kv:int(kv[0]) if kv[0].isdigit() else 999999):
 if e.attrib.get('identifier')=='powerdistributor':
  cp=e.find('ConnectionPanel'); ins=[]
  if cp is not None:
   for port in list(cp):
    if port.attrib.get('name')=='power_in':
     for lk in port.findall('link'):
      w=lk.attrib.get('w');ins += [x for x in refs[w] if x[0]!=iid]
  print(iid,e.attrib.get('name',''),e.attrib.get('rect'),ins)
