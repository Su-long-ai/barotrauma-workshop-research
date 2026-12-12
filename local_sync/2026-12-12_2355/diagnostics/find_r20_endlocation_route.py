
import sys,pathlib,xml.etree.ElementTree as ET,json,collections
sys.path.insert(0,r"D:\baro_mod_sources\r20_strong_batch3_scan")
from inspect_barotrauma_save import entries
p=pathlib.Path(r"C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\Multiplayer\qyz-r20-strong-contender-junction.save")
raw=next(b for n,b in entries(p) if n.lower()=="gamesession.xml")
root=ET.fromstring(raw);mp=root.find("MultiPlayerCampaign").find("map")
locs={int(e.attrib["i"]):dict(e.attrib) for e in mp.findall("location")}
adj={i:[] for i in locs}
for e in mp.findall("connection"):
 a,b=map(int,e.attrib["locations"].split(","))
 adj[a].append(b);adj[b].append(a)
start=int(mp.attrib["currentlocation"])
ends=[i for i,a in locs.items() if a.get("type","").lower()=="endlocation"]
out=[]
for end in ends:
 q=collections.deque([(start,[start])]);seen={start};found=None
 while q:
  u,path=q.popleft()
  if u==end:found=path;break
  for v in adj.get(u,[]):
   if v not in seen:seen.add(v);q.append((v,path+[v]))
 if found: out.append({"end":end,"path":found,"steps":len(found)-1})
print(json.dumps({"start":start,"current":locs.get(start),"end_count":len(ends),"end_routes":out,"end_locations":[{"id":i,"name":a.get("name"),"neighbors":adj[i]} for i,a in locs.items() if a.get("type","").lower()=="endlocation"],"adjacent":[{"id":i,"name":locs[i].get("name"),"type":locs[i].get("type")} for i in adj.get(start,[])]},ensure_ascii=False,indent=2))
