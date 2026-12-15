import gzip,xml.etree.ElementTree as ET,pathlib,collections,json,os
p=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"temp"/"Camel.sub"
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f: root=ET.parse(f).getroot()
items=[e for e in root.iter('Item')]
structs=[e for e in root.iter('Structure')]
wps=[e for e in root.iter('WayPoint')]
ids=collections.Counter((e.attrib.get('identifier') or '').lower() for e in items)
tags=collections.Counter()
contained=0
wire=0
for e in items:
    for c in list(e): tags[c.tag]+=1
    if e.find('Wire') is not None: wire+=1
    # Barotrauma saved contained items appear as nested <Item> descendants under ItemContainer/item
    for c in e.iter('Item'):
        if c is not e: contained+=1
# direct top-level vs nested
top_items=[e for e in list(root) if e.tag=='Item']
nested=len(items)-len(top_items)
print(json.dumps({
 'root':root.attrib,
 'counts':{'items_total':len(items),'items_top_level':len(top_items),'items_nested':nested,'structures':len(structs),'waypoints':len(wps),'wire_items':wire},
 'top_identifiers':ids.most_common(80),
 'top_components':tags.most_common(50)
},ensure_ascii=False,indent=2))
