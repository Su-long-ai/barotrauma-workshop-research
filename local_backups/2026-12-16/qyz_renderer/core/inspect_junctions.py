import gzip, xml.etree.ElementTree as ET, sys, json
path=sys.argv[1]
want=set(str(i) for i in range(1641,1649))
with gzip.open(path,'rt',encoding='utf-8-sig',errors='replace') as f: root=ET.parse(f).getroot()
for item in root.iter('Item'):
    if item.attrib.get('ID') in want:
        print("ITEM",item.attrib.get('ID'),item.attrib.get('identifier'),item.attrib.get('rect'))
        for c in list(item):
            if c.tag in ('PowerTransfer','ConnectionPanel'):
                print(" ",c.tag,json.dumps(c.attrib,ensure_ascii=False))
                if c.tag=='ConnectionPanel':
                    for p in list(c):
                        if p.tag in ('input','output'):
                            print("   ",p.tag,p.attrib.get('name'),[(x.attrib.get('w'),x.attrib.get('i')) for x in p.findall('./link')])
        print()
