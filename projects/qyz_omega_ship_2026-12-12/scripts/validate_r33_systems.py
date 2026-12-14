#!/usr/bin/env python3
import collections, gzip, json, pathlib, xml.etree.ElementTree as ET

BASE=pathlib.Path(__file__).resolve().parents[1]
SUB=BASE/"runtime"/"QYZ_OMEGA_R33_RUNTIME"/"QYZ-OMEGA_RUNTIME_R33.sub"
OUT=BASE/"evidence"/"cloud"/"latest"/"SYSTEMS_STATIC_RESULT.json"
root=ET.fromstring(gzip.decompress(SUB.read_bytes()))
items={e.attrib["ID"]:e for e in root if e.tag=="Item" and "ID" in e.attrib}
checks=[]
def rec(name,p,detail):checks.append({"check":name,"pass":bool(p),"detail":detail})

# Collect power-port wire endpoints.
ends=collections.defaultdict(list)
for e in items.values():
    cp=e.find("ConnectionPanel")
    if cp is None:continue
    for port in cp:
        name=port.attrib.get("name","")
        if "power" not in name:continue
        for lk in port.findall("link"):
            ends[lk.attrib["w"]].append((e.attrib["ID"],e.attrib.get("identifier"),name))

bad=[{"wire":w,"endpoints":ep} for w,ep in ends.items() if len(ep)!=2]
rec("all_power_wires_two_ended",not bad,{"power_wires":len(ends),"bad":bad[:50]})

# Item-level power graph.
g=collections.defaultdict(set)
for ep in ends.values():
    node_ids=[x[0] for x in ep]
    for a in node_ids:
        for b in node_ids:
            if a!=b:g[a].add(b)
nodes=set(g)
for vs in g.values():nodes.update(vs)
seen=set();comps=[]
for n in nodes:
    if n in seen:continue
    st=[n];seen.add(n);c=[]
    while st:
        x=st.pop();c.append(x)
        for y in g[x]:
            if y not in seen:
                seen.add(y);st.append(y)
    comps.append(c)
comps.sort(key=len,reverse=True)

critical_idents={
 "descendantlargeengine","descendantengine","descendantoxygengenerator",
 "descendantpump","descendantsmallpump","descendantbattery",
 "descendantsupercapacitor","descendantnavigationterminal","reactor1","singularityreactor"
}
critical=[]
for i,e in items.items():
    has_turret=any(ch.tag=="Turret" for ch in e)
    if e.attrib.get("identifier") in critical_idents or has_turret:
        critical.append(i)
missing=[(i,items[i].attrib.get("identifier")) for i in critical if i not in nodes]
rec("all_critical_items_in_power_graph",not missing,missing)

comp_reports=[]
source_ok=True
distribution={"engines":[],"oxygen":[],"pumps":[],"turrets":[]}
for idx,c in enumerate(comps):
    reactors=[x for x in c if items[x].attrib.get("identifier") in ("reactor1","singularityreactor")]
    batteries=[x for x in c if items[x].attrib.get("identifier")=="descendantbattery"]
    caps=[x for x in c if items[x].attrib.get("identifier")=="descendantsupercapacitor"]
    engines=[x for x in c if items[x].attrib.get("identifier") in ("descendantengine","descendantlargeengine")]
    oxygen=[x for x in c if items[x].attrib.get("identifier")=="descendantoxygengenerator"]
    pumps=[x for x in c if items[x].attrib.get("identifier") in ("descendantpump","descendantsmallpump")]
    turrets=[x for x in c if any(ch.tag=="Turret" for ch in items[x])]
    nav=[x for x in c if items[x].attrib.get("identifier")=="descendantnavigationterminal"]
    source_ok &= len(reactors)>=1 and (len(batteries)+len(caps))>=1
    distribution["engines"].append(len(engines));distribution["oxygen"].append(len(oxygen))
    distribution["pumps"].append(len(pumps));distribution["turrets"].append(len(turrets))
    comp_reports.append({"index":idx,"nodes":len(c),"reactors":reactors,"batteries":batteries,
                         "supercapacitors":caps,"engines":engines,"oxygen":oxygen,
                         "pumps":pumps,"turrets":turrets,"navigation":nav})
rec("each_power_domain_has_generation_and_storage",
    len(comps)==2 and source_ok,
    comp_reports)
rec("critical_loads_split_across_two_power_domains",
    all(x>0 for x in distribution["engines"]) and
    all(x>0 for x in distribution["oxygen"]) and
    all(x>0 for x in distribution["pumps"]) and
    all(x>0 for x in distribution["turrets"]),
    distribution)

# Required control/power ports.
def links(e,name):
    cp=e.find("ConnectionPanel")
    if cp is None:return []
    p=next((x for x in cp if x.attrib.get("name")==name),None)
    return [] if p is None else [z.attrib.get("w") for z in p.findall("link")]

engine_diag=[]; engines_ok=True
for e in items.values():
    if e.attrib.get("identifier") in ("descendantengine","descendantlargeengine"):
        d={"id":e.attrib["ID"],"power_in":links(e,"power_in"),"set_force":links(e,"set_force")}
        d["ok"]=bool(d["power_in"] and d["set_force"]);engines_ok&=d["ok"];engine_diag.append(d)
rec("all_main_engines_powered_and_commanded",engines_ok and len(engine_diag)==3,engine_diag)

oxy_diag=[];oxy_ok=True
for e in items.values():
    if e.attrib.get("identifier")=="descendantoxygengenerator":
        d={"id":e.attrib["ID"],"power_in":links(e,"power_in")}
        d["ok"]=bool(d["power_in"]);oxy_ok&=d["ok"];oxy_diag.append(d)
rec("all_oxygen_generators_powered",oxy_ok and len(oxy_diag)==4,oxy_diag)

pump_diag=[];pump_ok=True
for e in items.values():
    if e.attrib.get("identifier") in ("descendantpump","descendantsmallpump"):
        controls=links(e,"set_targetlevel")+links(e,"set_active")+links(e,"set_speed")+links(e,"toggle")
        d={"id":e.attrib["ID"],"identifier":e.attrib.get("identifier"),"power_in":links(e,"power_in"),"control":controls}
        d["ok"]=bool(d["power_in"] and controls);pump_ok&=d["ok"];pump_diag.append(d)
rec("all_ship_pumps_powered_and_controlled",pump_ok and len(pump_diag)==28,pump_diag)

tur_diag=[];tur_ok=True
for e in items.values():
    if not any(ch.tag=="Turret" for ch in e):continue
    ident=e.attrib.get("identifier")
    power=links(e,"power_in")
    # Plasma thruster is represented by a Turret component but is propulsion, not a weapon.
    if ident=="plasmathruster":
        command=links(e,"set_force")
    else:
        command=links(e,"trigger_in")
    d={"id":e.attrib["ID"],"identifier":ident,"power_in":power,"command":command}
    d["ok"]=bool(power and command);tur_ok&=d["ok"];tur_diag.append(d)
rec("all_turret_components_powered_and_commanded",tur_ok and len(tur_diag)==17,tur_diag)

# Storage diagnostics. A charged device with no power_out is not an automatic failure,
# but is surfaced explicitly because it cannot source downstream loads by wiring.
storage_diag=[]
for e in items.values():
    if e.attrib.get("identifier") in ("descendantbattery","descendantsupercapacitor"):
        storage_diag.append({"id":e.attrib["ID"],"identifier":e.attrib.get("identifier"),
                             "power_in":links(e,"power_in"),"power_out":links(e,"power_out")})
orphan=[x for x in storage_diag if x["power_in"] and not x["power_out"]]
rec("storage_has_no_unexpected_orphans",len(orphan)<=1,
    {"orphan_output_storage":orphan,"all_storage":storage_diag})

result={"checks":checks,"pass":all(x["pass"] for x in checks)}
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=True,indent=2))
raise SystemExit(0 if result["pass"] else 2)
