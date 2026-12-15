import gzip,xml.etree.ElementTree as ET,collections,json,pathlib
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\candidates\c0026\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
ids=set(map(str,[1434,1435,1436,1437,1438,1439,1447,1448,1449,1450,1451,1452,1498,1499,1500,1501]))
items={e.attrib.get('ID'):e for e in r.iter('Item') if e.attrib.get('ID')}
wiremap=collections.defaultdict(list)
for iid,e in items.items():
    cp=e.find('ConnectionPanel')
    if cp is None:continue
    for port in list(cp):
        if port.tag not in ('input','output'):continue
        for lk in port.findall('link'):
            wiremap[lk.attrib.get('w')].append((iid,e.attrib.get('identifier',''),port.attrib.get('name',''),port.tag))
for iid in sorted(ids,key=int):
    e=items.get(iid)
    if not e:continue
    print("ITEM",iid,e.attrib.get('identifier'),e.attrib.get('rect'))
    cp=e.find('ConnectionPanel')
    if cp:
        for port in list(cp):
            if port.tag not in ('input','output'):continue
            ls=[]
            for lk in port.findall('link'):
                w=lk.attrib.get('w')
                peers=[x for x in wiremap[w] if x[0]!=iid]
                ls.append((w,peers))
            if ls: print(" ",port.tag,port.attrib.get('name'),json.dumps(ls,ensure_ascii=False))
