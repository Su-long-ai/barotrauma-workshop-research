from __future__ import annotations
import gzip, hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R59A_RUNTIME\QYZ-OMEGA-RUNTIME_R59A.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R60_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R60.sub"

raw=SRC.read_bytes(); gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if gz else raw)
assert hashlib.sha256(raw).hexdigest()=="b6c7f4311a718b670a62089d3d03bc1ef7fc1712a65c71cc46519dffb04ffef3"

wps={e.attrib["ID"]:e for e in root.iter() if e.tag=="WayPoint" and e.attrib.get("ID")}
gaps={e.attrib["ID"]:e for e in root.iter() if e.tag=="Gap" and e.attrib.get("ID")}

def links(e):
    return [v for k,v in e.attrib.items() if k.startswith("linkedto")]
def set_links(e, ids):
    for k in list(e.attrib):
        if k.startswith("linkedto"): del e.attrib[k]
    for i,v in enumerate(ids): e.set(f"linkedto{i}",str(v))
def replace_link(e, old, new):
    cur=links(e); assert old in cur,(e.attrib.get("ID"),old,cur)
    out=[] 
    for x in cur:
        y=new if x==old else x
        if y not in out: out.append(y)
    set_links(e,out)
def add_wp(ident,x,y,linkids,gap=None):
    assert ident not in wps
    a={"ID":str(ident),"x":str(x),"y":str(y),"spawn":"Path","IsDisabled":"false","Layer":""}
    if gap is not None:a["gap"]=str(gap)
    e=ET.Element("WayPoint",a);set_links(e,[str(x) for x in linkids]);root.append(e);wps[str(ident)]=e
    return e

# Each entry: boundary x, existing gap id, left center, left side, right side, right center.
# R52-proven template: center -> 3 dense 100px-ish nodes -> side@±50,y494
# -> ConnectedGap node@y518 -> side -> 3 dense nodes -> center.
specs=[
    (1544,"1830","1862","2457","2458","1863"),
    (2344,"1835","1863","2459","2460","1864"),
    (3944,"1845","1865","2463","2464","1866"),
]
next_id=2501
created=[]
for bx,gid,left_center,left_side,right_side,right_center in specs:
    assert gid in gaps and gaps[gid].attrib.get("horizontal")=="true"
    assert gaps[gid].attrib.get("rect") in {
        "1526,616,36,208","2326,616,36,208","3926,616,36,208"
    }
    # Reuse existing near-gap side nodes but align them to the proven R52 row.
    wps[left_side].set("x",str(bx-50)); wps[left_side].set("y","494")
    wps[right_side].set("x",str(bx+50)); wps[right_side].set("y","494")

    lnodes=[str(next_id+i) for i in range(3)]; next_id+=3
    gapwp=str(next_id); next_id+=1
    rnodes=[str(next_id+i) for i in range(3)]; next_id+=3

    # left-center x is boundary-400, right-center x is boundary+400.
    add_wp(lnodes[0],bx-350,494,[left_center,lnodes[1]])
    add_wp(lnodes[1],bx-250,494,[lnodes[0],lnodes[2]])
    add_wp(lnodes[2],bx-150,494,[lnodes[1],left_side])
    add_wp(gapwp,bx,518,[left_side,right_side],gid)
    add_wp(rnodes[0],bx+150,494,[right_side,rnodes[1]])
    add_wp(rnodes[1],bx+250,494,[rnodes[0],rnodes[2]])
    add_wp(rnodes[2],bx+350,494,[rnodes[1],right_center])

    replace_link(wps[left_center],left_side,lnodes[0])
    replace_link(wps[right_center],right_side,rnodes[2])
    set_links(wps[left_side],[lnodes[2],gapwp])
    set_links(wps[right_side],[gapwp,rnodes[0]])
    created += lnodes+[gapwp]+rnodes

# Reciprocal-link validation for touched/new topology.
touched=set(created)|{"1862","1863","1864","1865","1866","2457","2458","2459","2460","2463","2464"}
bad=[]
for i in touched:
    for j in links(wps[i]):
        if j in wps and i not in links(wps[j]): bad.append((i,j))
assert not bad,bad

# Preserve the proven R52 Z3-Z4 center path.
assert wps["1889"].attrib.get("gap")=="1840"
assert wps["1889"].attrib.get("x")=="3144"
assert gaps["1840"].attrib.get("rect")=="3126,616,36,208"

root.set("name","乾元·极 [R60 D1 NAV DENSE]")
root.set("description",root.attrib.get("description","")+" | R60: extend the R52-proven dense ConnectedGap path template to the three remaining D1 zone dividers (gaps 1830/1835/1845); geometry, doors, hulls, equipment and prefab values unchanged.")

out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R60 Runtime" corepackage="false" modversion="R60" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R60.sub" />'
    '</contentpackage>\n',encoding="utf-8")
print("READY_SCRIPT_RESULT",DST)
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("created",len(created),created)
for bx,gid,lc,ls,rs,rc in specs:
    print("boundary",bx,"gap",gid,"leftside",wps[ls].attrib,"rightside",wps[rs].attrib)
