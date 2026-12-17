"""Rebuild a particular D5 review candidate, without running Barotrauma or modifying imports."""
import argparse
import copy
import gzip
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

CANON="18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"
EXPECTED="0f5eb3f33f5f1567e17e174abeb2fe973d973885c720533cbfecdb1580a5b591"
EXPECTED_XML="b1d433800e54330383cc504fa2710e95d76dca9914654b09ea1ea8523a6871f6"
A=argparse.ArgumentParser(description=__doc__)
A.add_argument("--source", type=Path, required=True, help="The exact stock R68 submarine .sub")
A.add_argument("--output", type=Path, required=True, help="A new, nonexistent .sub file")
args=A.parse_args()
args.candidate="deck-clearance-extended"
if args.output.suffix.lower()!=".sub" or args.output.exists():
    A.error("--output must be a new .sub file; original and existing files are never overwritten")
original=args.source.read_bytes()
if hashlib.sha256(original).hexdigest()!=CANON:
    A.error("--source is not the exact canonical R68 file")
raw=gzip.decompress(original)
root=ET.fromstring(raw)
entities={e.attrib["ID"]:e for e in root if e.attrib.get("ID","").isdigit()}
assert len(entities)==sum(bool(e.attrib.get("ID","").isdigit()) for e in root)
start_xml={i:ET.tostring(e,encoding="unicode") for i,e in entities.items()}
ix=max(map(int,entities))+1
before_top_count=len(root)
def attr(i):
    return entities[str(i)]
def alloc():
    global ix
    k=str(ix);ix+=1;assert ix<65535;return k
def clone(i):
    c=copy.deepcopy(attr(i)); c.attrib["ID"]=alloc();root.append(c);entities[c.attrib["ID"]]=c
    return c
def rect(e):
    return list(map(int,e.attrib["rect"].split(",")))
def setrect(e,r):
    e.set("rect",",".join(map(str,r)))
def set_xy(e,x,y):
    e.set("x",str(x));e.set("y",str(y))
def add_edge(a,b):
    a=str(a);b=str(b)
    assert a!=b and attr(a).tag.lower()==attr(b).tag.lower()=="waypoint"
    for u,v in ((a,b),(b,a)):
        e=attr(u)
        old={k:x for k,x in e.attrib.items() if k.lower().startswith("linkedto")}
        if v in old.values():continue
        j=0
        while "linkedto"+str(j) in old:j+=1
        e.set("linkedto"+str(j),v)
def new_wp(x,y,ladder=None,gap=None):
    w=ET.Element("WayPoint",ID=alloc(), x=str(x), y=str(y), spawn="Path",IsDisabled="false",Layer="")
    if ladder:w.set("ladders",str(ladder))
    if gap:w.set("gap",str(gap))
    root.append(w);entities[w.attrib["ID"]]=w
    return w.attrib["ID"]

for eid,dy in {1325:170,1356:120,1374:120,2298:-100,2322:-100}.items():
    e=attr(eid); rr=rect(e);rr[1]+=dy;setrect(e,rr)

# Fill actual serialized corridor omissions without moving hatches or weakening door boundaries.
edge_edits=[(2535,1910),(1910,1899),(2558,1904),(2543,1920),(1902,1920),(1906,1921)]
for a,b in edge_edits:add_edge(a,b)
old=1885
for x in (3644,3744,3844):
    nid=new_wp(x,-512);add_edge(old,nid);old=nid
add_edge(old,1906)

# Crew descend far enough for their upper body to clear the thick deck beside each hatch.
landing_nodes=(1911,1916,1921)
if args.candidate not in ("deck-clearance","deck-clearance-extended"):
    for node in landing_nodes:
        assert attr(node).get("y")=="-512" and attr(node).get("ladders")
        attr(node).set("y","-544")

hatch_records=[]
if args.candidate in ("deck-hatches","deck-clearance","deck-clearance-extended"):
    positions=((1944,2382,1878,1883),(3544,2383,1880,1885)) if args.candidate=="deck-hatches" else ((2044,2382,1878,1883),(3444,2383,1880,2555))
    for xc,floor,top,bottom in positions:
        f=attr(floor);oldx,oldy,oldw,oldh=rect(f)
        l=xc-64;r=xc+64;assert oldx<l<r<oldx+oldw
        right=clone(floor)
        setrect(f,(oldx,oldy,l-oldx,oldh))
        setrect(right,(r,oldy,oldx+oldw-r,oldh))
        assert rect(f)[0]+rect(f)[2]==l and rect(right)[0]==r and rect(right)[0]+rect(right)[2]==oldx+oldw
        g=clone(1857);setrect(g,(l,-359,128,49))
        h=clone(1394);setrect(h,(l,-359,128,49));h.set("linked",g.attrib["ID"])
        assert h.find(".//link") is None
        lad=clone(1386);setrect(lad,(xc-7,-205,14,396))
        lid=lad.attrib["ID"];gid=g.attrib["ID"]
        if args.candidate in ("deck-clearance","deck-clearance-extended"):
            upper=new_wp(xc,-256,lid)
            add_edge(top,upper)
            if xc==3444: add_edge(1901,upper)
            elif xc==2044: add_edge(1900,upper)
        else:
            assert attr(top).get("x")==str(xc) and attr(bottom).get("x")==str(xc)
            attr(top).set("ladders",lid)
            upper=top
        seam=new_wp(xc,-384,lid,gid)
        foot=new_wp(xc,-512 if args.candidate in ("deck-clearance","deck-clearance-extended") else -544,lid)
        add_edge(upper,seam);add_edge(seam,foot);add_edge(foot,bottom)
        hatch_records.append({"hatch":h.attrib["ID"],"closed":h.find("Door").get("IsOpen"),"gap":gid,"ladder":lid,"seam":seam,"split_floor":[str(floor),right.attrib["ID"]]})

if args.candidate in ("deck-clearance","deck-clearance-extended"):
    # Original floor pieces are 96px collision at the old scale. Thin only the
    # short jamb apron, using the same OFFICIAL floor's default scale .5.
    # The actual hatch/gap dimensions and containment hull remain unchanged.
    cutouts=[1444,2044,2724,3444,4004]
    apron=[]
    for c in cutouts:
        left=112;right=112
        if args.candidate=="deck-clearance-extended":
            left={1444:350,2044:160,2724:350,3444:160}.get(c,112)
            right={3444:180}.get(c,112)
        apron.extend([(c-64-left,c-64),(c+64,c+64+right)])
    for f in [k for k in root if k.tag=="Structure" and k.attrib.get("identifier")=="dlchorizontalinsidewall2"]:
        a,y,w,h=rect(f);b=a+w
        if y!=-384 or not(744<=a<b<=4704): continue
        cuts={a,b}
        for l,r in apron:
            if l<b and r>a: cuts.update((max(l,a),min(r,b)))
        cuts=sorted(cuts)
        if len(cuts)<3: continue
        src=f.attrib["ID"]
        orig=copy.deepcopy(f)
        for j,(l,r) in enumerate(zip(cuts,cuts[1:])):
            assert r>l
            piece=f if j==0 else copy.deepcopy(orig)
            if j>0:
                piece.set("ID",alloc());root.append(piece);entities[piece.get("ID")]=piece
            thin=any(x1<=(l+r)/2<=x2 for x1,x2 in apron)
            setrect(piece,(l,-372 if thin else y,r-l,h))
            if thin:piece.set("scale","0.5")

if args.candidate=="staged-near":
    # This variant is not a fix or test baseline; held for compare after native observations.
    for eid,dx in {1469:116,1472:92}.items():
        e=attr(eid);x,y,w,h=rect(e);setrect(e,(x+dx,y,w,h))

new_xml={i:ET.tostring(e,encoding="unicode") for i,e in entities.items()}
changed=sorted([i for i in start_xml if start_xml[i]!=new_xml[i]],key=int)
added=sorted(set(new_xml)-set(start_xml), key=int)
assert len(root)==before_top_count+len(added)
assert not(set(changed)&{str(i) for i in range(1469,1477)}) or args.candidate=="staged-near"
assert len([e for e in root if e.tag=="Item" and e.get("identifier")=="descendantpump" and rect(e)[1]==-468])==8
# Preserve every existing hull and fill level; a ballast test must not silently rewrite them.
for h in root.findall("Hull"):
    assert new_xml[h.attrib["ID"]]==start_xml[h.attrib["ID"]]
serial=ET.tostring(root,encoding="utf-8",xml_declaration=True)
if hashlib.sha256(serial).hexdigest()!=EXPECTED_XML:
    raise RuntimeError("The transformed submarine XML does not match the tested candidate")
compressed=bytearray(gzip.compress(serial,mtime=0))
if compressed[:3]!=b"\x1f\x8b\x08":
    raise RuntimeError("Unexpected gzip representation")
# Canonicalize the header's informational OS field to its byte on the tested Windows archive.
compressed[9]=0x0a
actual=hashlib.sha256(compressed).hexdigest()
if actual!=EXPECTED:
    raise RuntimeError("This zlib did not emit the exact tested bytes; use the tested compression toolchain")
with args.output.open("xb") as f:
    f.write(compressed)
print(json.dumps({"variant":args.candidate,"baseline_sha256":CANON,"candidate_sha256":actual,"changed_original_ids":changed,"new_ids":added,"new_closed_hatches":hatch_records},indent=2))
