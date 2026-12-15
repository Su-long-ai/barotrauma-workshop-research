import gzip,xml.etree.ElementTree as ET,re,collections,pathlib,json
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
rows=[]
for e in r.iter('Item'):
    ident=e.attrib.get('identifier','').lower()
    if re.search(r'ammo|loader|shell|magazine|torpedo|missile|railgun|laser|pulse|thales|coilgun|chaingun|swarm',ident):
        cont=[]
        for c in e.findall('ItemContainer'):
            cont.append(c.attrib.get('contained',''))
        rows.append((e.attrib.get('ID'),ident,e.attrib.get('rect'),cont))
for x in rows: print(json.dumps(x,ensure_ascii=False))
