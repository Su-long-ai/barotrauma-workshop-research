import gzip,xml.etree.ElementTree as ET,json
p=r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub"
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
for iid in ('1608','1609','2104','1465'):
    e=next(x for x in r.iter('Item') if x.attrib.get('ID')==iid)
    print('\n===',iid,e.attrib.get('identifier'),'===')
    def rec(n,d=0):
        if d>3:return
        print('  '*d+n.tag,json.dumps(n.attrib,ensure_ascii=False))
        for c in list(n): rec(c,d+1)
    rec(e)
