import gzip,xml.etree.ElementTree as ET,collections,json,pathlib
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in r.iter('Item') if e.attrib.get('ID')}
wiremap=collections.defaultdict(list)
for iid,e in items.items():
    cp=e.find('ConnectionPanel')
    if cp is None:continue
    for port in list(cp):
        if port.tag not in ('input','output'):continue
        for lk in port.findall('link'):
            w=lk.attrib.get('w')
            if w:wiremap[w].append((iid,e.attrib.get('identifier',''),port.attrib.get('name',''),port.tag))
rows=[]
for iid,e in sorted(items.items(),key=lambda kv:int(kv[0])):
    t=e.find('Turret')
    if t is None or e.attrib.get('identifier')=='plasmathruster':continue
    cp=e.find('ConnectionPanel'); power=[]
    if cp is not None:
        for port in list(cp):
            if port.attrib.get('name')=='power_in':
                for lk in port.findall('link'):
                    w=lk.attrib.get('w')
                    power.extend([x for x in wiremap[w] if x[0]!=iid])
    rows.append({
      'id':iid,'ident':e.attrib.get('identifier'),'pos':e.attrib.get('rect'),
      'minV':t.attrib.get('MinVoltage'),'power':t.attrib.get('PowerConsumption'),
      'power_peers':power
    })
print(json.dumps(rows,ensure_ascii=False,indent=2))
