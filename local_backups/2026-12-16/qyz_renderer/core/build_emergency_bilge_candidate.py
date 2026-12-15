from __future__ import annotations
import copy, json, pathlib, collections
import xml.etree.ElementTree as ET
import qyz_editor, qyz_iterate

SESSION="r18-selfloop"
state=qyz_iterate.load_state(SESSION)
base=state["accepted_revision"]
if base!="r0009":
    raise RuntimeError(f"expected r0009 base, got {base}")
rd=qyz_iterate.revision_dir(SESSION,base)
root=qyz_editor._load_root(rd/"ship.sub")
db,dirs,missing=qyz_iterate.content_db(root)

items={e.attrib.get("ID"):e for e in list(root) if e.tag=="Item" and e.attrib.get("ID")}
pump_ids=["2023","2029","2035","2041","2047","2053","2059","2065"]
fast_id="2116"

def conn(item,name):
    cp=item.find("ConnectionPanel")
    if cp is None: raise RuntimeError(f"{item.attrib.get('ID')} no ConnectionPanel")
    for c in list(cp):
        if c.attrib.get("name")==name:return c
    raise RuntimeError(f"{item.attrib.get('ID')} no connection {name}")

# Build current wire refs so the eight pump power wires can be removed cleanly.
wire_refs=collections.defaultdict(list)
for iid,it in items.items():
    cp=it.find("ConnectionPanel")
    if cp is None: continue
    for port in list(cp):
        if port.tag not in ("input","output"):continue
        for lk in port.findall("link"):
            w=lk.attrib.get("w")
            if w: wire_refs[w].append((iid,port.attrib.get("name",""),lk.attrib.get("i","")))

old_wires=set()
old_sources={}
for pid in pump_ids:
    p=conn(items[pid],"power_in")
    links=p.findall("link")
    if len(links)!=1: raise RuntimeError(f"pump {pid} expected exactly one power link, got {len(links)}")
    wid=links[0].attrib["w"]; old_wires.add(wid)
    old_sources[pid]=[x for x in wire_refs[wid] if x[0]!=pid]

# Remove old power links and wire items.
for it in list(root):
    if it.tag!="Item":continue
    cp=it.find("ConnectionPanel")
    if cp is not None:
        for port in list(cp):
            for lk in list(port.findall("link")):
                if lk.attrib.get("w") in old_wires:
                    port.remove(lk)
for it in list(root):
    if it.tag=="Item" and it.attrib.get("ID") in old_wires:
        root.remove(it)

items={e.attrib.get("ID"):e for e in list(root) if e.tag=="Item" and e.attrib.get("ID")}
next_id=max(int(e.attrib["ID"]) for e in list(root) if e.attrib.get("ID","").isdigit())+1
def alloc():
    global next_id
    v=str(next_id); next_id+=1; return v
def scrub(e):
    for k in list(e.attrib):
        if k in ("linked","contained","gap","ladders") or k.lower().startswith("linkedto"):e.attrib.pop(k,None)
    for n in e.iter():
        for lk in list(n.findall("link")):n.remove(lk)
        if n.tag=="ItemContainer":n.set("contained","")
def center(e):
    x,y,w,h=qyz_editor._parse_rect(e.attrib.get("rect","0,0,56,64"))
    return x+w/2,y-h/2
def set_center(e,cx,cy):
    x,y,w,h=qyz_editor._parse_rect(e.attrib.get("rect","0,0,56,64"))
    e.set("rect",",".join(map(qyz_iterate.fmt,(cx-w/2,cy+h/2,w,h))))

# Clone the already-proven internal FAST distributor style.
dist=copy.deepcopy(items[fast_id]); scrub(dist)
dist_id=alloc(); dist.set("ID",dist_id)
dist.set("name","QYZ INTERNAL EMERGENCY BILGE DISTRIBUTOR")
dist.set("HiddenInGame","True"); dist.set("InvulnerableToDamage","True")
dist.set("NonInteractable","True"); dist.set("AllowSwapping","False")
set_center(dist,3000,-720)
pd=dist.find("PowerDistributor")
if pd is not None: pd.set("CanBeOverloaded","False")
rep=dist.find("Repairable")
if rep is not None: rep.set("DeteriorationSpeed","0")
root.append(dist); items[dist_id]=dist

red_template=next(copy.deepcopy(e) for e in list(root) if e.tag=="Item" and e.attrib.get("identifier")=="redwire" and e.find("Wire") is not None)
created_wires=[]
def new_wire(aid,aname,bid,bname):
    a,b=items[aid],items[bid]; ac,bc=conn(a,aname),conn(b,bname)
    e=copy.deepcopy(red_template); scrub(e)
    wid=alloc();e.set("ID",wid);e.set("identifier","redwire")
    sx,sy=center(a);tx,ty=center(b)
    _,_,ww,wh=qyz_editor._parse_rect(e.attrib.get("rect","0,0,42,16"))
    e.set("rect",",".join(map(qyz_iterate.fmt,(sx-ww/2,sy+wh/2,ww,wh))))
    wn=e.find("Wire");wn.set("nodes",qyz_iterate.orthogonal_nodes(sx,sy,tx,ty,8.0))
    ET.SubElement(ac,"link",{"w":wid,"i":"0"});ET.SubElement(bc,"link",{"w":wid,"i":"1"})
    root.append(e);items[wid]=e;created_wires.append(wid)
    return wid

# FAST output_2 is free in r0009; keep outputs 0/1 unchanged.
if conn(items[fast_id],"power_out_2").findall("link"):
    raise RuntimeError("FAST power_out_2 is no longer free")
new_wire(fast_id,"power_out_2",dist_id,"power_in")
for idx,pid in enumerate(pump_ids):
    new_wire(dist_id,f"power_out_{idx}",pid,"power_in")

qyz_editor._normalize_for_save(root)
gate=qyz_editor.validate_root(root,db)
if missing:
    gate["errors"].append("required content package(s) not found locally: "+", ".join(missing));gate["pass"]=False
if not gate["pass"]:
    print(json.dumps({"status":"FAIL","gate":gate},ensure_ascii=False,indent=2));raise SystemExit(2)

cand=f"c{state['next_candidate']:04d}";state["next_candidate"]+=1
cd=qyz_iterate.candidate_dir(SESSION,cand);cd.mkdir(parents=True,exist_ok=True)
qyz_editor._write_sub(cd/"ship.sub",root)
render=qyz_iterate.render_bundle(root,cd,db)
ops=[{
    "op":"reroute_emergency_bilge_to_fast_bus",
    "base_revision":base,
    "fast_distributor":fast_id,
    "fast_output":"power_out_2",
    "emergency_distributor":dist_id,
    "pump_ids":pump_ids,
    "removed_power_wires":sorted(old_wires,key=int),
    "created_wires":created_wires,
    "old_sources":old_sources,
    "bounds":None
}]
report=qyz_iterate.prepare_report(root,db,missing,ops,render)
report.update({
    "candidate":cand,
    "label":"emergency-bilge-fast-bus-redundancy",
    "base_revision":base,
    "required_mod_dirs":[str(p) for p in dirs],
    "emergency_bilge":{
        "fast_distributor":fast_id,
        "emergency_distributor":dist_id,
        "pump_ids":pump_ids,
        "removed_power_wires":sorted(old_wires,key=int),
        "created_wires":created_wires
    }
})
qyz_iterate.save_json(cd/"report.json",report)
review=qyz_iterate.make_review(rd,cd,report);report["review"]=review
qyz_iterate.save_json(cd/"report.json",report)
state["candidates"][cand]={
    "label":report["label"],"base_revision":base,"status":"pending","dir":str(cd),
    "gate_pass":bool(report["gate"]["pass"]),"review":review,"created_at":qyz_iterate.now_stamp()
}
state["history"].append({"event":"candidate","candidate":cand,"base":base,"at":qyz_iterate.now_stamp()})
qyz_iterate.save_state(SESSION,state)
print(json.dumps({
    "status":"PASS","candidate":cand,"gate":gate,"ship":str(cd/"ship.sub"),
    "emergency_distributor":dist_id,"pump_ids":pump_ids,
    "removed_power_wires":sorted(old_wires,key=int),"created_wires":created_wires
},ensure_ascii=False,indent=2))
