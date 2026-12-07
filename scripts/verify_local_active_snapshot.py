import argparse,datetime,json,pathlib,sys,xml.etree.ElementTree as ET

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from build_active_workshop_snapshot import fingerprint,APPID

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--game-dir",default=r"D:\steam\steamapps\common\Barotrauma")
    ap.add_argument("--profile",default="NEUTRAL")
    ap.add_argument("--output",default="")
    args=ap.parse_args()

    repo=pathlib.Path(__file__).resolve().parents[1]
    base=repo/"projects"/"latest_unrestricted_cn_2026-12-07"
    win_snap_v2=base/"profiles"/"ACTIVE_WORKSHOP_SNAPSHOT_WINDOWS_V2.json"
    win_snap_v1=base/"profiles"/"ACTIVE_WORKSHOP_SNAPSHOT_WINDOWS_V1.json"
    generic_snap=base/"profiles"/"ACTIVE_WORKSHOP_SNAPSHOT_V1.json"
    snap_path=win_snap_v2 if win_snap_v2.exists() else win_snap_v1 if win_snap_v1.exists() else generic_snap
    snap=json.loads(snap_path.read_text(encoding="utf-8"))

    idx_v4=base/"profiles"/"ACTIVE_PROFILE_INDEX_V4.json"
    if idx_v4.exists():
        index=json.loads(idx_v4.read_text(encoding="utf-8"))
        rec=next((r for r in index["profiles"] if r["Key"]==args.profile),None)
        if rec is None:
            raise SystemExit(f"unknown profile {args.profile}")
        root=ET.parse(base/rec["Profile"]).getroot()
        ids=[e.attrib["id"] for e in root if e.tag.split("}")[-1]=="Workshop"]
    else:
        if args.profile not in snap["profiles"]:
            raise SystemExit(f"unknown profile {args.profile}")
        ids=snap["profiles"][args.profile]

    game=pathlib.Path(args.game_dir)
    workshop=game.parent.parent/"workshop"/"content"/APPID

    results={}; changed=[]; missing=[]
    for wid in ids:
        d=workshop/wid
        expected=snap["mods"].get(wid)
        if not d.exists():
            missing.append(wid)
            results[wid]={"status":"MISSING","expected":expected}
            continue
        current=fingerprint(d)
        if expected is None:
            status="NO_SNAPSHOT"
        elif current["behavior_sha256"]==expected["behavior_sha256"]:
            status="MATCH"
        else:
            status="CHANGED"
            changed.append(wid)
        results[wid]={
          "status":status,
          "title":(expected or {}).get("title",""),
          "expected_modversion":(expected or {}).get("modversion",""),
          "current_modversion":current.get("modversion",""),
          "expected_gameversion":(expected or {}).get("gameversion",""),
          "current_gameversion":current.get("gameversion",""),
          "behavior_match":bool(expected and current["behavior_sha256"]==expected["behavior_sha256"]),
          "xml_match":bool(expected and current["xml_sha256"]==expected["xml_sha256"]),
          "code_match":bool(expected and current["code_sha256"]==expected["code_sha256"]),
          "text_match":bool(expected and current["text_sha256"]==expected["text_sha256"]),
        }

    report={
      "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "snapshot_generated_utc":snap["generated_utc"],
      "snapshot_path":str(snap_path),
      "profile":args.profile,
      "game_dir":str(game),
      "workshop_root":str(workshop),
      "expected_items":len(ids),
      "missing":missing,
      "changed_since_snapshot":changed,
      "match_count":sum(v["status"]=="MATCH" for v in results.values()),
      "pass":not missing and not changed and all(v["status"]=="MATCH" for v in results.values()),
      "items":results,
    }
    text=json.dumps(report,ensure_ascii=False,indent=2)
    if args.output:
        pathlib.Path(args.output).write_text(text,encoding="utf-8")
    print(text)
    if not report["pass"]: raise SystemExit(2)

if __name__=="__main__":main()
