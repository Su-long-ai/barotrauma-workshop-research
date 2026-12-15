import gzip, xml.etree.ElementTree as ET, sys, json
path=sys.argv[1]
ids={'1445','1446','1456','1457','1458','1625','1626','1627','1628','1629','1630','1631','1632'}
with gzip.open(path,'rt',encoding='utf-8-sig',errors='replace') as f:
    root=ET.parse(f).getroot()
for e in root.iter():
    hit=[]
    for k,v in e.attrib.items():
        toks=set(x.strip() for x in v.replace(';',',').split(','))
        if toks & ids:
            hit.append((k,v))
    if hit:
        print(e.tag, json.dumps(e.attrib,ensure_ascii=False))
        if list(e):
            for c in list(e):
                if c.attrib:
                    print('  ',c.tag,json.dumps(c.attrib,ensure_ascii=False))
        print('---')
