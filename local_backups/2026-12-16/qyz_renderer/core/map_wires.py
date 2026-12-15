import gzip, xml.etree.ElementTree as ET, sys, collections, json
path=sys.argv[1]
with gzip.open(path,'rt',encoding='utf-8-sig',errors='replace') as f: root=ET.parse(f).getroot()
wiremap=collections.defaultdict(list)
items={}
for item in root.iter('Item'):
    iid=item.attrib.get('ID')
    if not iid: continue
    items[iid]=(item.attrib.get('identifier',''), item.attrib.get('rect',''))
    for cp in item.findall('./ConnectionPanel'):
        for port in list(cp):
            if port.tag not in ('input','output'): continue
            for link in port.findall('./link'):
                w=link.attrib.get('w')
                if w: wiremap[w].append((iid,item.attrib.get('identifier',''),port.tag,port.attrib.get('name',''),link.attrib.get('i')))
focus=['1649','1650','1651','1652','1653','1654','1655','1656','1739','1741','1743']
for w in focus:
    print(w, json.dumps(wiremap.get(w,[]),ensure_ascii=False))
