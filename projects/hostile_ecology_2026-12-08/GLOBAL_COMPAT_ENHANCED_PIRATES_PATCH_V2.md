# Global compat feedback — Enhanced Pirates current-API patch V2

Global branch: `compat/global-adversarial-2026-12-08`

Current evidence:
- `global_compat/enhanced_pirates_compat/PATCH_AUDIT.json`
- `global_compat/enhanced_pirates_compat/RUNTIME_RESULT.json`
- patch recipe: `scripts/patch_enhanced_pirates_11534.py`

## What now passes

The fail-closed local-copy patch is clean on Barotrauma 1.15.34.1:
- `SubmarineInfo.IsEnemySubmarine` -> `SubmarineInfo.Type != SubmarineType.AIControlled`
- `Turret.ActiveUser` -> `Turret.User`
- active `Barotrauma.PirateMission` CLR references -> `Barotrauma.SubmarineEncounterMission`
- CrewInject `InitPirates` BEFORE hook -> `StartMissionSpecific` BEFORE, preserving the pre-`InitCrew()` mutation point
- BlockadeMap GUIStyle registration and StyleSwap are CLIENT-only because GUIStyle is not present in the Dedicated Server target
- RandomAppearance no longer registers the removed InitPirates hook

Strict runtime result:
- C# compilation PASS
- no `invalid class name`
- no `hook 注册失败`
- Dedicated Server started
- real `Round started`
- no Enhanced Pirates hard error
- the only separately classified runtime exception is the already-known Kubek Linux user-data path duplication, unrelated to Enhanced Pirates

## Remaining gates

Do **not** call the raw Workshop root fixed. The original subscribed payload still fails current APIs.
Promotion requires:
1. a reproducible local-copy patch/install path that refuses unknown source drift and does not redistribute the whole Workshop package;
2. client acceptance of the BlockadeMap GUIStyle icon swap;
3. campaign behavior proof for pirate crew injection, SaveRyan and blockade/extra-mission paths;
4. keep the Workshop requirement-cycle warning with Better Submarine Upgrades.

This supersedes any route note that only the first C# pair was patched or that the Linux round pass still contains PirateMission/GUIStyle registration errors.
