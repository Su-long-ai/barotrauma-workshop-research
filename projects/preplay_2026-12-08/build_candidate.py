"""Produce one pre-play test candidate; no profile is promoted by running this script."""
import argparse
from pathlib import Path
from hashlib import sha256
import json
import xml.etree.ElementTree as ET

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--conservative", action="store_true")
args=parser.parse_args()
root=Path(__file__).resolve().parents[2]
pack=root/"release/steam-ready-v1"
src=pack/"profiles/QYZ_ONE_CLICK_MAIN_V1.xml"
baseline=root/"projects/one_click_exact_audit_2026-12-08/ONE_CLICK_EXACT_GATE_V1.json"
profile=ET.fromstring(src.read_bytes())
drop={
 "3218219821":"World FINAL_WORLD_TIERS_V6 and ARE_DECISION_V3: retained in research; specific content/DLC validation still limited",
 "QYZ Artifacts and Ruins Enhanced CN Delta 1.0":"Support root removed",
 "3851110956":"Home & Harbor prefab missing in DLC-free vessel probe",
 "2911269447":"Home & Harbor prefab missing in DLC-free vessel probe",
 "2184257427":"Compact diagnostic fallback only; V6 validates New Wrecks content without activating the reciprocal Steam soft dependency",
 "QYZ New Wrecks CN Runtime 1.0":"Support root removed",
 "2852411866":"Compact diagnostic fallback only; 3846835191 is subscribed, not an engine hard dependency",
 "QYZ T.S.M CN Delta 1.0":"Support root removed",
}
if not args.conservative:
    drop={k:v for k,v in drop.items() if k in ("3851110956","2911269447","3218219821","QYZ Artifacts and Ruins Enhanced CN Delta 1.0")}
def key(x): return x.get("id") or x.get("name") or x.tag
entries={key(x):x for x in profile}
assert len(entries)==len(profile) and drop.keys()<=entries.keys()
active={k for k in entries if k not in drop}; before={k:set() for k in active}
r=json.loads(baseline.read_text())
edges=[e for group in ("workshop_filelist_dependency_closure","local_support_dependency_closure") for e in r[group]["required_edges"]]
for e in edges:
    a,b=e["owner"],e["dependency"]
    if a not in active: continue
    assert b in active,(a,b)
    if e["order"]=="Below": before[a].add(b)
    elif e["order"]=="Above": before[b].add(a)
    else: raise ValueError(f"Unexpected ordering: {e}")
out=[]
while len(out)!=len(active):
    nxt=next((k for k in entries if k in active and k not in out and before[k]<=set(out)),None)
    assert nxt is not None, "cyclic required order"
    out.append(nxt)
assert out[0]=="Vanilla" and all(out.index(b)<out.index(a) for a in out for b in before[a])
profile[:]=[entries[k] for k in out]
profile.set("name","QYZ PREPLAY "+("conservative" if args.conservative else "rich")+" candidate 1.15.34.1")
ET.indent(profile)
dest=pack/"profiles"/("QYZ_ONE_CLICK_PREPLAY_SAFE_V1.xml" if args.conservative else "QYZ_ONE_CLICK_PREPLAY_V1.xml")
ET.ElementTree(profile).write(dest,encoding="utf-8",xml_declaration=True)
receipts={"schema":1,"source":"release/steam-ready-v1/profiles/QYZ_ONE_CLICK_MAIN_V1.xml","source_digest":sha256(src.read_bytes()).hexdigest(),"target":dest.name,
          "target_digest":sha256(dest.read_bytes()).hexdigest(),"disposition":"TEST_CANDIDATE_NOT_RELEASED","removed":drop,"entries":len(out),
          "workshop":sum(entries[k].tag=="Workshop" for k in out),"local":sum(entries[k].tag=="Local" for k in out),
          "source_evidence":"projects/one_click_exact_audit_2026-12-08/ONE_CLICK_EXACT_GATE_V1.json",
          "required_order_constraints_applied":sum(map(len,before.values())),"profile_order":out}
(root/"projects/preplay_2026-12-08"/("CANDIDATE_SAFE.json" if args.conservative else "CANDIDATE.json")).write_text(json.dumps(receipts,ensure_ascii=False,indent=2)+"\n")
print(receipts["entries"],receipts["workshop"],receipts["local"],receipts["target_digest"])
