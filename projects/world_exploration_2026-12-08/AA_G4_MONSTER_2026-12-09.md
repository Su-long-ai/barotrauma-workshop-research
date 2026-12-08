# Anomalous Artefacts exact G4 — psimoss MonsterMission

Actions run: **48119228323**  
Job: **147664948179**  
Target: Barotrauma **1.15.34.1**

This gate deliberately avoids the server lobby `mission <identifier>` ambiguity.
In a real running level it resolves the exact current `MissionPrefab`
`scp_killpsimosses`, instantiates that authored `MonsterMission`, calls its normal
`Start(Level.Loaded)`, continuously executes its real `Mission.Update`, and removes
the spawned mission monsters through the server debug path.

Exact receipts:

- prefab: `id=scp_killpsimosses type=Monster common=25 campaignonly=false`
- start: `start_ok=true err=nil state=0`
- same mission instance after target elimination: `state=1 completed=false failed=false`
- state 1 remains stable across repeated receipts
- server started: true
- real round started: true
- hard errors: **0**
- command errors: **0**
- result: **PASS**

Interpretation:

- Anomalous Artefacts representative hostile/mission behavior G4 = **PASS_EXACT**.
- This proves the authored psimoss MonsterMission state machine, not the two specialized
  SalvageMission paths `scp_anomalousartifactruin` and `scp_anomalousartifactcave`.
- Existing G3 entity/item/mission/event evidence, G5 campaign persistence and G7
  lifecycle evidence remain independently valid.
- G6 and G8 remain pending.
