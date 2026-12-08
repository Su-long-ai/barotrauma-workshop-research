from pathlib import Path
import csv,json,xml.etree.ElementTree as ET,collections,datetime,re
ROOT=Path(__file__).resolve().parents[1]; REL=ROOT/"release"/"steam-ready-v1"; PKG=REL/"workshop_packages"; P=REL/"profiles"; P.mkdir(parents=True,exist_ok=True)
world=ET.parse(REL/"source_profiles"/"QYZ_WORLD_MAIN_V6.xml").getroot(); fleet=ET.parse(ROOT/"global_compat"/"generated"/"FLEET.xml").getroot()
def key(e):
    if e.tag=="Workshop": return "W:"+str(e.attrib.get("id",""))
    if e.tag=="Local": return "L:"+str(e.attrib.get("name",""))
    if e.tag=="Vanilla": return "V"
    return None
order=[]; meta={}
def absorb(root,skip):
    for e in list(root):
        k=key(e)
        if not k or k in skip: continue
        meta.setdefault(k,(e.tag,dict(e.attrib)))
        if k not in order: order.append(k)
absorb(world,{"W:2772926011","W:3621263586","L:QYZ EA CN Delta 1.45"})
absorb(fleet,{"W:2772926011","W:3621263586","L:QYZ DTV-N CN Local","L:QYZ EA CN Delta 1.45"})
qol=[
("Local",{"name":"QYZ BetterHealthUI CN Delta 2.3.0.2"}),
("Workshop",{"name":"BetterHealthUI (Rework)  CN Patch","id":"3638836658"}),
("Workshop",{"name":"BetterHealthUI (Rework)","id":"3231293294"}),
("Local",{"name":"QYZ Kubek CN Full 3.5.6"}),
("Workshop",{"name":"Advanced AI - Smarter Bots (AI Mining Order)","id":"3822006749"}),
("Workshop",{"name":"QuickInventoryKeys","id":"3603749650"})]
for tag,a in qol:
    k=("L:"+a["name"]) if tag=="Local" else ("W:"+a["id"])
    meta.setdefault(k,(tag,a))
    if k not in order: order.append(k)
required={"QYZ Barotraumatic CN Delta 1.0.282","QYZ EA CN Delta 1.46","QYZ Artifacts and Ruins Enhanced CN Delta 1.0","QYZ T.S.M CN Delta 1.0","QYZ New Wrecks CN Runtime 1.0","QYZ ADV Beacon CN Runtime 1.0","QYZ BetterHealthUI CN Delta 2.3.0.2","QYZ Kubek CN Full 3.5.6"}
for n in required:
    k="L:"+n
    if k not in meta: meta[k]=("Local",{"name":n}); order.append(k)
idkeys={k[2:]:k for k in meta if k.startswith("W:")}; edges=collections.defaultdict(set); indeg={k:0 for k in order}
for k in order:
    if not k.startswith("L:"): continue
    name=k[2:]
    folder=next((p for p in PKG.iterdir() if p.is_dir() and (p/"filelist.xml").exists() and ET.parse(p/"filelist.xml").getroot().attrib.get("name","").lower()==name.lower()),None)
    if folder is None: raise SystemExit("missing package "+name)
    fr=ET.parse(folder/"filelist.xml").getroot()
    for d in fr.findall(".//Dependencies/Dependency"):
        target=next((idkeys[x] for x in re.findall(r"(?<!\d)\d{9,10}(?!\d)",d.attrib.get("ids","")) if x in idkeys),None)
        if not target: continue
        rel=d.attrib.get("order","").lower()
        before,after=(target,k) if rel=="below" else ((k,target) if rel=="above" else (None,None))
        if before and after and after not in edges[before]: edges[before].add(after); indeg[after]+=1
rank={k:i for i,k in enumerate(order)}; ready=sorted((k for k in order if indeg[k]==0),key=lambda k:rank[k]); sorted_order=[]
while ready:
    x=ready.pop(0); sorted_order.append(x)
    for y in sorted(edges[x],key=lambda k:rank[k]):
        indeg[y]-=1
        if indeg[y]==0: ready.append(y); ready.sort(key=lambda k:rank[k])
if len(sorted_order)!=len(order): raise SystemExit("dependency ordering cycle")
def write(path,name,keys):
    root=ET.Element("mods",{"name":name})
    for k in keys: ET.SubElement(root,meta[k][0],meta[k][1])
    ET.indent(root,space="  "); ET.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)
main=[k for k in sorted_order if k!="L:QYZ DTV-N CN Local"]
write(P/"QYZ_ONE_CLICK_MAIN_V1.xml","QYZ One-Click Main 1.15.34.1",main)
dt="L:QYZ DTV-N CN Local"; meta[dt]=("Local",{"name":"QYZ DTV-N CN Local"})
fleet8=list(main); at=next((i for i,k in enumerate(fleet8) if k=="W:2852411866"),len(fleet8)); fleet8.insert(at,dt)
write(P/"QYZ_ONE_CLICK_FLEET_8_V1.xml","QYZ One-Click Fleet 8 (Prepare DTV-N first)",fleet8)
shadow=list(main); meta["W:3621263586"]=("Workshop",{"name":"Shadow Culling","id":"3621263586"}); shadow.append("W:3621263586")
write(P/"QYZ_OPTIONAL_SHADOW_CULLING_V1.xml","QYZ Optional Shadow Culling A-B Only",shadow)
base=ROOT/"projects/latest_unrestricted_cn_2026-12-07/collection"; src=base/"COLLECTION_MANIFEST_VALIDATED_V1.csv"
if not src.exists(): src=base/"COLLECTION_MANIFEST_FINAL_V1.csv"
rows=list(csv.DictReader(open(src,encoding="utf-8-sig",newline=""))) if src.exists() else []
by={r["WorkshopId"]:r for r in rows if r.get("WorkshopId")}
extra={"3850067179":"Fleet ship 1","2801643929":"Fleet ship 2","3851110956":"Fleet ship 3","3116931023":"Fleet ship 4","3330701878":"Fleet ship 5","3851090051":"DTV-N source","2911269447":"Fleet ship 7","3744659028":"Fleet ship 8","2184257427":"New Wrecks","3745737955":"Astrobiology","3638836658":"BetterHealthUI CN Patch","3231293294":"BetterHealthUI","3822006749":"Kubek Advanced AI","3603749650":"QuickInventoryKeys","2544952900":"ADV Beacon"}
for wid,title in extra.items(): by.setdefault(wid,{"WorkshopId":wid,"Title":title,"Kind":"ROOT","Group":"MAIN_RELEASE","Activation":"DEFAULT","ChineseState":"CN_EVIDENCE","URL":"https://steamcommunity.com/sharedfiles/filedetails/?id="+wid})
ids=sorted(by); (REL/"collection").mkdir(exist_ok=True)
(REL/"collection/WORKSHOP_IDS_V2.txt").write_text("\n".join(ids)+"\n",encoding="utf-8")
with open(REL/"collection/COLLECTION_MANIFEST_V2.csv","w",encoding="utf-8-sig",newline="") as f:
    fields=["WorkshopId","Title","Kind","Group","Activation","ChineseState","URL"]; w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
    for wid in ids: w.writerow({k:by[wid].get(k,"") for k in fields})
summary={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"game_version":"1.15.34.1","main_entries":len(main),"main_workshop_count":sum(k.startswith("W:") for k in main),"main_local_count":sum(k.startswith("L:") for k in main),"fleet_ships_in_main":7,"eighth_ship":"DTV-N generated after Workshop download","collection_items":len(ids),"local_packages":sorted(k[2:] for k in main if k.startswith("L:")),"excluded":["Movable and Sellable Wrecks","Shadow Culling","Press R to Reload","QoL Medical Icons"],"notes":["Shadow Culling remains optional A-B only.","DTV-N local package is generated after Workshop download; source assets are not committed.","Kubek 3.5.6 keyed text validates; hard-coded runtime English may remain."]}
(REL/"RELEASE_SUMMARY_V1.json").write_text(json.dumps(summary,ensure_ascii=True,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=True,indent=2))

