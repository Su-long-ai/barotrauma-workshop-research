import gzip, xml.etree.ElementTree as ET, sys, json
path=sys.argv[1]
want={'1445','1446','1456','1457','1458'}
with gzip.open(path,'rt',encoding='utf-8-sig',errors='replace') as f:
    root=ET.parse(f).getroot()
def rec(e,d=0):
    if d>4:return
    print('  '*d+e.tag+' '+json.dumps(e.attrib,ensure_ascii=False))
    for c in list(e): rec(c,d+1)
for e in root.iter('Item'):
    if e.attrib.get('ID') in want:
        print('=== ITEM',e.attrib.get('ID'),e.attrib.get('identifier'))
        rec(e)
