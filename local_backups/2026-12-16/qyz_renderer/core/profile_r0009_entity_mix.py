import gzip,xml.etree.ElementTree as ET,collections,pathlib,json
p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\ship.sub")
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
items=[e for e in r.iter('Item')]
structs=[e for e in r.iter('Structure')]
wps=[e for e in r.iter('WayPoint')]
ids=collections.Counter((e.attrib.get('identifier') or '').lower() for e in items)
comp=collections.Counter()
for e in items:
    for c in list(e):
        comp[c.tag]+=1
groups={
'lights':0,'junctions_power':0,'logic_signal':0,'doors_hatches':0,'pumps':0,'oxygen':0,'engines':0,'reactors':0,
'turrets_weapons':0,'containers':0,'fabricators':0,'batteries_caps':0,'wires':0,'decorative_items':0
}
for e in items:
    ident=(e.attrib.get('identifier') or '').lower()
    tags={c.tag.lower() for c in list(e)}
    if 'lightcomponent' in tags or 'lightsource' in ident or 'lamp' in ident or 'light' in ident: groups['lights']+=1
    if 'connectionpanel' in tags or 'powertransfer' in tags or 'junction' in ident or 'relaycomponent' in tags: groups['junctions_power']+=1
    if any(t in tags for t in ('andcomponent','orcomponent','xorcomponent','notcomponent','delaycomponent','memorycomponent','signalcheckcomponent','greatercomponent','dividecomponent','multiplycomponent','addcomponent','subtractcomponent','equalscomponent','oscillatorcomponent','regexfindcomponent','concatenationcomponent')): groups['logic_signal']+=1
    if 'door' in tags or 'door' in ident or 'hatch' in ident: groups['doors_hatches']+=1
    if 'pump' in tags or 'pump' in ident: groups['pumps']+=1
    if 'oxygengenerator' in tags or 'oxygen' in ident: groups['oxygen']+=1
    if 'engine' in tags or 'engine' in ident or 'thruster' in ident: groups['engines']+=1
    if 'reactor' in tags or 'reactor' in ident: groups['reactors']+=1
    if 'turret' in tags or any(x in ident for x in ('gun','cannon','laser','turret','launcher','torpedo')): groups['turrets_weapons']+=1
    if 'itemcontainer' in tags or 'locker' in ident or 'cabinet' in ident or 'crate' in ident: groups['containers']+=1
    if any(x in tags for x in ('fabricator','deconstructor')): groups['fabricators']+=1
    if 'powercontainer' in tags or 'battery' in ident or 'capacitor' in ident: groups['batteries_caps']+=1
    if 'wire' in tags or ident.endswith('wire'): groups['wires']+=1
    # crude decorative: no obvious active components
    active={'connectionpanel','powertransfer','relaycomponent','door','pump','oxygengenerator','engine','reactor','turret','itemcontainer','fabricator','deconstructor','powercontainer','motiondetector','controller','wifi','terminal'}
    if not (tags & active): groups['decorative_items']+=1
print(json.dumps({
'totals':{'items':len(items),'structures':len(structs),'waypoints':len(wps)},
'groups':groups,
'top_identifiers':ids.most_common(40),
'top_components':comp.most_common(40)},ensure_ascii=False,indent=2))
