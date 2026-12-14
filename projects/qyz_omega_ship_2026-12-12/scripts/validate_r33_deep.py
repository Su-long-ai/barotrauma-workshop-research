#!/usr/bin/env python3
import collections, gzip, json, pathlib, sys, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SUB = BASE / "runtime" / "QYZ_OMEGA_R33_RUNTIME" / "QYZ-OMEGA_RUNTIME_R33.sub"
OUT = BASE / "evidence" / "cloud" / "latest" / "DEEP_STATIC_RESULT.json"

root = ET.fromstring(gzip.decompress(SUB.read_bytes()))
entities = [e for e in root if e.attrib.get("ID")]
ids = [e.attrib["ID"] for e in entities]
by_id = {e.attrib["ID"]: e for e in entities}
checks = []

def record(name, passed, detail):
    checks.append({"check": name, "pass": bool(passed), "detail": detail})

# Global entity integrity.
dups = sorted(k for k,v in collections.Counter(ids).items() if v > 1)
record("unique_entity_ids", not dups, {"entities": len(ids), "duplicates": dups})

# Waypoint reference integrity + path graph.
bad_refs = []
path_wp = {}
for e in entities:
    if e.tag == "WayPoint" and e.attrib.get("spawn") == "Path":
        path_wp[e.attrib["ID"]] = e
    for k,v in e.attrib.items():
        if k.startswith("linkedto") or k in ("gap","ladders"):
            for z in v.split(","):
                if z and z not in by_id:
                    bad_refs.append((e.attrib["ID"], k, z))
record("waypoint_entity_refs", not bad_refs, bad_refs)

graph = {i:set() for i in path_wp}
for i,e in path_wp.items():
    for k,v in e.attrib.items():
        if k.startswith("linkedto") and v in graph:
            graph[i].add(v); graph[v].add(i)
seen=set(); comps=[]
for i in graph:
    if i in seen: continue
    stack=[i]; seen.add(i); comp=[]
    while stack:
        x=stack.pop(); comp.append(x)
        for y in graph[x]:
            if y not in seen:
                seen.add(y); stack.append(y)
    comps.append(comp)
sizes=sorted((len(c) for c in comps), reverse=True)
record("ai_path_graph_single_component",
       len(path_wp)==299 and sizes==[299],
       {"path_waypoints":len(path_wp),"component_sizes":sizes[:20]})

# Exact R33 continuous D1-D5 shaft binding.
shaft_expected_y = {-512,-384,-256,-128,0,128,256,384,512}
shaft_report={}
shaft_ok=True
for lid in ("1377","1386","1395"):
    bound=[]
    for i,e in path_wp.items():
        if e.attrib.get("ladders")==lid:
            bound.append({
                "wp":i,
                "x":int(float(e.attrib["x"])),
                "y":int(float(e.attrib["y"])),
                "gap":e.attrib.get("gap"),
            })
    ys={x["y"] for x in bound}
    gap_count=sum(1 for x in bound if x["gap"])
    item=by_id.get(lid)
    h=None
    if item is not None:
        try:h=abs(float(item.attrib.get("rect","0,0,0,0").split(",")[3]))
        except Exception:pass
    ok=(item is not None and item.attrib.get("identifier")=="dlcladder" and
        len(bound)==9 and ys==shaft_expected_y and gap_count==4 and h is not None and h>=1200)
    shaft_ok &= ok
    shaft_report[lid]={"ok":ok,"height":h,"bound":bound}
record("three_continuous_ai_shafts", shaft_ok, shaft_report)

# Build connection endpoints by wire ID.
wire_items={e.attrib["ID"]:e for e in entities if any(c.tag=="Wire" for c in e)}
endpoints=collections.defaultdict(list)
for e in entities:
    for cp in e.findall("ConnectionPanel"):
        for conn in list(cp):
            name=conn.attrib.get("name")
            if not name: continue
            for link in conn.findall("link"):
                w=link.attrib.get("w")
                endpoints[w].append({
                    "item":e.attrib["ID"],
                    "identifier":e.attrib.get("identifier"),
                    "port":name,
                    "i":link.attrib.get("i"),
                })

bad_wires=[]
for wid,eps in endpoints.items():
    if wid not in wire_items or len(eps)!=2:
        bad_wires.append({"wire":wid,"exists":wid in wire_items,"endpoints":eps})
record("referenced_wires_are_two_ended", not bad_wires,
       {"referenced":len(endpoints),"bad":bad_wires[:50]})

# Exact 12 shaft proximity auto-hatch circuits:
# MotionSensor(state_out) -> 4s OR(signal_in1), OR(signal_out) -> hatch(set_state).
sensor_ids=[str(2326+4*k) for k in range(12)]
circuits=[]
circuits_ok=True
for sid in sensor_ids:
    s=by_id.get(sid)
    info={"sensor":sid}
    ok=(s is not None and s.attrib.get("identifier")=="motiondetector")
    ms=next((c for c in s or [] if c.tag=="MotionSensor"),None)
    cp=next((c for c in s or [] if c.tag=="ConnectionPanel"),None)
    if ms is None or cp is None:
        ok=False
    else:
        ok &= (ms.attrib.get("RangeX")=="200" and ms.attrib.get("RangeY")=="320" and
               ms.attrib.get("DetectOffset")=="0,0" and ms.attrib.get("UpdateInterval")=="0.05")
        state=next((x for x in cp if x.attrib.get("name")=="state_out"),None)
        links=state.findall("link") if state is not None else []
        if len(links)!=1:
            ok=False
        else:
            inwire=links[0].attrib.get("w")
            eps=endpoints.get(inwire,[])
            other=[x for x in eps if x["item"]!=sid]
            if len(other)!=1 or other[0]["identifier"]!="orcomponent" or other[0]["port"]!="signal_in1":
                ok=False
            else:
                oid=other[0]["item"]; o=by_id.get(oid)
                oc=next((c for c in o or [] if c.tag=="OrComponent"),None)
                ocp=next((c for c in o or [] if c.tag=="ConnectionPanel"),None)
                ok &= (oc is not None and oc.attrib.get("TimeFrame")=="4")
                out=next((x for x in ocp or [] if x.attrib.get("name")=="signal_out"),None)
                olinks=out.findall("link") if out is not None else []
                if len(olinks)!=1:
                    ok=False
                else:
                    outwire=olinks[0].attrib.get("w")
                    oeps=endpoints.get(outwire,[])
                    target=[x for x in oeps if x["item"]!=oid]
                    if len(target)!=1 or target[0]["identifier"]!="descendanthatchwbuttons" or target[0]["port"]!="set_state":
                        ok=False
                    else:
                        info.update({"or":oid,"hatch":target[0]["item"],"input_wire":inwire,"output_wire":outwire})
    info["ok"]=bool(ok)
    circuits_ok &= bool(ok)
    circuits.append(info)
record("twelve_motion_or_hatch_circuits", circuits_ok and len(circuits)==12, circuits)

# Cooling flow/topology invariants.
stabs=[e for e in entities if e.attrib.get("identifier")=="singularityreactorstabilizer1"]
stab_flow=[]
for s in stabs:
    p=next((c for c in s if c.tag=="Pump"),None)
    stab_flow.append(float(p.attrib.get("MaxFlow","0")) if p is not None else 0)
makeup=by_id.get("463")
mp=next((c for c in makeup or [] if c.tag=="Pump"),None)
makeup_flow=float(mp.attrib.get("MaxFlow","0")) if mp is not None else 0
demand=sum(stab_flow)
record("coolant_flow_margin",
       len(stabs)==3 and demand==150 and makeup_flow==240 and makeup_flow>demand,
       {"stabilizer_flows":stab_flow,"demand":demand,"makeup":makeup_flow,"margin":makeup_flow-demand})

coolant=by_id.get("452")
gap=by_id.get("1141")
record("coolant_topology",
       coolant is not None and coolant.tag=="Hull" and coolant.attrib.get("water")=="37632" and
       gap is not None and gap.tag=="Gap" and gap.attrib.get("IsDisabled","false").lower()=="false",
       {"coolant_hull":None if coolant is None else coolant.attrib,
        "dav_gap":None if gap is None else gap.attrib})

# Critical-system redundancy on the exact artifact.
idents=collections.Counter(e.attrib.get("identifier") for e in entities if e.tag=="Item")
turrets=sum(1 for e in entities if e.tag=="Item" and any(c.tag=="Turret" for c in e))
metrics={
    "oxygen_generators":idents["descendantoxygengenerator"],
    "pumps":idents["descendantsmallpump"]+idents["descendantpump"],
    "engines":idents["descendantlargeengine"]+idents["descendantengine"],
    "batteries":idents["descendantbattery"],
    "supercapacitors":idents["descendantsupercapacitor"],
    "navigation_terminals":idents["descendantnavigationterminal"],
    "turrets":turrets,
}
record("critical_system_redundancy",
       metrics["oxygen_generators"]>=4 and metrics["pumps"]>=20 and metrics["engines"]>=3 and
       metrics["batteries"]>=10 and metrics["supercapacitors"]>=8 and
       metrics["navigation_terminals"]>=2 and metrics["turrets"]>=12,
       metrics)

result={"artifact":str(SUB.relative_to(BASE)).replace("\\","/"),"checks":checks}
result["pass"]=all(x["pass"] for x in checks)
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=True,indent=2))
raise SystemExit(0 if result["pass"] else 2)
