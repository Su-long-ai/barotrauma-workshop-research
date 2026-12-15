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
for iid in ['2108','2116','1641','1642','1643','1644','1645','1646','1647','1648']:
 e=items[iid];print('\nITEM',iid,e.attrib.get('identifier'),e.attrib.get('name',''),e.attrib.get('rect'))
 cp=e.find('ConnectionPanel')
 if cp:
  for port in list(cp):
   if port.attrib.get('name','').startswith('power'):
    ps=[]
    for lk in port.findall('link'):
     w=lk.attrib.get('w');ps += [x for x in refs[w] if x[0]!=iid]
    if ps: print(' ',port.attrib.get('name'),ps)
