import gzip,xml.etree.ElementTree as ET,collections,json,pathlib
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in r.iter('Item') if e.attrib.get('ID')}
wiremap=collections.defaultdict(list)
for iid,e in items.items():
    cp=e.find('ConnectionPanel')
    if cp is None:continue
    for port in list(cp):
        if port.tag not in ('input','output'):continue
        for lk in port.findall('link'):
            w=lk.attrib.get('w')
            if w:wiremap[w].append((iid,e.attrib.get('identifier',''),port.attrib.get('name',''),port.tag))
for iid,e in sorted(items.items(),key=lambda kv:int(kv[0])):
    pc=e.find('PowerContainer')
    if pc is None or e.attrib.get('identifier')!='descendantsupercapacitor':continue
    cp=e.find('ConnectionPanel'); peers={}
    for port in list(cp) if cp is not None else []:
        if port.tag not in ('input','output'):continue
        q=[]
        for lk in port.findall('link'):
            q += [x for x in wiremap[lk.attrib.get('w')] if x[0]!=iid]
        if q: peers[port.attrib.get('name','')]=q
    print(json.dumps({
      'id':iid,'pos':e.attrib.get('rect'),
      'capacity':pc.attrib.get('Capacity'),'charge':pc.attrib.get('Charge'),
      'max_output':pc.attrib.get('MaxOutPut'),'recharge':pc.attrib.get('RechargeSpeed'),
      'max_recharge':pc.attrib.get('MaxRechargeSpeed'),'peers':peers
    },ensure_ascii=False))
