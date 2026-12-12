
import sys,pathlib,xml.etree.ElementTree as ET,json,gzip,struct,hashlib,shutil
sys.path.insert(0,r"D:\baro_mod_sources\r20_strong_batch3_scan")
from inspect_barotrauma_save import entries
src=pathlib.Path(r"C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\Multiplayer\qyz-r20-strong-contender-junction.save")
dst=pathlib.Path(r"D:\baro_mod_sources\qyz_endlocation_fixture.save")
files=list(entries(src))
idx=next(i for i,(n,b) in enumerate(files) if n.lower()=="gamesession.xml")
root=ET.fromstring(files[idx][1]);mode=root.find("MultiPlayerCampaign") or root.find("multiplayercampaign")
mp=mode.find("map")
locs={int(e.attrib["i"]):e for e in mp.findall("location")}
adj={i:[] for i in locs}
for e in mp.findall("connection"):
 a,b=map(int,e.attrib["locations"].split(","));adj[a].append(b);adj[b].append(a)
ends=[i for i,e in locs.items() if e.attrib.get("type","").lower()=="endlocation" and adj[i]]
end=ends[0];approach=adj[end][0]
loc=locs[approach]
old={"currentlocation":mp.attrib.get("currentlocation"),"selectedlocation":mp.attrib.get("selectedlocation"),"approach_type":loc.attrib.get("type")}
mp.set("currentlocation",str(approach));mp.set("selectedlocation","-1")
loc.set("visited","true");loc.set("TimesVisited",str(max(1,int(loc.attrib.get("TimesVisited","0")))))
files[idx]=(files[idx][0],ET.tostring(root,encoding="utf-8",xml_declaration=True))
with gzip.open(dst,"wb",compresslevel=6) as f:
 for name,data in files:
  enc=name.encode("utf-16le")
  f.write(struct.pack("<i",len(name)));f.write(enc);f.write(struct.pack("<i",len(data)));f.write(data)
check=list(entries(dst))
g=ET.fromstring(next(b for n,b in check if n.lower()=="gamesession.xml"))
mp2=g.find("MultiPlayerCampaign").find("map")
print(json.dumps({"src":str(src),"dst":str(dst),"src_sha":hashlib.sha256(src.read_bytes()).hexdigest(),"dst_sha":hashlib.sha256(dst.read_bytes()).hexdigest(),"end":end,"end_type":locs[end].attrib.get("type"),"approach":approach,"approach_type":old["approach_type"],"readback_current":mp2.attrib.get("currentlocation"),"readback_selected":mp2.attrib.get("selectedlocation"),"entries":len(check),"bytes":dst.stat().st_size},ensure_ascii=False,indent=2))
