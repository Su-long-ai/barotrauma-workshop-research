import gzip, xml.etree.ElementTree as ET, sys, re, json
path=sys.argv[1]
with gzip.open(path,'rt',encoding='utf-8-sig',errors='replace') as f:
    root=ET.parse(f).getroot()
targets={'descendantlargeengine','plasmathruster','reactor1','singularityreactor','descendantengine'}
for e in root.iter():
    ident=(e.attrib.get('identifier') or e.attrib.get('Identifier') or '').lower()
    if ident in targets:
        print("TARGET", e.tag, json.dumps(e.attrib, ensure_ascii=False))
        for c in list(e):
            a={k:v for k,v in c.attrib.items() if any(x in k.lower() for x in ('id','connection','wire','power','target','linked'))}
            if a or c.tag.lower() in ('connection','wire'):
                print("  CHILD", c.tag, json.dumps(a or c.attrib, ensure_ascii=False))
        print()
