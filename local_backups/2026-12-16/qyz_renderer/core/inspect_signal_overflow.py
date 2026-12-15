import gzip,xml.etree.ElementTree as ET,sys,collections,json
p=sys.argv[1]
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in r.iter('Item') if e.attrib.get('ID')}
wiremap=collections.defaultdict(list)
for iid,e in items.items():
    cp=e.find('ConnectionPanel')
    if cp is None: continue
    for port in list(cp):
        if port.tag not in ('input','output'): continue
        for lk in port.findall('link'):
            wiremap[lk.attrib.get('w')].append((iid,e.attrib.get('identifier',''),port.attrib.get('name',''),port.tag,lk.attrib.get('i','')))
for iid in ('1934','1935'):
    e=items[iid]
    print('ITEM',iid,e.attrib.get('identifier'),e.attrib.get('rect'))
    cp=e.find('ConnectionPanel')
    for port in list(cp):
        if port.attrib.get('name')=='signal_out2':
            for lk in port.findall('link'):
                w=lk.attrib['w']
                print(' ',w,[x for x in wiremap[w] if x[0]!=iid])
