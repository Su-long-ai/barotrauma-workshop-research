#!/usr/bin/env python3
import copy,gzip,hashlib,json,math,pathlib,xml.etree.ElementTree as ET
BASE=pathlib.Path(__file__).resolve().parents[1]
A=BASE/"runtime"/"QYZ_OMEGA_R39_RUNTIME"/"QYZ-OMEGA_RUNTIME_R39.sub"
B=BASE/"runtime"/"QYZ_OMEGA_R40_RUNTIME"/"QYZ-OMEGA_RUNTIME_R40.sub"
E=BASE/"evidence"/"cloud"/"latest"/"R40_RELEASE_STATIC_RESULT.json"
EXPECTED="36dfa9467dc391bf4d3b9f71fa5dbc24b21b8b334f074cec188c7049d42ebac9"
MOVED={"1521","1524","1528","1529","1531","1534"}
EXPECTED_CENTERS={
 "1521":(1970.0,256.0,"D2"),"1524":(2880.0,256.0,"D2"),
 "1528":(1100.0,0.0,"D3"),"1529":(4440.0,-20.0,"D3"),
 "1531":(1040.0,-216.0,"D4"),"1534":(1870.0,-226.0,"D4")}
def load(p):return ET.fromstring(gzip.decompress(p.read_bytes()))
def norm(e):return (e.tag,tuple(sorted(e.attrib.items())),tuple(norm(c) for c in e))
def center(e):
 x,y,w,h=[float(v) for v in e.get("rect").split(",")];return x+w/2,y-h/2
a,b=load(A),load(B)
ai={e.get("ID"):e for e in a if e.tag=="Item" and e.get("ID")}
bi={e.get("ID"):e for e in b if e.tag=="Item" and e.get("ID")}
checks={}
checks["sha256"]=hashlib.sha256(B.read_bytes()).hexdigest()==EXPECTED
checks["name"]=b.get("name")=="乾元·极 [R40 RUNTIME]"
checks["same_direct_item_ids"]=set(ai)==set(bi)
ids=[e.get("ID") for e in b if e.get("ID")]
checks["unique_direct_entity_ids"]=len(ids)==len(set(ids))
unexpected=[]
for iid,old in ai.items():
 x=copy.deepcopy(old);y=copy.deepcopy(bi[iid])
 if iid in MOVED:
  # Only rect may move on the locker itself.
  y.set("rect",x.get("rect"))
 if norm(x)!=norm(y):unexpected.append(iid)
# The contained suit/tank coordinates are also intentionally moved.
moved_children=set()
for lid in MOVED:
 c=bi[lid].find("ItemContainer");sid=c.get("contained");moved_children.add(sid)
 sc=bi[sid].find("ItemContainer");moved_children.add(sc.get("contained"))
for iid in list(unexpected):
 if iid in moved_children:
  x=copy.deepcopy(ai[iid]);y=copy.deepcopy(bi[iid]);y.set("rect",x.get("rect"))
  if norm(x)==norm(y):unexpected.remove(iid)
checks["only_six_lockers_and_their_contents_moved"]=not unexpected
checks["same_item_count"]=len(ai)==len(bi)
checks["same_suit_count"]=sum(e.get("identifier")=="combatdivingsuit" for e in bi.values())==16
checks["same_oxygen_tank_count"]=sum(e.get("identifier")=="oxygentank" for e in bi.values())==16
checks["same_diving_locker_count"]=sum(e.get("identifier")=="descendantdivingsuitlocker" for e in bi.values())==24

# Path endpoint proximity and deck placement.
wps=[]
for e in b.iter():
 if e.tag.lower()=="waypoint" and (e.get("spawn") or "").lower()=="path" and not e.get("ladders") and not e.get("gap"):
  wps.append((float(e.get("x")),float(e.get("y")),e.get("ID")))
hulls=[]
for e in b.iter():
 if e.tag.lower()=="hull":
  n=e.get("roomname") or e.get("RoomName") or "";r=e.get("rect") or e.get("Rect")
  if r:
   x,y,w,h=[float(v) for v in r.split(",")]
   hulls.append((n,x,y-h,w,h))
placement=[]
okplace=True
for lid,(ex,ey,deck) in EXPECTED_CENTERS.items():
 c=center(bi[lid])
 pd,pid=min((math.hypot(c[0]-x,c[1]-y),pid) for x,y,pid in wps)
 room=None
 for n,x,bottom,w,h in hulls:
  if x<=c[0]<=x+w and bottom<=c[1]<=bottom+h:
   room=n;break
 good=abs(c[0]-ex)<1e-6 and abs(c[1]-ey)<1e-6 and pd<=145 and room and room.startswith("QYZ "+deck+" ")
 okplace=okplace and bool(good)
 placement.append({"locker":lid,"center":c,"nearest_path_distance":pd,"path_id":pid,"room":room,"ok":bool(good)})
checks["six_middeck_lockers_path_reachable"]=okplace
checks["r40_note_present"]="R40: redistribute six" in (b.get("description") or "")
result={"candidate":"R40","sha256":hashlib.sha256(B.read_bytes()).hexdigest(),"placement":placement,
        "unexpected_existing_item_changes":unexpected,"checks":checks,"pass":all(checks.values())}
E.parent.mkdir(parents=True,exist_ok=True);E.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=True,indent=2))
raise SystemExit(0 if result["pass"] else 2)
