import gzip,xml.etree.ElementTree as ET,collections,json,pathlib
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in r.iter('Item') if e.attrib.get('ID')}
wiremap=collections.defaultdict(list)
for iid,e in items.items():
    cp=e.find('ConnectionPanel')
    if cp is None: continue
    for port in list(cp):
        if port.tag not in ('input','output'): continue
        for lk in port.findall('link'):
            w=lk.attrib.get('w')
            if w: wiremap[w].append((iid,e.attrib.get('identifier',''),port.attrib.get('name',''),port.tag))
def dump(iid):
    e=items[iid]
    print("ITEM",iid,e.attrib.get('identifier'),e.attrib.get('name'),e.attrib.get('rect'))
    cp=e.find('ConnectionPanel')
    if cp is None:return
    for port in list(cp):
        if port.tag not in ('input','output'):continue
        peers=[]
        for lk in port.findall('link'):
            w=lk.attrib.get('w')
            ps=[x for x in wiremap[w] if x[0]!=iid]
            peers.append((w,ps))
        if peers: print(" ",port.tag,port.attrib.get('name'),json.dumps(peers,ensure_ascii=False))
targets=[]
for iid,e in items.items():
    if e.find('Steering') is not None or e.find('Engine') is not None or e.find('Pump') is not None or e.find('OxygenGenerator') is not None:
        targets.append(iid)
for iid in sorted(targets,key=lambda x:int(x)):
    dump(iid)
