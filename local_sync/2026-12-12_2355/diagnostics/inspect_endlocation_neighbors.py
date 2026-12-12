
import sys,pathlib,xml.etree.ElementTree as ET,json,collections
sys.path.insert(0,r"D:\baro_mod_sources\r20_strong_batch3_scan")
from inspect_barotrauma_save import entries
p=pathlib.Path(r"C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\Multiplayer\qyz-r20-strong-contender-junction.save")
raw=next(b for n,b in entries(p) if n.lower()=="gamesession.xml")
root=ET.fromstring(raw);mp=root.find("MultiPlayerCampaign").find("map")
locs={int(e.attrib["i"]):dict(e.attrib) for e in mp.findall("location")}
adj={i:[] for i in locs}
for e in mp.findall("connection"):
 a,b=map(int,e.attrib["locations"].split(","));adj[a].append(b);adj[b].append(a)
for end,a in locs.items():
 if a.get("type","").lower()=="endlocation" and adj[end]:
  print(json.dumps({"end":end,"end_name":a.get("name"),"neighbors":[{"id":n,"name":locs[n].get("name"),"type":locs[n].get("type")} for n in adj[end]]},ensure_ascii=False))
