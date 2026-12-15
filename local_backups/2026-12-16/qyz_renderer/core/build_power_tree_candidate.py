from __future__ import annotations
import copy, json, pathlib, collections
import qyz_editor, qyz_iterate

SESSION="r18-selfloop"
state=qyz_iterate.load_state(SESSION)
base=state["accepted_revision"]
rd=qyz_iterate.revision_dir(SESSION,base)
root=qyz_editor._load_root(rd/"ship.sub")
db,dirs,missing=qyz_iterate.content_db(root)

def byid():
    return {e.attrib.get("ID"):e for e in list(root) if e.tag=="Item" and e.attrib.get("ID")}
items=byid()

# reactor startup state
for iid, comp_tag in (("1445","Reactor"),("1446","SingularityReactor")):
    comp=items[iid].find(comp_tag)
    comp.set("PowerOn","True")
    comp.set("AutoTemp","True")
    if iid=="1445":
        comp.set("MaxPowerOutput","16000")
        # Match official ready-on player submarines (R-29/Winterhalter/PowerTestSub).
        comp.set("LastUserWasPlayer","True")
    if iid=="1446":
        comp.set("MaxPowerOutput","12000")

def conn(item,name):
    cp=item.find("ConnectionPanel")
    if cp is None: raise RuntimeError(f"{item.attrib.get('ID')} no ConnectionPanel")
    for c in list(cp):
        if c.attrib.get("name")==name:
            return c
    raise RuntimeError(f"{item.attrib.get('ID')} no conn {name}")

# Build wire ownership before deletion.
wire_refs=collections.defaultdict(list)
for iid,item in items.items():
    cp=item.find("ConnectionPanel")
    if cp is None: continue
    for port in list(cp):
        if port.tag not in ("input","output"): continue
        for lk in port.findall("link"):
            w=lk.attrib.get("w")
            if w:
                wire_refs[w].append((iid,port.attrib.get("name",""),port.tag,lk.attrib.get("i","")))

bus_ids=[str(i) for i in range(1641,1649)]
sources={"1641":"1445","1642":"1445","1643":"1445","1644":"1445","1645":"1445","1646":"1445","1647":"1445","1648":"1446"}
loads={}
wires_to_delete=set()
for bid in bus_ids:
    p=conn(items[bid],"power")
    peers=[]
    for lk in list(p.findall("link")):
        wid=lk.attrib.get("w","")
        if not wid: continue
        wires_to_delete.add(wid)
        for iid,pname,ptag,idx in wire_refs.get(wid,[]):
            if iid==bid: continue
            if iid==sources[bid] and pname=="power_out": continue
            peers.append((iid,pname))
    loads[bid]=peers

# Remove old bus-star wires and their links.
for item in list(root):
    if item.tag!="Item": continue
    cp=item.find("ConnectionPanel")
    if cp is not None:
        for port in list(cp):
            for lk in list(port.findall("link")):
                if lk.attrib.get("w") in wires_to_delete:
                    port.remove(lk)
for item in list(root):
    if item.tag=="Item" and item.attrib.get("ID") in wires_to_delete:
        root.remove(item)

items=byid()
next_id=max(int(e.attrib["ID"]) for e in list(root) if e.attrib.get("ID","").isdigit())+1
def alloc():
    global next_id
    v=str(next_id); next_id+=1; return v

# Templates.
dist_template=copy.deepcopy(items["425"])
red_template=next(copy.deepcopy(e) for e in list(root) if e.tag=="Item" and e.attrib.get("identifier")=="redwire" and e.find("Wire") is not None)
blue_template=next(copy.deepcopy(e) for e in list(root) if e.tag=="Item" and e.attrib.get("identifier")=="bluewire" and e.find("Wire") is not None)

def scrub_graph(e):
    for k in list(e.attrib):
        if k in ("linked","contained","gap","ladders") or k.lower().startswith("linkedto"):
            e.attrib.pop(k,None)
    for n in e.iter():
        for lk in list(n.findall("link")):
            n.remove(lk)
        if n.tag=="ItemContainer":
            n.set("contained","")

def set_center(e,cx,cy):
    x,y,w,h=qyz_editor._parse_rect(e.attrib.get("rect","0,0,56,64"))
    e.set("rect",",".join(map(qyz_iterate.fmt,(cx-w/2,cy+h/2,w,h))))

created_dists=[]
def new_dist(cx,cy,label):
    e=copy.deepcopy(dist_template)
    scrub_graph(e)
    iid=alloc(); e.set("ID",iid)
    e.set("name",label)
    e.set("HiddenInGame","True")
    e.set("InvulnerableToDamage","True")
    e.set("NonInteractable","True")
    e.set("AllowSwapping","False")
    set_center(e,cx,cy)
    pd=e.find("PowerDistributor")
    if pd is not None:
        pd.set("CanBeOverloaded","False")
    rep=e.find("Repairable")
    if rep is not None:
        rep.set("DeteriorationSpeed","0")
    root.append(e)
    created_dists.append(iid)
    items[iid]=e
    return iid

created_wires=[]
def new_wire(aid,aname,bid,bname,wire_ident="redwire"):
    a=items[aid]; b=items[bid]
    ac=conn(a,aname); bc=conn(b,bname)
    template=red_template if wire_ident=="redwire" else blue_template
    e=copy.deepcopy(template); scrub_graph(e)
    wid=alloc(); e.set("ID",wid); e.set("identifier",wire_ident)
    sx,sy=qyz_iterate.item_center(a); tx,ty=qyz_iterate.item_center(b)
    _,_,ww,wh=qyz_editor._parse_rect(e.attrib.get("rect","0,0,42,16"))
    e.set("rect",",".join(map(qyz_iterate.fmt,(sx-ww/2,sy+wh/2,ww,wh))))
    wn=e.find("Wire")
    wn.set("nodes",qyz_iterate.orthogonal_nodes(sx,sy,tx,ty,8.0))
    ac.append(__import__("xml.etree.ElementTree",fromlist=["Element"]).Element("link",{"w":wid,"i":"0"}))
    bc.append(__import__("xml.etree.ElementTree",fromlist=["Element"]).Element("link",{"w":wid,"i":"1"}))
    root.append(e); items[wid]=e; created_wires.append(wid)
    return wid

# Split generation by response profile:
# - conventional main reactor: command/life/utility/core/weapon/emergency
# - singularity reactor: propulsion + special high-transient loads
main_dist=new_dist(2650,620,"QYZ INTERNAL MAIN DISTRIBUTOR")
new_wire("1445","power_out",main_dist,"power_in")
main_buses=["1641","1642","1643","1644","1646","1647"]
for idx,bid in enumerate(main_buses):
    new_wire(main_dist,f"power_out_{idx}",bid,"power")

fast_dist=new_dist(3500,250,"QYZ INTERNAL FAST DISTRIBUTOR")
new_wire("1446","power_out",fast_dist,"power_in")
new_wire(fast_dist,"power_out_0","1645","power")
new_wire(fast_dist,"power_out_1","1648","power")

# Per-domain hidden distributor chains. Existing visible junctions remain the maintainable domain breaker.
positions={
"1641":(1280,600),"1642":(1850,600),"1643":(2450,360),"1644":(2050,-100),
"1645":(3650,-340),"1646":(2750,-340),"1647":(3250,-620),"1648":(3500,140)
}
domain_nodes={}
for bid in bus_ids:
    peers=list(loads[bid])
    bx,by=positions[bid]
    chain=[]
    # first distributor
    d=new_dist(bx,by,f"QYZ INTERNAL DOMAIN {bid}-0"); chain.append(d)
    new_wire(bid,"power",d,"power_in")
    current=d; stage=0
    while len(peers)>8:
        # Seven real loads + one downstream distributor.
        for outidx in range(7):
            iid,pname=peers.pop(0)
            new_wire(current,f"power_out_{outidx}",iid,pname)
        stage+=1
        nd=new_dist(bx+70*stage,by-70*stage,f"QYZ INTERNAL DOMAIN {bid}-{stage}")
        new_wire(current,"power_out_7",nd,"power_in")
        chain.append(nd); current=nd
    for outidx,(iid,pname) in enumerate(peers):
        new_wire(current,f"power_out_{outidx}",iid,pname)
    domain_nodes[bid]=chain

# Repair two inherited 8-way signal fan-outs using one hidden relay stage each.
# Keep four pump targets direct, use the fifth slot to feed the splitter, then
# fan the remaining four targets from the splitter.
signal_splitters=[]
for source_id in ("1934","1935"):
    source=items[source_id]
    sport=conn(source,"signal_out2")
    old_wires=[lk.attrib.get("w","") for lk in list(sport.findall("link")) if lk.attrib.get("w")]
    targets=[]
    # Rebuild current refs after power graph changes; signal wires are untouched.
    current_refs=collections.defaultdict(list)
    for iid,it in items.items():
        cp=it.find("ConnectionPanel") if it.tag=="Item" else None
        if cp is None: continue
        for port in list(cp):
            if port.tag not in ("input","output"): continue
            for lk in port.findall("link"):
                w=lk.attrib.get("w")
                if w: current_refs[w].append((iid,port.attrib.get("name",""),port.tag))
    for wid in old_wires:
        for iid,pname,ptag in current_refs.get(wid,[]):
            if iid!=source_id:
                targets.append((iid,pname))
    # Delete old fan-out wires from both ends and from root.
    oldset=set(old_wires)
    for it in list(root):
        if it.tag!="Item": continue
        cp=it.find("ConnectionPanel")
        if cp is not None:
            for port in list(cp):
                for lk in list(port.findall("link")):
                    if lk.attrib.get("w") in oldset:
                        port.remove(lk)
    for it in list(root):
        if it.tag=="Item" and it.attrib.get("ID") in oldset:
            root.remove(it)
            items.pop(it.attrib.get("ID"),None)

    relay=copy.deepcopy(source)
    scrub_graph(relay)
    rid=alloc(); relay.set("ID",rid)
    relay.set("HiddenInGame","True")
    relay.set("InvulnerableToDamage","True")
    relay.set("NonInteractable","True")
    sx,sy=qyz_iterate.item_center(source)
    set_center(relay,sx+48,sy-48)
    root.append(relay); items[rid]=relay; signal_splitters.append(rid)

    # Four direct outputs + one splitter feed = five links on the source terminal.
    for iid,pname in targets[:4]:
        new_wire(source_id,"signal_out2",iid,pname,"bluewire")
    new_wire(source_id,"signal_out2",rid,"signal_in2","bluewire")
    for iid,pname in targets[4:]:
        new_wire(rid,"signal_out2",iid,pname,"bluewire")

# Normalize and validate with current stricter gate.
qyz_editor._normalize_for_save(root)
gate=qyz_editor.validate_root(root,db)
if missing:
    gate["errors"].append("required content package(s) not found locally: "+", ".join(missing))
    gate["pass"]=False
if not gate["pass"]:
    print(json.dumps({"status":"FAIL","gate":gate,"loads":loads,"created_distributors":len(created_dists)},ensure_ascii=False,indent=2))
    raise SystemExit(2)

cand=f"c{state['next_candidate']:04d}"
state["next_candidate"]+=1
cd=qyz_iterate.candidate_dir(SESSION,cand); cd.mkdir(parents=True,exist_ok=True)
qyz_editor._write_sub(cd/"ship.sub",root)
render=qyz_iterate.render_bundle(root,cd,db)
ops=[{
    "op":"rebuild_power_distribution_tree",
    "base_revision":base,
    "removed_star_wires":len(wires_to_delete),
    "created_distributors":len(created_dists),
    "created_wires":len(created_wires),
    "domain_load_counts":{k:len(v) for k,v in loads.items()},
    "domain_distributor_counts":{k:len(v) for k,v in domain_nodes.items()},
    "signal_splitters":signal_splitters,
    "reactor_startup":{"1445":["PowerOn=True","AutoTemp=True","LastUserWasPlayer=True","MaxPowerOutput=16000"],"1446":["PowerOn=True","AutoTemp=True","MaxPowerOutput=12000"]},
    "bounds":None
}]
report=qyz_iterate.prepare_report(root,db,missing,ops,render)
report.update({
    "candidate":cand,
    "label":"legal-hierarchical-power-distribution",
    "base_revision":base,
    "required_mod_dirs":[str(p) for p in dirs],
    "power_tree":{
        "main_distributor":main_dist,
        "domain_nodes":domain_nodes,
        "created_distributors":created_dists,
        "removed_star_wires":sorted(wires_to_delete,key=lambda x:int(x)),
        "created_wires":created_wires
    }
})
qyz_iterate.save_json(cd/"report.json",report)
review=qyz_iterate.make_review(rd,cd,report)
report["review"]=review
qyz_iterate.save_json(cd/"report.json",report)
state["candidates"][cand]={
    "label":report["label"],"base_revision":base,"status":"pending","dir":str(cd),
    "gate_pass":bool(report["gate"]["pass"]),"review":review,"created_at":qyz_iterate.now_stamp()
}
state["history"].append({"event":"candidate","candidate":cand,"base":base,"at":qyz_iterate.now_stamp()})
qyz_iterate.save_state(SESSION,state)
print(json.dumps({
    "status":"PASS","candidate":cand,"gate":gate,
    "removed_star_wires":len(wires_to_delete),
    "created_distributors":len(created_dists),
    "created_wires":len(created_wires),
    "domain_load_counts":{k:len(v) for k,v in loads.items()},
    "domain_distributor_counts":{k:len(v) for k,v in domain_nodes.items()},
    "ship":str(cd/"ship.sub")
},ensure_ascii=False,indent=2))
