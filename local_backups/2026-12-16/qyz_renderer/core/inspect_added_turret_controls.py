import gzip, xml.etree.ElementTree as ET, collections, json, pathlib
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f: root=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in root.iter('Item') if e.attrib.get('ID')}
refs=collections.defaultdict(list)
for iid,e in items.items():
    cp=e.find('ConnectionPanel')
    if cp is None: continue
    for port in list(cp):
        if port.tag not in ('input','output'): continue
        for lk in port.findall('link'):
            w=lk.attrib.get('w')
            if w: refs[w].append((iid,e.attrib.get('identifier',''),port.attrib.get('name',''),port.tag,lk.attrib.get('i','')))
for iid in ['1597','1600','1602','1605','1608','1610','1612','1615','1618','1621','1624','1627']:
    e=items[iid]
    print("\nITEM",iid,e.attrib.get('identifier'),"linked",e.attrib.get('linked'))
    cp=e.find('ConnectionPanel')
    for name in ('power_in','position_in','trigger_in','set_auto_operate','toggle_auto_operate'):
        port=next((x for x in list(cp) if x.attrib.get('name')==name),None) if cp is not None else None
        if port is None: continue
        print(" ",name)
        for lk in port.findall('link'):
            w=lk.attrib.get('w'); print("   wire",w,"peers",[x for x in refs[w] if x[0]!=iid])
