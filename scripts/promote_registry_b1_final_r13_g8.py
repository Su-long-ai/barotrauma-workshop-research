#!/usr/bin/env python3
import argparse,csv,io,json,pathlib,xml.etree.ElementTree as ET

H="701727a52ff5822389ffa9f72423f01154a461e5dc9d081d2bfdf94db0ba1155"
ap=argparse.ArgumentParser()
ap.add_argument("--registry",default="docs/governance/GLOBAL_MOD_REGISTRY.csv")
ap.add_argument("--composition",default="projects/product_candidate/B1_FINAL_V1.xml")
ap.add_argument("--g8",default="projects/product_candidate/runtime/b1_final_r13_g8_v1/RESULT.json")
ap.add_argument("--performance",default=f"projects/performance_stability_b1_final/{H}/FINAL_RESULT.json")
ap.add_argument("--semantic",default="projects/product_candidate/runtime/b1_final_r13_semantic_g8_v1/RESULT.json")
a=ap.parse_args()

g8=json.loads(pathlib.Path(a.g8).read_text(encoding="utf-8"))
if not (g8.get("pass") and g8.get("composition_sha256")==H):
    raise SystemExit("refusing registry promotion without exact passing G8 receipt")

composition_path=pathlib.Path(a.composition)
raw=composition_path.read_bytes().replace(b"\r\n",b"\n")
import hashlib
if hashlib.sha256(raw).hexdigest()!=H:
    raise SystemExit("refusing registry promotion after composition hash drift")
root=ET.fromstring(raw)
nodes=[e for e in root if e.tag.split("}")[-1]!="Vanilla"]
selected=set()
for e in nodes:
    kind=e.tag.split("}")[-1]
    if kind=="Workshop":
        selected.add("workshop:"+e.attrib["id"])
    elif kind=="Local":
        selected.add("support:"+e.attrib["name"])
    else:
        raise SystemExit(f"unsupported final composition node {kind}")
if len(nodes)!=46 or len(selected)!=46:
    raise SystemExit(f"unexpected exact final shape nodes={len(nodes)} unique_registry_keys={len(selected)}")

p=pathlib.Path(a.registry)
rows=list(csv.DictReader(io.StringIO(p.read_text(encoding="utf-8-sig"))))
fields=list(rows[0].keys()) if rows else []
registry_ids={r.get("RegistryId") for r in rows}
missing=sorted(selected-registry_ids)
if missing:
    raise SystemExit("selected B1_FINAL rows missing from registry: "+", ".join(missing))

changed=[]
untouched_nonselected_g8=[]
for r in rows:
    required={x.strip() for x in (r.get("RequiredServerGates") or "").split("|") if x.strip()}
    if "G8" not in required:
        continue
    rid=r.get("RegistryId")
    if rid not in selected:
        untouched_nonselected_g8.append(rid)
        continue
    # Exact final-composition evidence applies only to members of the exact B1_FINAL
    # composition. Research/HOLD rows outside that composition must never inherit it.
    r["G8_FinalComposition"]="PASS_EXACT"
    ev=r.get("Evidence") or ""
    for x in (a.g8,a.performance,a.semantic):
        if x not in ev:
            ev += (";" if ev else "")+x
    r["Evidence"]=ev
    changed.append(rid)

if not changed:
    raise SystemExit("no selected B1_FINAL G8 rows were eligible for promotion")

out=io.StringIO(newline="")
w=csv.DictWriter(out,fieldnames=fields,lineterminator="\n",quoting=csv.QUOTE_MINIMAL)
w.writeheader();w.writerows(rows)
p.write_text(out.getvalue(),encoding="utf-8",newline="")
print(json.dumps({
    "composition_sha256":H,
    "selected_registry_count":len(selected),
    "updated_g8_rows":changed,
    "updated_count":len(changed),
    "nonselected_g8_rows_left_untouched":untouched_nonselected_g8,
    "nonselected_g8_untouched_count":len(untouched_nonselected_g8),
    "client_gate_mutated":False
},ensure_ascii=False,indent=2))
