#!/usr/bin/env python3
"""Fail-closed monotonic evidence admission for global compatibility CI.

The tool never copies files. It only decides whether an incoming JSON result is still
admissible relative to the current branch and current semantic Profile identities.

Exit codes:
  0  admissible
  42 stale evidence (artifact-only; do not persist)
  2  malformed evidence / policy configuration
"""
from __future__ import annotations
import argparse,hashlib,json,pathlib,sys,xml.etree.ElementTree as ET

STALE=42

def tn(tag):
    return str(tag).split("}")[-1]

def semantic_profile_sha256(path:pathlib.Path)->str:
    root=ET.parse(path).getroot()
    payload={
        "root":{"tag":tn(root.tag),"attrs":sorted(root.attrib.items())},
        "entries":[{"tag":tn(e.tag),"attrs":sorted(e.attrib.items())} for e in list(root)]
    }
    raw=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--incoming",required=True,type=pathlib.Path)
    ap.add_argument("--current",type=pathlib.Path)
    ap.add_argument("--timestamp-field",default="generated_utc")
    ap.add_argument("--variant-set-file",type=pathlib.Path)
    ap.add_argument("--variant-field",default="variant")
    ap.add_argument("--results-field",default="results")
    ap.add_argument("--profile-map",type=pathlib.Path,
                    help="JSON object mapping evidence key -> current XML Profile path")
    ap.add_argument("--single-profile",type=pathlib.Path)
    ap.add_argument("--single-hash-field",default="profile_sha256")
    args=ap.parse_args()

    try: incoming=load(args.incoming)
    except Exception as exc:
        print("CAS_INVALID_INCOMING",repr(exc));return 2

    if args.current and args.current.exists():
        try: current=load(args.current)
        except Exception as exc:
            print("CAS_INVALID_CURRENT",repr(exc));return 2
        old=str(current.get(args.timestamp_field,""))
        new=str(incoming.get(args.timestamp_field,""))
        if old and new and old>=new:
            print("CAS_STALE_TIMESTAMP",json.dumps({"current":old,"incoming":new}))
            return STALE

    if args.variant_set_file:
        try: expected=load(args.variant_set_file)["variants"]
        except Exception as exc:
            print("CAS_INVALID_VARIANT_SET",repr(exc));return 2
        observed=[x.get(args.variant_field) for x in incoming.get(args.results_field,[])]
        if observed!=expected:
            print("CAS_STALE_VARIANT_SET",json.dumps({"incoming":observed,"expected":expected},ensure_ascii=False))
            return STALE

    if args.single_profile:
        expected=incoming.get(args.single_hash_field)
        observed=semantic_profile_sha256(args.single_profile)
        if expected!=observed:
            print("CAS_STALE_PROFILE",json.dumps({"incoming":expected,"current":observed}))
            return STALE

    if args.profile_map:
        try: profile_map=load(args.profile_map)
        except Exception as exc:
            print("CAS_INVALID_PROFILE_MAP",repr(exc));return 2
        by_key={x.get(args.variant_field):x for x in incoming.get(args.results_field,[])}
        stale=[]
        for key,pstr in profile_map.items():
            rec=by_key.get(key)
            p=pathlib.Path(pstr)
            if rec is None or not p.exists():
                stale.append({"key":key,"reason":"missing_result_or_profile"})
                continue
            observed=semantic_profile_sha256(p)
            expected=rec.get(args.single_hash_field)
            if expected!=observed:
                stale.append({"key":key,"incoming":expected,"current":observed})
        if stale:
            print("CAS_STALE_PROFILE_SET",json.dumps(stale,ensure_ascii=False))
            return STALE

    print("CAS_OK",args.incoming)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
