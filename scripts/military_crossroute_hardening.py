#!/usr/bin/env python3
import csv,json,pathlib,argparse,collections
ap=argparse.ArgumentParser()
ap.add_argument("--fleet",required=True); ap.add_argument("--hostile",required=True); ap.add_argument("--out",required=True)
ap.add_argument("--catalog",action="append",default=[],help="LABEL=path")
a=ap.parse_args()
def readcat(p):
    with open(p,encoding="utf-8-sig",newline="") as f:return {r["identifier"] for r in csv.DictReader(f) if r.get("identifier")}
cats={}
for spec in a.catalog:
    k,p=spec.split("=",1); cats[k]=readcat(p)
with open(a.hostile,encoding="utf-8") as f:h=json.load(f)
href=collections.defaultdict(list)
for x in h.get("identifiers",[]):
    i=x.get("identifier")
    if i and len(href[i])<8: href[i].append({"tag":x.get("tag"),"path":x.get("path"),"parent_tag":x.get("parent_tag")})
hostile={}
for k,ids in cats.items():
    inter=sorted(ids & set(href))
    hostile[k]={"exact_reference_count":len(inter),"exact_references":[{"id":i,"uses":href[i]} for i in inter[:100]]}
with open(a.fleet,encoding="utf-8-sig",newline="") as f: fr=list(csv.DictReader(f))
fleet=[]
for r in fr:
    wid=set((r.get("WeaponRelatedIds") or "").split(";"))-{""}
    tids=set((r.get("TurretIds") or "").split(";"))-{""}
    direct={k:sorted((wid|tids)&ids) for k,ids in cats.items()}
    direct={k:v for k,v in direct.items() if v}
    hardpoints=sorted(x for x in wid|tids if x in {"turrethardpoint","largeturrethardpoint"})
    fleet.append({"workshop_id":r.get("WorkshopId"),"package":r.get("PackageName"),"submarine":r.get("SubName"),"role":r.get("FleetRoleV2") or r.get("Role"),"turret_count":r.get("TurretCount"),"large_turret_count":r.get("LargeTurretCount"),"military_refs":r.get("MilitaryRefs"),"direct_military_item_refs":direct,"generic_hardpoints":hardpoints,"retrofit_opportunity":bool(hardpoints)})
summary={
 "hostile_package":h.get("workshop_id"),
 "hostile_exact_military_reference_counts":{k:v["exact_reference_count"] for k,v in hostile.items()},
 "fleet_rows":len(fleet),
 "fleet_with_direct_military_refs":sum(bool(x["direct_military_item_refs"]) for x in fleet),
 "fleet_with_generic_hardpoints":sum(x["retrofit_opportunity"] for x in fleet)
}
out={"summary":summary,"hostile":hostile,"fleet":fleet}
od=pathlib.Path(a.out); od.mkdir(parents=True,exist_ok=True)
(od/"RESULT.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
lines=["# Military cross-route hardening V1","",f"- Enhanced Pirates exact military-item references: {summary['hostile_exact_military_reference_counts']}.",f"- Fleet rows: {summary['fleet_rows']}; direct references to audited military package items: {summary['fleet_with_direct_military_refs']}; generic turret hardpoint retrofit opportunities: {summary['fleet_with_generic_hardpoints']}.","", "Interpretation: zero exact reference is not a runtime conflict; it means the hostile/fleet route does not automatically consume the audited military package identifiers. Hardpoints are explicit retrofit opportunities rather than proof of automatic integration.",""]
for x in fleet:
    lines.append(f"- {x['submarine']} ({x['workshop_id']}): direct={x['direct_military_item_refs'] or 'none'}; hardpoints={x['generic_hardpoints'] or 'none'}; military_refs={x['military_refs'] or 'none'}.")
(od/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
