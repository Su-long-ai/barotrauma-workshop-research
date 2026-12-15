import gzip,xml.etree.ElementTree as ET,collections,json,pathlib
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in r.iter('Item') if e.attrib.get('ID')}
for iid,e in sorted(items.items(),key=lambda kv:int(kv[0])):
    t=e.find('Turret')
    if t is None: continue
    print("TURRET",iid,e.attrib.get('identifier'),e.attrib.get('name'),e.attrib.get('rect'))
    print(" turret",json.dumps(t.attrib,ensure_ascii=False))
    for c in list(e):
        if c.tag in ('ItemContainer','TurretAmmo','ConnectionPanel'):
            if c.tag=='ConnectionPanel':
                con=[]
                for port in list(c):
                    if port.tag in ('input','output') and port.findall('link'):
                        con.append((port.tag,port.attrib.get('name'),[(l.attrib.get('w'),l.attrib.get('i')) for l in port.findall('link')]))
                print(" connections",json.dumps(con,ensure_ascii=False))
            else:
                print(" ",c.tag,json.dumps(c.attrib,ensure_ascii=False))
    print()
