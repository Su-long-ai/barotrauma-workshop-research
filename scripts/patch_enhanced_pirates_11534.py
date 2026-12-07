#!/usr/bin/env python3
import argparse,datetime,hashlib,json,pathlib,shutil

PATCHES=[
    {
      "file":"Lua/PirateAI/BlockadeMap.lua",
      "old":"    Util.EnsureRegistered(\"Barotrauma.GUIStyle\")\n",
      "new":"    if CLIENT then Util.EnsureRegistered(\"Barotrauma.GUIStyle\") end\n",
      "count":1,
      "reason":"GUIStyle is compiled only into the client target; do not register the client static class on Dedicated Server."
    },
    {
      "file":"Lua/PirateAI/BlockadeMap.lua",
      "old":"    local guiStyleDesc = Util.EnsureRegistered(\"Barotrauma.GUIStyle\")\n",
      "new":"    local guiStyleDesc = CLIENT and Util.EnsureRegistered(\"Barotrauma.GUIStyle\") or nil\n",
      "count":1,
      "reason":"Expose GUIStyle.GetComponentStyle only when the Lua script is running in a client target."
    },
    {
      "file":"Lua/PirateAI/BlockadeMap.lua",
      "old":"    local styleOk, styleErr = pcall(function()\n        Hook.Patch(\"PirateAI.BlockadeMap.StyleSwap\", \"Barotrauma.GUIStyle\", \"GetComponentStyle\",\n            { \"System.String\" },\n            function(instance, ptable)\n                local name = ptable ~= nil and ptable[\"styleName\"] or nil\n                -- 2026-10-18：UI 每帧查询，先做零分配的字符串比较（原实现每次都 tostring）\n                if name == \"HuntingGrounds\" then\n                    -- 注意：GUIStyle 全局在 LuaCs 中为 nil，改用 GUI.GUIStyle（已验证可用的静态引用）\n                    local lockStyle = GUI.GUIStyle.GetComponentStyle(\"LockedLocationConnection\")\n                    if lockStyle ~= nil then\n                        ptable.PreventExecution = true\n                        return lockStyle\n                    end\n                end\n            end,\n            Hook.HookMethodType.Before)\n    end)\n    if styleOk then\n        Diagnostics.Info(\"[PirateAI][BlockadeMap] GetComponentStyle hook 注册成功（猎场图标→锁图标）\")\n    else\n        print(\"[PirateAI][BlockadeMap] GetComponentStyle hook 注册失败: \" .. tostring(styleErr))\n    end\n",
      "new":"    if CLIENT then\n        local styleOk, styleErr = pcall(function()\n            Hook.Patch(\"PirateAI.BlockadeMap.StyleSwap\", \"Barotrauma.GUIStyle\", \"GetComponentStyle\",\n                { \"System.String\" },\n                function(instance, ptable)\n                    local name = ptable ~= nil and ptable[\"styleName\"] or nil\n                    -- 2026-10-18：UI 每帧查询，先做零分配的字符串比较（原实现每次都 tostring）\n                    if name == \"HuntingGrounds\" then\n                        local lockStyle = GUI.GUIStyle.GetComponentStyle(\"LockedLocationConnection\")\n                        if lockStyle ~= nil then\n                            ptable.PreventExecution = true\n                            return lockStyle\n                        end\n                    end\n                end,\n                Hook.HookMethodType.Before)\n        end)\n        if styleOk then\n            Diagnostics.Info(\"[PirateAI][BlockadeMap] GetComponentStyle hook 注册成功（猎场图标→锁图标）\")\n        else\n            print(\"[PirateAI][BlockadeMap] GetComponentStyle hook 注册失败: \" .. tostring(styleErr))\n        end\n    end\n",
      "count":1,
      "reason":"The map icon style swap is a client-only UI hook; preserve it on clients and skip it on Dedicated Server."
    },
    {
      "file":"Lua/PirateAI/CrewInject.lua",
      "old":"\"Barotrauma.PirateMission\"",
      "new":"\"Barotrauma.SubmarineEncounterMission\"",
      "count":2,
      "reason":"Current CLR mission type is SubmarineEncounterMission; both the userdata registration and active hook target must use the current class."
    },
    {
      "file":"Lua/PirateAI/CrewInject.lua",
      "old":"\"InitPirates\"",
      "new":"\"StartMissionSpecific\"",
      "count":1,
      "reason":"Current SubmarineEncounterMission performs InitSubmarine then InitCrew inside StartMissionSpecific; a Before hook preserves the old pre-crew characterConfig mutation point."
    },
    {
      "file":"Lua/PirateAI/SaveRyan.lua",
      "old":"\"Barotrauma.PirateMission\"",
      "new":"\"Barotrauma.SubmarineEncounterMission\"",
      "count":1,
      "reason":"Make protected mission state accessible on the current submarine encounter mission CLR type."
    },
    {
      "file":"Lua/PirateAI/BlockadeMap.lua",
      "old":"\"Barotrauma.PirateMission\"",
      "new":"\"Barotrauma.SubmarineEncounterMission\"",
      "count":1,
      "reason":"Blockade mission injection must register the current submarine encounter mission CLR type."
    },
    {
      "file":"CSharp/Server/PirateAiCore.cs",
      "old":"if (info == null || !info.IsEnemySubmarine) { return false; }",
      "new":"if (info == null || info.Type != SubmarineType.AIControlled) { return false; }",
      "count":1,
      "reason":"1.15.34.1 removed SubmarineInfo.IsEnemySubmarine; old EnemySubmarine XML is migrated to SubmarineType.AIControlled by current game code."
    },
    {
      "file":"CSharp/Server/TurretPatches.cs",
      "old":"Character user = __instance.ActiveUser;",
      "new":"Character user = __instance.User;",
      "count":1,
      "reason":"1.15.34.1 Turret exposes User; ActiveUser no longer exists."
    },
    {
      "file":"Lua/PirateAI/RandomAppearance.lua",
      "old":"""    tryHook("PirateAI.RandomAppearance.InitPirates",
        "Barotrauma.PirateMission", "InitPirates", "InitPirates")
""",
      "new":"""    -- 1.15.34.1: PirateMission became SubmarineEncounterMission and no longer exposes InitPirates.
    -- StartMissionSpecific below is the mission-specific hook; Mission.Start remains the generic fallback.
""",
      "count":1,
      "reason":"Do not retarget removed InitPirates to an invented API; the current mission-specific StartMissionSpecific hook and generic Mission.Start fallback remain."
    },
    {
      "file":"Lua/PirateAI/RandomAppearance.lua",
      "old":"Barotrauma.PirateMission",
      "new":"Barotrauma.SubmarineEncounterMission",
      "count":2,
      "reason":"1.15.34.1 CLR class is SubmarineEncounterMission; TypePreviouslyKnownAs(PirateMission) is serialization compatibility, not a LuaCs CLR alias."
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
        if not p.exists():
            raise SystemExit("missing expected patch file: "+spec["file"])
        before=sha(p)
        txt=p.read_text(encoding="utf-8",errors="strict")
        count=txt.count(spec["old"])
        if count!=spec["count"]:
            raise SystemExit(f"fail-closed: {spec['file']} expected {spec['count']} occurrence(s) of {spec['old']!r}, got {count}")
        txt=txt.replace(spec["old"],spec["new"],spec["count"])
        p.write_text(txt,encoding="utf-8")
        evidence.append({**spec,"observed_count":count,"sha256_before":before,"sha256_after":sha(p)})
    report={
      "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "source_workshop_id":"3790825866",
      "target_gameversion":"1.15.34.1",
      "patches":evidence,
      "pass":len(evidence)==len(PATCHES)
    }
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
