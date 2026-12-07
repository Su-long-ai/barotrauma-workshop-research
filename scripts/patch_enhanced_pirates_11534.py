#!/usr/bin/env python3
import argparse,hashlib,json,pathlib,shutil,datetime

PATCHES=[
    {
      "file":"CSharp/Shared/PirateAiCore.cs",
      "old":"if (sub.Info.IsEnemySubmarine) return;",
      "new":"if (sub.Info.Type == SubmarineType.EnemySubmarine) return;",
      "reason":"SubmarineInfo.IsEnemySubmarine was removed; current SubmarineInfo exposes Type with SubmarineType.EnemySubmarine."
    },
    {
      "file":"CSharp/Server/TurretPatches.cs",
      "old":"turret.ActiveUser?.SelectedItem = null;",
      "new":"turret.User?.SelectedItem = null;",
      "reason":"Turret.ActiveUser was removed; current Turret exposes User and RemoveActiveUser is still invoked immediately before this cleanup."
    },
    {
      "file":"CSharp/Shared/PirateMissionDetector.cs",
      "old":"Barotrauma.PirateMission",
      "new":"Barotrauma.SubmarineEncounterMission",
      "reason":"Current mission class carries TypePreviouslyKnownAs(\"PirateMission\")."
    },
    {
      "file":"Lua/Shared/RandomAppearance.lua",
      "old":"Barotrauma.PirateMission",
      "new":"Barotrauma.SubmarineEncounterMission",
      "reason":"LuaCs type lookup does not expose the old TypePreviouslyKnownAs alias as a runtime CLR type."
    }
]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("src",type=pathlib.Path)
    ap.add_argument("dst",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    if a.dst.exists(): shutil.rmtree(a.dst)
    shutil.copytree(a.src,a.dst)
    evidence=[]
    for spec in PATCHES:
        p=a.dst/spec["file"]
        if not p.exists(): raise SystemExit("missing expected patch file: "+spec["file"])
        before=sha(p)
        txt=p.read_text(encoding="utf-8",errors="strict")
        count=txt.count(spec["old"])
        if count!=1:
            raise SystemExit(f"fail-closed: {spec['file']} expected exactly one occurrence of {spec['old']!r}, got {count}")
        txt=txt.replace(spec["old"],spec["new"],1)
        p.write_text(txt,encoding="utf-8")
        evidence.append({**spec,"count":count,"sha256_before":before,"sha256_after":sha(p)})
    report={
      "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "source_workshop_id":"3790825866",
      "patches":evidence,
      "pass":len(evidence)==len(PATCHES)
    }
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
