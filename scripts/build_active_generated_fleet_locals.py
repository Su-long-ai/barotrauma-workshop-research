#!/usr/bin/env python3
import argparse,json,pathlib,subprocess,sys

def run(cmd):
    rendered=" ".join(map(str,cmd))
    print("+", rendered.encode("ascii","backslashreplace").decode("ascii"), flush=True)
    cp=subprocess.run(list(map(str,cmd)))
    if cp.returncode!=0:
        raise SystemExit(cp.returncode)

def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--workshop-root",required=True)
    ap.add_argument("--out-root",required=True)
    ap.add_argument("--evidence-dir",required=True)
    a=ap.parse_args()
    ws=pathlib.Path(a.workshop_root)
    out=pathlib.Path(a.out_root);out.mkdir(parents=True,exist_ok=True)
    ev=pathlib.Path(a.evidence_dir);ev.mkdir(parents=True,exist_ok=True)

    taurus=out/"QYZ-TAURUS-CN"
    red=out/"QYZ-RED-MORNING-T-CN"
    dtvn=out/"QYZ-DTVN-CN"

    run([sys.executable,"scripts/fleet_build_localized_subpackage.py",
         "--source",ws/"3724580862","--out",taurus,
         "--config","projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/TAURUS_CN_V1.json",
         "--manifest",ev/"TAURUS_BUILD.json"])
    run([sys.executable,"scripts/fleet_extract_visible_literals.py",
         "--source",taurus,"--sub-name","金牛座~Taurus","--out",ev/"TAURUS_TEXT.json"])

    run([sys.executable,"scripts/fleet_build_localized_subpackage.py",
         "--source",ws/"3844743799","--out",red,
         "--config","projects/latest_unrestricted_cn_2026-12-07/fleet/localization_recipes/RED_MORNING_T_V1.json",
         "--manifest",ev/"RED_BUILD.json"])
    run([sys.executable,"scripts/fleet_extract_visible_literals.py",
         "--source",red,"--sub-name","红晨T级超重型潜艇","--out",ev/"RED_TEXT.json"])

    run([sys.executable,"scripts/fleet_build_dtvn_cn_package.py",
         "--source",ws/"3851090051","--out",dtvn,"--manifest",ev/"DTVN_BUILD.json"])
    run([sys.executable,"scripts/fleet_extract_visible_literals.py",
         "--source",dtvn,
         "--sub-name","DTV-N","--sub-name","Bomber Drone","--sub-name","N-01 Shuttle",
         "--sub-name","Recon Drone","--sub-name","DPV - 1",
         "--out",ev/"DTVN_TEXT.json"])
    run([sys.executable,"scripts/fleet_audit_linked_sub_resolution.py",
         "--source",dtvn,"--workshop-id","3851090051","--sub-name","DTV-N",
         "--out",ev/"DTVN_LINKS.json"])

    tb=load(ev/"TAURUS_BUILD.json");tt=load(ev/"TAURUS_TEXT.json")
    rb=load(ev/"RED_BUILD.json");rt=load(ev/"RED_TEXT.json")
    db=load(ev/"DTVN_BUILD.json");dt=load(ev/"DTVN_TEXT.json");dl=load(ev/"DTVN_LINKS.json")
    result={
      "generated_packages":{
        "QYZ Taurus CN Local":str(taurus),
        "QYZ Red Morning T CN Local":str(red),
        "QYZ DTV-N CN Local":str(dtvn)
      },
      "taurus":{"build":bool(tb.get("pass")),"visible_literals":tt.get("literal_count")},
      "red_morning":{"build":bool(rb.get("pass")),"visible_literals":rt.get("literal_count")},
      "dtvn":{"build":bool(db.get("pass")),"visible_literals":dt.get("literal_count"),
              "resolved_craft":dl.get("resolved_craft_count"),"unresolved_craft":dl.get("unresolved_craft_count"),
              "carrier_link_integrity":bool(dl.get("carrier_link_integrity_pass"))}
    }
    result["pass"]=bool(
      result["taurus"]["build"] and result["taurus"]["visible_literals"]==0 and
      result["red_morning"]["build"] and result["red_morning"]["visible_literals"]==0 and
      result["dtvn"]["build"] and result["dtvn"]["visible_literals"]==0 and
      result["dtvn"]["carrier_link_integrity"] and result["dtvn"]["resolved_craft"]==4 and
      result["dtvn"]["unresolved_craft"]==0
    )
    (ev/"GENERATED_VALIDATION.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=True,indent=2))
    if not result["pass"]:raise SystemExit(2)

if __name__=="__main__":
    main()
