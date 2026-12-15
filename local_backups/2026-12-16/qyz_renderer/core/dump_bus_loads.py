import gzip, xml.etree.ElementTree as ET, sys, collections
path=sys.argv[1]
with gzip.open(path,'rt',encoding='utf-8-sig',errors='replace') as f: root=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in root.iter('Item') if e.attrib.get('ID')}
wiremap=collections.defaultdict(list)
for iid,item in items.items():
    cp=item.find('ConnectionPanel')
    if cp is None: continue
    for port in list(cp):
        if port.tag not in ('input','output'): continue
        for lk in port.findall('link'):
            wiremap[lk.attrib.get('w')].append((iid,item.attrib.get('identifier',''),port.attrib.get('name','')))
for bid in map(str,range(1641,1649)):
    item=items[bid]
    cp=item.find('ConnectionPanel')
    p=next(x for x in list(cp) if x.attrib.get('name')=='power')
    print('BUS',bid,'links',len(p.findall('link')))
    for lk in p.findall('link'):
        w=lk.attrib['w']
        peers=[x for x in wiremap[w] if x[0]!=bid]
        print(' ',w,peers)
