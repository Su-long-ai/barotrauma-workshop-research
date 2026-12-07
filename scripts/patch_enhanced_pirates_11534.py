#!/usr/bin/env python3
import argparse,datetime,hashlib,json,pathlib,shutil,xml.etree.ElementTree as ET

EXPECTED_PACKAGE={
    "name":"Enhanced Pirates and Faction Bounty - Reconstructed 增强海盗与派系清剿_重构版",
    "modversion":"1.0.1.38",
    "gameversion":"1.13.4.0"
}

EXPECTED_SOURCE_SHA256={
    "Lua/PirateAI/BlockadeMap.lua":"528c95094ba40877896351b0812fc456094a2ce3b68c6c9f9f7b01a6d24d1774",
    "Lua/PirateAI/CrewInject.lua":"065639a36880016da7868a7735eb80423b50a8f3bd11c21c1997c4678b7695fc",
    "Lua/PirateAI/SaveRyan.lua":"1a6f6a6073c69a60a3bd5b482ca745f7d7b4bd33b130e8449149a5fe746cdc4a",
    "CSharp/Server/PirateAiCore.cs":"8c12f4dcb7fe0849d8e5fdbd6a3eecab331fb44334c8f67dde5d90d9d301b5bb",
    "CSharp/Server/TurretPatches.cs":"75a0122a2a3a1fa2fbb5206b3a8ca4398631f6cc7daad60fa715b9ed082a176c",
    "Lua/PirateAI/RandomAppearance.lua":"552f527f2e1383053b086aad42f779873bdb6691a180574cdcfb171bb8cae71e"
}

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
    filelist=a.src/"filelist.xml"
    if not filelist.exists():
        raise SystemExit("fail-closed: source filelist.xml missing")
    try:
        root=ET.parse(filelist).getroot()
    except Exception as e:
        raise SystemExit("fail-closed: source filelist.xml is unreadable: "+repr(e))
    observed_package={
        "name":root.attrib.get("name",""),
        "modversion":root.attrib.get("modversion",""),
        "gameversion":root.attrib.get("gameversion","")
    }
    if observed_package!=EXPECTED_PACKAGE:
        raise SystemExit("fail-closed: unsupported Enhanced Pirates package metadata: "+json.dumps(observed_package,ensure_ascii=False))

    source_fingerprints={}
    for rel,expected in EXPECTED_SOURCE_SHA256.items():
        p=a.src/rel
        if not p.exists():
            raise SystemExit("fail-closed: expected source file missing: "+rel)
        observed=sha(p)
        source_fingerprints[rel]={"expected":expected,"observed":observed,"pass":observed==expected}
        if observed!=expected:
            raise SystemExit(f"fail-closed: source drift in {rel}: expected {expected}, got {observed}")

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
      "source_package":observed_package,
      "source_fingerprints":source_fingerprints,
      "patches":evidence,
      "pass":len(evidence)==len(PATCHES)
    }
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
