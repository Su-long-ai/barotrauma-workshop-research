#!/usr/bin/env python3
import argparse, json, pathlib, sys, xml.etree.ElementTree as ET

def load_ids(path: pathlib.Path):
    root=ET.parse(path).getroot()
    rows=[]
    for e in root.iter():
        tag=e.tag.split("}")[-1].lower()
        if tag=="workshop" and e.attrib.get("id"):
            rows.append({"id":e.attrib["id"],"name":e.attrib.get("name","")})
    return rows

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--profile",required=True)
    ap.add_argument("--policy",default="projects/performance_freeze_2026-12-08/PERFORMANCE_COMPOSITION_POLICY_V1.json")
    ap.add_argument("--out")
    ap.add_argument("--allow-scoped",action="store_true")
    args=ap.parse_args()

    policy=json.loads(pathlib.Path(args.policy).read_text(encoding="utf-8-sig"))
    rows=load_ids(pathlib.Path(args.profile))
    ids={x["id"] for x in rows}
    required={x["id"]:x for x in policy["required_default"]}
    forbidden={x["id"]:x for x in policy["forbidden_in_default"]}
    scoped={x["id"]:x for x in policy["scoped_optional"]}

    missing=[required[i] for i in sorted(set(required)-ids)]
    bad=[forbidden[i] for i in sorted(ids & set(forbidden))]
    scoped_present=[scoped[i] for i in sorted(ids & set(scoped))]
    failures=[]
    warnings=[]
    if missing:
        failures.append("default performance baseline member(s) missing")
    if bad:
        failures.append("alternative/experimental/diagnostic performance candidate present in default profile")
    if scoped_present and not args.allow_scoped:
        failures.append("scoped performance candidate present without explicit --allow-scoped")
    elif scoped_present:
        warnings.append("scoped candidate present; dedicated semantic/integrity gate remains required")

    result={
        "schema_version":1,
        "policy":"performance-default-composition-v1",
        "profile":str(args.profile),
        "workshop_count":len(rows),
        "pass":not failures,
        "failures":failures,
        "warnings":warnings,
        "missing_required":missing,
        "forbidden_present":bad,
        "scoped_present":scoped_present,
        "required_present":[required[i] for i in sorted(ids & set(required))]
    }
    body=json.dumps(result,ensure_ascii=False,indent=2)
    print(body)
    if args.out:
        p=pathlib.Path(args.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(body+"\n",encoding="utf-8")
    return 0 if result["pass"] else 2

if __name__=="__main__":
    raise SystemExit(main())
