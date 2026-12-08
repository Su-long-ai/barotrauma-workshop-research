#!/usr/bin/env python3
"""Materialize generated fleet Local packages from subscribed Workshop sources.

This keeps profiles declarative: callers ask for a Local package name and provide the Workshop
content root. Generated packages are reconstructed locally; upstream Workshop assets are never
stored in git.
"""
from __future__ import annotations
import argparse,json,subprocess,sys
from pathlib import Path

REGISTRY={
    "QYZ DTV-N CN Local":{
        "source_workshop_id":"3851090051",
        "builder":"scripts/fleet_build_dtvn_cn_package.py",
        "source_subdir":"",
        "install_folder":"QYZ-DTVN-CN",
    },
    "QYZ Red Morning T CN Local":{
        "source_workshop_id":"3844743799",
        "builder":"scripts/fleet_build_localized_subpackage.py",
        "config":"projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/RED_MORNING_T_V1.json",
        "source_subdir":"",
        "install_folder":"QYZ-RED-MORNING-T-CN",
    },
    "QYZ Leo Isolated Local":{
        "source_workshop_id":"3724580862",
        "builder":"scripts/fleet_build_localized_subpackage.py",
        "config":"projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/LEO_ISOLATED_V1.json",
        "source_subdir":"",
        "install_folder":"QYZ-LEO-ISOLATED",
    },
    "QYZ Taurus CN Local":{
        "source_workshop_id":"3724580862",
        "builder":"scripts/fleet_build_localized_subpackage.py",
        "config":"projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/TAURUS_CN_V1.json",
        "source_subdir":"",
        "install_folder":"QYZ-TAURUS-CN",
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
    cmd=[sys.executable,rec["builder"],"--source",str(source),"--out",str(out)]
    if rec.get("config"):
        config=Path(rec["config"])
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
    result={
        "requested_local_package":a.name,
        "source_workshop_id":rec["source_workshop_id"],
        "source":str(source),
        "output":str(out),
        "install_folder":rec.get("install_folder",out.name),
        "builder":rec["builder"],
        "config":rec.get("config",""),
        "builder_manifest":str(manifest),
        "pass":True,
    }
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
