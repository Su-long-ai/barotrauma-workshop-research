import gzip,xml.etree.ElementTree as ET,pathlib,collections,json,os,re
p=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"temp"/"Camel.sub"
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f: root=ET.parse(f).getroot()
items={e.attrib.get('ID'):e for e in root.iter('Item') if e.attrib.get('ID')}
contained_ids=set()
container_records=[]
for iid,e in items.items():
    for c in e.iter():
        if c.tag=="ItemContainer":
            val=c.attrib.get("contained","")
            ids=[x for x in re.split(r"[,; ]+",val) if x]
            contained_ids.update(ids)
            if ids: container_records.append((iid,e.attrib.get('identifier',''),len(ids),ids[:10]))
loose=[]
fixed=[]
for iid,e in items.items():
    ident=(e.attrib.get('identifier') or '').lower()
    tags={c.tag for c in list(e)}
    if iid in contained_ids:
        continue
    # likely carryable/free item if Holdable / Wearable / Melee / Projectile etc and not a fixed device
    if tags & {'Holdable','Wearable','MeleeWeapon','Projectile','RangedWeapon','RepairTool','Throwable'}:
        loose.append((iid,ident,e.attrib.get('rect',''),sorted(tags)))
    else:
        fixed.append((iid,ident,e.attrib.get('rect',''),sorted(tags)))
cin=collections.Counter((items[i].attrib.get('identifier') or '').lower() for i in contained_ids if i in items)
lcnt=collections.Counter(x[1] for x in loose)
print(json.dumps({
 'total_items':len(items),
 'contained_ids':len(contained_ids),
 'containers_with_contents':len(container_records),
 'top_contained':cin.most_common(60),
 'likely_loose_top_level_count':len(loose),
 'top_likely_loose':lcnt.most_common(60),
 'likely_fixed_count':len(fixed),
 'sample_containers':container_records[:30]
},ensure_ascii=False,indent=2))
