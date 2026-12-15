import gzip,xml.etree.ElementTree as ET,pathlib,collections,json,os,re
p=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"temp"/"Camel.sub"
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f: root=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in root.iter('Item') if e.attrib.get('ID')}
contained=set()
for e in items.values():
    for c in e.iter('ItemContainer'):
        contained.update(x for x in re.split(r"[,; ]+",c.attrib.get("contained","")) if x)
leaf=[]
for iid in contained:
    e=items.get(iid)
    if e is None: continue
    # Never auto-prune an item that is itself a container.
    if e.find('ItemContainer') is not None: continue
    leaf.append(e)
cnt=collections.Counter((e.attrib.get('identifier') or '').lower() for e in leaf)
plans={}
for cap in (32,48,64,96):
    remove=sum(max(0,n-cap) for ident,n in cnt.items() if ident)
    affected=[(ident,n,max(0,n-cap)) for ident,n in cnt.items() if ident and n>cap]
    affected.sort(key=lambda x:x[2],reverse=True)
    plans[cap]={"removable_leaf_duplicates":remove,"projected_total_items":len(items)-remove,"top_affected":affected[:30]}
# Empty portable containers among likely loose top-level
empty_portable=collections.Counter()
for iid,e in items.items():
    if iid in contained: continue
    ic=e.find('ItemContainer')
    if ic is None: continue
    ids=[x for x in re.split(r"[,; ]+",ic.attrib.get("contained","")) if x]
    if ids: continue
    tags={c.tag for c in list(e)}
    if tags & {'Holdable','Wearable','MeleeWeapon','Throwable','RangedWeapon'}:
        empty_portable[(e.attrib.get('identifier') or '').lower()]+=1
print(json.dumps({"leaf_contained":len(leaf),"plans":plans,"empty_portable_top":empty_portable.most_common(40)},ensure_ascii=False,indent=2))
