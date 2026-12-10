
from __future__ import annotations
import gzip,pathlib,xml.etree.ElementTree as ET,collections,json,hashlib,math

P=pathlib.Path(r"C:\Users\33086\Desktop\QYZ-OMEGA_OWNER_REVIEW_R18.sub")
RECEIPT=pathlib.Path(r"D:\cpod\qyz_omega_full_design\R18_OWNER_REVIEW_MASTER_RECEIPT_SCOPED.json")
with gzip.open(P,"rb") as f: root=ET.parse(f).getroot()

parent={c:p for p in root.iter() for c in p}
def scope_of(e):
    cur=e
    while cur in parent:
        par=parent[cur]
        if par.tag=="LinkedSubmarine":
            return ("LinkedSubmarine",par.attrib.get("name",""),id(par))
        cur=par
    return ("Submarine",root.attrib.get("name",""),id(root))

scopes=collections.defaultdict(list)
for e in root.iter():
    if e is root or e.tag=="LinkedSubmarine": continue
    scopes[scope_of(e)].append(e)

scope_reports={}
all_scopes_ok=True
for sk,els in scopes.items():
    id_elems=[(int(e.attrib["ID"]),e) for e in els if e.attrib.get("ID","").isdigit()]
    cnt=collections.Counter(i for i,e in id_elems)
    dup=sorted(i for i,n in cnt.items() if n>1)
    ids=set(cnt)
    missing=[]
    wire_items={i:e for i,e in id_elems if e.tag=="Item" and e.attrib.get("identifier","").endswith("wire")}
    wire_ends=collections.Counter()
    for e in els:
        for key in ("linked","contained","gap","ladders"):
            for p in e.attrib.get(key,"").split(","):
                p=p.strip()
                if p.isdigit() and int(p) not in ids:
                    missing.append((e.tag,e.attrib.get("ID"),key,int(p)))
        for k,v in e.attrib.items():
            if k.startswith("linkedto") and v.isdigit() and int(v) not in ids:
                missing.append((e.tag,e.attrib.get("ID"),k,int(v)))
        if e.tag=="Item":
            cp=e.find("ConnectionPanel")
            if cp is not None:
                for ce in list(cp):
                    for lk in ce.findall("link"):
                        w=lk.attrib.get("w","")
                        if w.isdigit():
                            wid=int(w);wire_ends[wid]+=1
                            if wid not in ids:missing.append(("link",e.attrib.get("ID"),"w",wid))
    nonstandard=sorted((wid,wire_ends.get(wid,0)) for wid in wire_items if wire_ends.get(wid,0)!=2)
    ok=not dup and not missing and not nonstandard
    all_scopes_ok &= ok
    scope_reports[f"{sk[0]}:{sk[1]}"]={
        "entity_ids":len(id_elems),"duplicate_ids":dup,"missing_refs":missing[:50],
        "wire_count":len(wire_items),
        "wire_endpoint_distribution":dict(collections.Counter(wire_ends.get(w,0) for w in wire_items)),
        "nonstandard_wires":nonstandard[:50],"pass":ok
    }

# Main-scope counts and feature counts may intentionally include linked turret as a physical weapon,
# so inventory below is recursive, while identity/reference validation above is scope-aware.
items=list(root.iter("Item")); c=collections.Counter(e.attrib.get("identifier","") for e in items)
weapon_ids=("coilgun","chaingun","pulselaser","railgun","thalescannon","cuttinglaserturret","swarmlauncher","torpedotube")
weapons=sum(c[k] for k in weapon_ids)
storage=c["descendantbasicstoragebig"]*40+c["descendantmedcabinet"]*40+c["descendantbasicstorage"]*23

# physical top-level envelope (linked turret geometry is nested and moves with its parent mount)
rects=[]
for e in list(root):
    if e.tag not in ("Item","Structure","Hull","Gap"):continue
    if e.tag=="Item" and e.attrib.get("identifier","").endswith("wire"):continue
    try:x,y,w,h=[float(z) for z in e.attrib.get("rect","0,0,0,0").split(",")]
    except:continue
    rects.append((x,y,w,h))
minx=min(x for x,y,w,h in rects);maxx=max(x+w for x,y,w,h in rects)
miny=min(y-h for x,y,w,h in rects);maxy=max(y for x,y,w,h in rects)
pw=maxx-minx;ph=maxy-miny

# root-level nav redundancy proof
main_scope_els=scopes[("Submarine",root.attrib.get("name",""),id(root))]
byid={int(e.attrib["ID"]):e for e in main_scope_els if e.tag=="Item" and e.attrib.get("ID","").isdigit()}
def links(iid,name):
    e=byid.get(iid)
    if e is None:return set()
    cp=e.find("ConnectionPanel")
    if cp is None:return set()
    for ce in list(cp):
        if ce.attrib.get("name")==name:
            return {int(l.attrib["w"]) for l in ce.findall("link") if l.attrib.get("w","").isdigit()}
    return set()
def direct(a,ac,b,bc):return bool(links(a,ac)&links(b,bc))
mr,br,btn=1934,1935,1936
relay_state=False
if mr in byid and br in byid:
    a=byid[mr].find("RelayComponent");b=byid[br].find("RelayComponent")
    relay_state=a is not None and b is not None and a.attrib.get("IsOn")=="True" and b.attrib.get("IsOn")=="False"
helm=relay_state and direct(btn,"signal_out",mr,"toggle") and direct(btn,"signal_out",br,"toggle")
helm &= direct(1404,"velocity_x_out",mr,"signal_in1") and direct(237,"velocity_x_out",br,"signal_in1")
helm &= all(direct(r,"signal_out1",t,"set_force") for r in (mr,br) for t in (1456,1457,1458))
helm &= all(direct(r,"signal_out2",p,"set_targetlevel") for r in (mr,br) for p in range(1469,1477))
helm &= all(not direct(1404,"velocity_x_out",t,"set_force") for t in (1456,1457,1458))
helm &= all(not direct(1404,"velocity_y_out",p,"set_targetlevel") for p in range(1469,1477))

# main waypoint graph
wps={int(e.attrib["ID"]):e for e in main_scope_els if e.tag=="WayPoint" and e.attrib.get("ID","").isdigit()}
graph=collections.defaultdict(set)
for wid,e in wps.items():
    for k,v in e.attrib.items():
        if k.startswith("linkedto") and v.isdigit() and int(v) in wps:
            graph[wid].add(int(v));graph[int(v)].add(wid)
path_ids={w for w,e in wps.items() if e.attrib.get("spawn")=="Path"}
cargo_ids={w for w,e in wps.items() if e.attrib.get("spawn")=="Cargo"}
if path_ids:
    start=min(path_ids,key=lambda w:abs(float(wps[w].attrib.get("x","0"))-2700)+abs(float(wps[w].attrib.get("y","0"))))
    seen={start};dq=collections.deque([start])
    while dq:
        u=dq.popleft()
        for v in graph[u]:
            if v not in seen:seen.add(v);dq.append(v)
else:seen=set()
central=[w for w in path_ids if 700<=float(wps[w].attrib.get("x","0"))<=4750]
ai_ok=all(w in seen for w in central) and any(w in seen and float(wps[w].attrib.get("x","0"))<0 for w in path_ids) and any(w in seen and float(wps[w].attrib.get("x","0"))>5200 for w in path_ids)

# custom-core cheat scan (main scope only)
forbidden=[]
for e in main_scope_els:
    if e.tag!="Item":continue
    try:x,y,w,h=[float(z) for z in e.attrib.get("rect","0,0,0,0").split(",")];cx=x+w/2
    except:continue
    if not 700<=cx<=4750:continue
    if e.attrib.get("identifier","").endswith("wire"):continue
    if e.attrib.get("InvulnerableToDamage","False").lower()=="true":forbidden.append((e.attrib.get("ID"),e.attrib.get("identifier"),"InvulnerableToDamage"))
    if e.attrib.get("indestructible","false").lower()=="true":forbidden.append((e.attrib.get("ID"),e.attrib.get("identifier"),"indestructible"))

checks={
    "scoped_entity_reference_integrity":all_scopes_ok,
    "root_metadata":root.attrib.get("tier")=="3" and root.attrib.get("class")=="Attack" and root.attrib.get("dimensions")=="10369,1680" and root.attrib.get("cargocapacity")=="480" and root.attrib.get("requiredcontentpackages")=="Vanilla, Home & Harbor Expansion" and "previewimage" not in root.attrib,
    "name_exact_unicode":[ord(x) for x in root.attrib.get("name","")[:4]]==[0x4e7e,0x5143,0xb7,0x6781],
    "physical_dimensions_match":abs(pw-10369)<=2 and abs(ph-1680)<=2,
    "cargo_40_uld":c["descendantunitloaddevice"]==40,
    "known_fixed_storage_ge_2556":storage>=2556,
    "reactor_architecture":c["reactor1"]==1 and c["singularityreactor"]==1 and c["singularityreactorstabilizer1"]==3,
    "battery_12":c["descendantbattery"]==12,
    "oxygen_4":c["descendantoxygengenerator"]==4,
    "propulsion_2_plus_1":c["descendantlargeengine"]==2 and c["plasmathruster"]==1,
    "ballast_and_sumps":c["descendantpump"]>=8 and c["descendantsmallpump"]>=12 and c["waterdetector"]>=16,
    "eva_survival":c["descendantdivingsuitlocker"]==24 and c["descendantoxygentankshelf"]==12 and c["extinguisher"]==24,
    "weapons_16":weapons==16,
    "docks_4":sum(c[k] for k in ("descendantdockinghatch","dockinghatch","descendantdockingport","dockingport"))==4,
    "nav_2_with_manual_failover":c["descendantnavigationterminal"]==2 and helm,
    "cargo_spawns_ge_6":len(cargo_ids)>=6,
    "central_ai_path_connected":ai_ok,
    "no_custom_core_invulnerability":not forbidden
}
rec={
    "schema":"qyz.omega.owner-review.master-gate.scoped.v2",
    "status":"PASS" if all(checks.values()) else "FAIL",
    "runtime_test":False,
    "owner_acceptance_required_before_runtime":True,
    "physical_dimensions_m":[pw/100,ph/100],
    "endgame_fit_warning_expected":pw>8000 or ph>3200,
    "endgame_fit_not_tested":True,
    "counts":{"items_recursive":len(items),"hulls_main":sum(1 for e in main_scope_els if e.tag=="Hull"),"gaps_main":sum(1 for e in main_scope_els if e.tag=="Gap"),"waypoints_main":len(wps),"uld":c["descendantunitloaddevice"],"storage_known":storage,"weapons":weapons,"cargo_spawns":len(cargo_ids),"human_spawns":sum(1 for e in wps.values() if e.attrib.get("spawn")=="Human")},
    "checks":checks,
    "scope_reports":scope_reports,
    "forbidden_custom_core":forbidden,
    "sha256":hashlib.sha256(P.read_bytes()).hexdigest(),
    "output":str(P)
}
RECEIPT.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(rec,ensure_ascii=False,indent=2))
