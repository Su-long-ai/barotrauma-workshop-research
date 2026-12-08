#!/usr/bin/env python3
"""Materialize generated fleet Local packages from subscribed Workshop sources.

This keeps profiles declarative: callers ask for a Local package name and provide the Workshop
content root. Generated packages are reconstructed locally; upstream Workshop assets are never
stored in git.
"""
from __future__ import annotations
import argparse,json,subprocess,sys
from pathlib import Path

REPO_ROOT=Path(__file__).resolve().parents[1]

REGISTRY={
    "QYZ DTV-N CN Local":{
        "source_workshop_id":"3851090051",
        "builder":"scripts/fleet_build_dtvn_cn_package.py",
        "source_subdir":"",
        "install_folder":"QYZ-DTVN-CN",
        "validate_subs":["DTV-N","Bomber Drone","N-01 Shuttle","Recon Drone","DPV - 1"],
        "carrier_sub":"DTV-N",
        "expected_resolved_craft_count":4,
    },
    "QYZ Red Morning T CN Local":{
        "source_workshop_id":"3844743799",
        "builder":"scripts/fleet_build_localized_subpackage.py",
        "config":"projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/RED_MORNING_T_V1.json",
        "source_subdir":"",
        "install_folder":"QYZ-RED-MORNING-T-CN",
        "validate_subs":["红晨T级超重型潜艇"],
    },
    "QYZ Leo Isolated Local":{
        "source_workshop_id":"3724580862",
        "builder":"scripts/fleet_build_localized_subpackage.py",
        "config":"projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/LEO_ISOLATED_V1.json",
        "source_subdir":"",
        "install_folder":"QYZ-LEO-ISOLATED",
        "validate_subs":["狮子座~Leo"],
    },
    "QYZ Taurus CN Local":{
        "source_workshop_id":"3724580862",
        "builder":"scripts/fleet_build_localized_subpackage.py",
        "config":"projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/TAURUS_CN_V1.json",
        "source_subdir":"",
        "install_folder":"QYZ-TAURUS-CN",
        "validate_subs":["金牛座~Taurus"],
    },
}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--name",required=True,choices=sorted(REGISTRY))
    ap.add_argument("--workshop-content-root",required=True,
                    help="Path to steamapps/workshop/content/602960")
    ap.add_argument("--out",required=True)
    ap.add_argument("--manifest",default="")
    a=ap.parse_args()

    rec=REGISTRY[a.name]
    root=Path(a.workshop_content_root)
    source=root/rec["source_workshop_id"]
    if rec["source_subdir"]:
        source=source/rec["source_subdir"]
    if not (source/"filelist.xml").exists():
        raise SystemExit(f"source Workshop {rec['source_workshop_id']} is not downloaded at {source}")
    out=Path(a.out)
    manifest=Path(a.manifest) if a.manifest else out.parent/(out.name+"_BUILD_MANIFEST.json")
    builder=REPO_ROOT/rec["builder"]
    if not builder.exists():
        raise SystemExit(f"builder missing: {builder}")
    cmd=[sys.executable,str(builder),"--source",str(source),"--out",str(out)]
    if rec.get("config"):
        config=REPO_ROOT/rec["config"]
        if not config.exists():
            raise SystemExit(f"builder config missing: {config}")
        cmd += ["--config",str(config)]
    cmd += ["--manifest",str(manifest)]
    subprocess.run(cmd,check=True)
    built=json.loads(manifest.read_text(encoding="utf-8"))
    if not built.get("pass"):
        raise SystemExit("builder did not pass its own integrity gate")
    if built.get("generated_package_name") and built.get("generated_package_name") != a.name:
        raise SystemExit(f"generated package name mismatch: expected {a.name!r}, got {built.get('generated_package_name')!r}")

    # Fresh install-time validation: source Workshop updates must not silently bypass the
    # Chinese-first gate or carrier linked-craft closure proven by earlier CI evidence.
    validation_dir=manifest.parent/(manifest.stem+"_VALIDATION")
    validation_dir.mkdir(parents=True,exist_ok=True)
    visible_path=validation_dir/"VISIBLE_ENGLISH.json"
    visible_script=REPO_ROOT/"scripts/fleet_extract_visible_literals.py"
    if not visible_script.exists():
        raise SystemExit(f"visible-text validator missing: {visible_script}")
    visible_cmd=[sys.executable,str(visible_script),"--source",str(out)]
    for sub in rec.get("validate_subs",[]):
        visible_cmd += ["--sub-name",sub]
    visible_cmd += ["--out",str(visible_path)]
    subprocess.run(visible_cmd,check=True)
    visible=json.loads(visible_path.read_text(encoding="utf-8"))
    if int(visible.get("literal_count",0)) != 0:
        raise SystemExit(f"fresh generated package visible-English gate failed: {visible}")

    carrier=None
    if rec.get("carrier_sub"):
        carrier_path=validation_dir/"CARRIER_LINKS.json"
        carrier_script=REPO_ROOT/"scripts/fleet_audit_linked_sub_resolution.py"
        if not carrier_script.exists():
            raise SystemExit(f"carrier-link validator missing: {carrier_script}")
        carrier_cmd=[
            sys.executable,str(carrier_script),
            "--source",str(out),
            "--workshop-id",rec["source_workshop_id"],
            "--sub-name",rec["carrier_sub"],
            "--out",str(carrier_path),
        ]
        subprocess.run(carrier_cmd,check=True)
        carrier=json.loads(carrier_path.read_text(encoding="utf-8"))
        expected=int(rec.get("expected_resolved_craft_count",0))
        if not carrier.get("carrier_link_integrity_pass"):
            raise SystemExit(f"fresh generated carrier linked-craft gate failed: {carrier}")
        if expected and (
            int(carrier.get("resolved_craft_count",0)) != expected
            or int(carrier.get("unresolved_craft_count",0)) != 0
        ):
            raise SystemExit(f"fresh generated carrier craft count drifted: expected {expected}, got {carrier}")

    result={
        "requested_local_package":a.name,
        "source_workshop_id":rec["source_workshop_id"],
        "source":str(source),
        "output":str(out),
        "install_folder":rec.get("install_folder",out.name),
        "builder":rec["builder"],
        "config":rec.get("config",""),
        "builder_manifest":str(manifest),
        "fresh_visible_text_validation":str(visible_path),
        "fresh_visible_english_literal_count":int(visible.get("literal_count",0)),
        "fresh_carrier_validation":str(validation_dir/"CARRIER_LINKS.json") if carrier is not None else "",
        "pass":True,
    }
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
