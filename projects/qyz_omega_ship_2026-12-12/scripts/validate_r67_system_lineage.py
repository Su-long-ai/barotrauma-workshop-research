#!/usr/bin/env python3
from __future__ import annotations
import gzip,json,pathlib,sys,xml.etree.ElementTree as ET
from collections import defaultdict

if len(sys.argv)<4:
    raise SystemExit("usage: validate_r67_system_lineage.py <r38.sub> <r41.sub> <r67.sub> [out.json]")
p38,p41,p67=map(pathlib.Path,sys.argv[1:4])
outp=pathlib.Path(sys.argv[4]) if len(sys.argv)>4 else pathlib.Path("R67_SYSTEM_LINEAGE.json")

def root(p):
    raw=p.read_bytes()
    return ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)
r38,r41,r67=map(root,(p38,p41,p67))

def items(r):
    xs=[e for e in list(r) if e.tag=="Item" and e.attrib.get("ID")]
    d={e.attrib["ID"]:e for e in xs}
    assert len(d)==len(xs)
    return d
i38,i41,i67=map(items,(r38,r41,r67))

def exact(a,b): return ET.tostring(a,encoding="utf-8")==ET.tostring(b,encoding="utf-8")
def canon_without_rect(e):
    c=ET.fromstring(ET.tostring(e,encoding="utf-8"))
    c.attrib.pop("rect",None)
    return ET.tostring(c,encoding="utf-8")

def canon_without_rect_and_connectionpanel(e):
    c=ET.fromstring(ET.tostring(e,encoding="utf-8"))
    c.attrib.pop("rect",None)
    for child in list(c):
        if child.tag=="ConnectionPanel":
            c.remove(child)
    return ET.tostring(c,encoding="utf-8")
def has_component(e,name): return e.find(name) is not None
def ids_with_component(d,name): return {iid for iid,e in d.items() if has_component(e,name)}
def ident(e): return e.attrib.get("identifier","")

# Weapon lineage: exact serialized weapon turret entities from the proven R38 16/16 gate.
w38={iid for iid,e in i38.items() if has_component(e,"Turret") and ident(e)!="plasmathruster"}
w67={iid for iid,e in i67.items() if has_component(e,"Turret") and ident(e)!="plasmathruster"}
assert len(w38)==16,(len(w38),sorted((x,ident(i38[x])) for x in w38))
assert w38==w67,(sorted(w38-w67),sorted(w67-w38))
weapon_changed_exact=[iid for iid in sorted(w38,key=int) if not exact(i38[iid],i67[iid])]
weapon_function_changed=[iid for iid in sorted(w38,key=int) if canon_without_rect(i38[iid])!=canon_without_rect(i67[iid])]
weapon_core_changed=[iid for iid in sorted(w38,key=int) if canon_without_rect_and_connectionpanel(i38[iid])!=canon_without_rect_and_connectionpanel(i67[iid])]
weapon_diffs={}
for iid in weapon_function_changed:
    a=i38[iid];b=i67[iid]
    keys=sorted(set(a.attrib)|set(b.attrib))
    attr_diff={k:{"r38":a.attrib.get(k),"r67":b.attrib.get(k)} for k in keys if k!="rect" and a.attrib.get(k)!=b.attrib.get(k)}
    ca={c.tag:ET.tostring(c,encoding="unicode") for c in list(a)}
    cb={c.tag:ET.tostring(c,encoding="unicode") for c in list(b)}
    child_changed=sorted(k for k in set(ca)|set(cb) if ca.get(k)!=cb.get(k))
    weapon_diffs[iid]={"identifier":ident(b),"attr_diff":attr_diff,"child_tags_changed":child_changed}

# Propulsion/helm lineage from the proven R38 mobility gate.
eng38=ids_with_component(i38,"Engine"); eng67=ids_with_component(i67,"Engine")
steer38=ids_with_component(i38,"Steering"); steer67=ids_with_component(i67,"Steering")
assert eng38==eng67,(eng38,eng67)
assert steer38==steer67,(steer38,steer67)
engine_changed=[iid for iid in sorted(eng38,key=int) if not exact(i38[iid],i67[iid])]
engine_function_changed=[iid for iid in sorted(eng38,key=int) if canon_without_rect(i38[iid])!=canon_without_rect(i67[iid])]
engine_core_changed=[iid for iid in sorted(eng38,key=int) if canon_without_rect_and_connectionpanel(i38[iid])!=canon_without_rect_and_connectionpanel(i67[iid])]
steering_changed=[iid for iid in sorted(steer38,key=int) if not exact(i38[iid],i67[iid])]
steering_function_changed=[iid for iid in sorted(steer38,key=int) if canon_without_rect(i38[iid])!=canon_without_rect(i67[iid])]
steering_core_changed=[iid for iid in sorted(steer38,key=int) if canon_without_rect_and_connectionpanel(i38[iid])!=canon_without_rect_and_connectionpanel(i67[iid])]

# Pump functional configuration may move geometrically in R61/R62, but its serialized
# functional state/components must otherwise match the R41 severe-breach-ready lineage.
pump41=ids_with_component(i41,"Pump"); pump67=ids_with_component(i67,"Pump")
common_pumps=pump41 & pump67
removed_pumps=pump41-pump67
added_pumps=pump67-pump41
pump_function_changed=[
    iid for iid in sorted(common_pumps,key=int)
    if canon_without_rect(i41[iid])!=canon_without_rect(i67[iid])
]
# R64 deliberately cuts three motion-sensor wires from D4-D5 hatch set_state,
# but pump entities themselves should not change functionally.
# Pump drift is reported rather than rejected here; later pump geometry and dynamic gates
# are the authority because R61/R62 intentionally moved maintenance targets.

# R64 singularity stabilizer repair must be retained exactly as a semantic relation.
reactors=[e for e in i67.values() if ident(e)=="singularityreactor"]
stabs=sorted([e for e in i67.values() if ident(e)=="singularityreactorstabilizer1"],key=lambda e:int(e.attrib["ID"]))
assert len(reactors)==1 and len(stabs)==3,(len(reactors),len(stabs))
reactor=reactors[0]; rid=reactor.attrib["ID"]; sids=[e.attrib["ID"] for e in stabs]
assert reactor.attrib.get("linked","").split(",")==sids,(rid,reactor.attrib.get("linked"),sids)
stabilizer_reverse_links=[e.attrib.get("linked") for e in stabs]
# Runtime Home & Harbor SingularityReactor.OnMapLoaded() enumerates reactor.item.linkedTo.
# No stabilizer-side code consumes linkedTo, so reverse serialization is not required
# for containment; retain it as an official/editor symmetry observation only.

# R61J/K dual power crossfeeds are retained with exact intended endpoints.
def wire_endpoints(d,wid):
    eps=[]
    for iid,e in d.items():
        cp=e.find("ConnectionPanel")
        if cp is None: continue
        for p in list(cp):
            for lk in p.findall("link"):
                if lk.attrib.get("w")==wid:
                    eps.append((iid,p.tag,p.attrib.get("name",""),lk.attrib.get("i","")))
    return sorted(eps)
assert "2546" in i67 and ident(i67["2546"])=="redwire"
assert "2547" in i67 and ident(i67["2547"])=="redwire"
xf={
 "2546":wire_endpoints(i67,"2546"),
 "2547":wire_endpoints(i67,"2547"),
}
assert xf["2546"]==sorted([("1648","output","power","1"),("2217","input","power_in","0")]),xf["2546"]
assert xf["2547"]==sorted([("1648","output","power","1"),("2201","input","power_in","0")]),xf["2547"]

# R64 manual D4-D5 hatches: auto-open output wires remain absent, physical links remain.
for wid in ("2340","2356","2372"):
    assert wid not in i67,wid
hatches={"1385":"1853","1394":"1857","1403":"1861"}
for iid,gid in hatches.items():
    e=i67[iid]
    assert ident(e)=="descendanthatchwbuttons",(iid,ident(e))
    assert e.attrib.get("linked")==gid,(iid,e.attrib.get("linked"),gid)
    cp=e.find("ConnectionPanel");assert cp is not None
    ss=next(p for p in list(cp) if p.tag=="input" and p.attrib.get("name")=="set_state")
    assert len(ss.findall("link"))==0,(iid,[x.attrib for x in ss.findall("link")])

# Severe-breach target wall from R41 remains byte-identical. AI response still requires
# re-test because the navigation graph changed later.
st41={e.attrib["ID"]:e for e in list(r41) if e.tag=="Structure" and e.attrib.get("ID")}
st67={e.attrib["ID"]:e for e in list(r67) if e.tag=="Structure" and e.attrib.get("ID")}
breach_wall_present_r41="1319" in st41
breach_wall_present_r67="1319" in st67
breach_wall_identical=(
    breach_wall_present_r41 and breach_wall_present_r67 and exact(st41["1319"],st67["1319"])
)
# R41's severe-breach target ID is historical evidence, not a final-R67 invariant:
# later structure composition changed and AI navigation definitely changed. The severe
# breach scenario is therefore a mandatory dynamic rerun on the final candidate.

# Report useful component counts, including whether oxygen components are serialized.
component_names=["Turret","Engine","Steering","Pump","PowerContainer","OxygenGenerator","Vent","Reactor"]
counts={}
for name in component_names:
    counts[name]={"r38":len(ids_with_component(i38,name)),"r41":len(ids_with_component(i41,name)),"r67":len(ids_with_component(i67,name))}

report={
 "candidate":"R67-D5-MAINT-TOPOLOGY",
 "weapon_r38_16of16_entity_set_preserved":True,
 "weapon_turret_ids":sorted(map(int,w67)),
 "weapon_exact_xml_changed_ids":sorted(map(int,weapon_changed_exact)),
 "weapon_functional_xml_preserved_ignoring_rect":not weapon_function_changed,
 "weapon_function_changed_ids":sorted(map(int,weapon_function_changed)),
 "weapon_core_changed_excluding_connectionpanel_ids":sorted(map(int,weapon_core_changed)),
 "weapon_diffs":weapon_diffs,
 "engine_entity_set_preserved_from_r38":True,
 "engine_ids":sorted(map(int,eng67)),
 "engine_exact_xml_changed_ids":sorted(map(int,engine_changed)),
 "engine_function_changed_ids":sorted(map(int,engine_function_changed)),
 "engine_core_changed_excluding_connectionpanel_ids":sorted(map(int,engine_core_changed)),
 "steering_entity_set_preserved_from_r38":True,
 "steering_ids":sorted(map(int,steer67)),
 "steering_exact_xml_changed_ids":sorted(map(int,steering_changed)),
 "steering_function_changed_ids":sorted(map(int,steering_function_changed)),
 "steering_core_changed_excluding_connectionpanel_ids":sorted(map(int,steering_core_changed)),
 "r41_pumps_removed":sorted(map(int,removed_pumps)),
 "r67_pumps_added_since_r41":sorted(map(int,added_pumps)),
 "pump_id_lineage_changed":bool(removed_pumps or added_pumps),
 "common_pump_function_changed_ids":sorted(map(int,pump_function_changed)),
 "common_pump_functional_config_preserved_ignoring_rect":not pump_function_changed,
 "singularity_reactor_id":int(rid),
 "singularity_stabilizer_ids":list(map(int,sids)),
 "singularity_links_valid":True,
 "singularity_reactor_outgoing_links_valid":True,
 "singularity_stabilizer_reverse_links":stabilizer_reverse_links,
 "singularity_reverse_symmetry_present":stabilizer_reverse_links==[rid]*3,
 "singularity_reverse_symmetry_note":"Home & Harbor SingularityReactor.OnMapLoaded reads reactor.item.linkedTo; reverse stabilizer links are not consumed by reactor runtime logic.",
 "dual_crossfeeds":xf,
 "manual_d4_d5_hatches_valid":True,
 "r41_severe_breach_wall_1319_present_in_r41":breach_wall_present_r41,
 "r41_severe_breach_wall_1319_present_in_r67":breach_wall_present_r67,
 "r41_severe_breach_wall_1319_byte_identical":breach_wall_identical,
 "component_counts":counts,
 "inheritance":{
   "weapon_hardware":("R38 dynamic weapon result can be inherited for hardware/config" if not weapon_function_changed else "NOT inherited: serialized weapon config changed after R38; final R67 must rerun 16/16 real firing"),
   "mobility_hardware":("R38 mobility hardware/config can be inherited" if not engine_function_changed and not steering_function_changed else "NOT inherited as final verdict: propulsion/helm serialization changed after R38; rerun R67 mobility"),
   "pump_hardware":("R41 pump functional serialization retained for common pumps; geometry separately gated" if not pump_function_changed else "NOT inherited as final verdict for changed pump serialization; use R67 pump geometry + dynamic repair/drainage gates"),
   "severe_breach_ai":"NOT inherited: wall is unchanged, but AI navigation changed and must be dynamically re-run",
   "campaign":"NOT inherited as final acceptance: load/transition must be re-run on the final R67 candidate",
 },
 "static_pass":True,
}
outp.parent.mkdir(parents=True,exist_ok=True)
outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
