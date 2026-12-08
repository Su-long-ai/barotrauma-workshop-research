# Hostile Ecology Round 15 — Campaign-Only Raider and 1.15.34.1 Lua API Repair

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

## 1. Round 14's LuaCs correction is now applied to the behavior harnesses

All Lua-dependent profiles explicitly include LuaCsForBarotrauma 2559634234 in their load roots. The production V4 collection already includes it; no live-profile repair is required.

The corrected behavior wave run 47999644895 proves the distinction:
- baseline and Fake Mission campaign A/B both complete successfully;
- the mission-mode Adaptive Raider probe accepts the mission identifier and starts a healthy round;
- the probe still reports `spawn=null`, no Raider bind/navigation markers and no hard/command errors.

This is not evidence of an Adaptive failure. The three Raider prefabs in `Content/Missions/AE_Raiders.xml` are `campaignonly=true`, `showinmenus=false` `SubmarineEncounterMission` entries. Adaptive's `ourMission()` scans `Game.GameSession.Missions`, so a mission-mode round cannot exercise the real campaign mission lifecycle.

## 2. Actual 1.15.34.1 Enhanced Pirates API drift identified

The current Workshop source snapshot for Enhanced Pirates 3790825866 contains two live accesses in `Lua/PirateAI/ShipCommandTweaks.lua`:

- read: `ptable["isEmergency"]`
- write: `ptable["isEmergency"] = false`

The current Barotrauma source signature is:

```csharp
public float CalculateImportance(bool hostilesOnBoard)
```

Source: https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaShared/SharedSource/Characters/AI/ShipCommand/ShipIssueWorker.cs

The old Workshop key therefore throws `The given key 'isEmergency' was not present in the dictionary` under the current LuaCs hook. This was observed in campaign-enabled Lua runtime run 47999290349.

A fail-closed compatibility change is now part of `scripts/patch_hostile_ai_stack_11534.py`:
- require exactly two stale `ptable["isEmergency"]` references;
- rebind both to `ptable["hostilesOnBoard"]`;
- update the adjacent source comments to the current API;
- fail rather than silently patch an unexpected upstream shape.

The existing Kubek refill ownership and Adaptive navigation ownership changes remain unchanged.

## 3. Campaign probe correction

The earlier campaign probe confirmed:
- LuaCs is active;
- the server starts a real fresh campaign;
- the initial location is an outpost;
- the mission is campaign-only;
- the old console-command path did not produce an unlock marker;
- the run also contained repeated MoonSharp stack-overflow and collection-index exceptions.

The next test no longer relies on issuing the Adaptive command through the dedicated-server console. A test-only instrumentation patch on a temporary Workshop copy now:
1. detects the actual campaign outpost roundStart and records campaign/outpost/location/connection count;
2. enables debug logging and calls Adaptive's own `R.UnlockAround(true)`;
3. records every unlocked Raider prefab and the first unlocked route;
4. returns from roundStart without starting a level transition inside the hook (an in-hook `CampaignMode.LoadNewLevel()` attempt was rejected because it can re-enter campaign callbacks);
5. after roundStart returns, the workflow queries `campaigninfo`, selects the first destination with `campaigndestination 0`, then issues `end` and `start`;
6. waits for the next non-outpost round and Adaptive's mission scan, then requires real `HOSTILE_AE_BIND`, `HOSTILE_AE_PHASE` and `HOSTILE_AE_NAV` markers;
7. records whether EP's pre-filter navigation hook sees the same submarine and whether EP's own `isEnemySub` predicate accepts it.

The current selection uses destination index 0 as a provisional mapping; the route log and campaigninfo output must agree before the result is promoted. This instrumentation exists only in the temporary CI package copy. The Workshop package and live game profile are not modified.

## 4. Remaining error isolation

The old campaign run also reported:
- `MoonSharp.Interpreter.ScriptStackOverflowException`;
- an `Index was out of range` exception.

The missing `isEmergency` key has a precise source-level explanation and is patched. Do not claim the other two exceptions share that root until the new run proves they disappear.

If they persist, isolate three temporary profiles in order:
1. EP + LuaCs;
2. EP + Kubek + LuaCs;
3. EP + Kubek + Adaptive + LuaCs.

This separates EP's own current-version behavior from cross-mod interactions.

## 5. Cross-route inputs consumed

Latest route authorities read during this round:
- World route: `QYZ_WORLD_MAIN_V6.xml` is the current MAIN world profile (New Wrecks content, T.S.M, Astrobiology, Barotraumatic, LuaCs; no M&S).
- Fleet route: `QYZ_FLEET_RUNTIME_ACCEPTED_V1.xml` has individual full-profile vessel round proofs; its successor substitutions remain gated on a combined fleet runtime.
- Military route: the expanded EP and EP+Adaptive bridge has real Windows evidence for 7/7 NPC targets, 18 weapons and 36 ammo entries; the military COMBAT/FLEET integrated round also passes independently.

Do not duplicate those branches' completed work. After the campaign Raider gate is settled, build a combined hostile-on-world / hostile-on-fleet validation using the current World MAIN V6 and accepted fleet profile as inputs.

## 6. Current frontier

1. Complete the explicit-LuaCs campaign route unlock + real Raider mission test.
2. Confirm the `hostilesOnBoard` API patch removes the missing-key error.
3. Determine whether stack overflow / index errors remain and isolate if needed.
4. Restore EP MAIN status only after normal pirate Lua behavior and current AI ownership are green.
5. Restore Adaptive's FULL_HOSTILE promotion only after real campaign bind/navigation and EP-entry relationship are proven; retain its measured CPU cost as a separate decision axis.
6. Then test World MAIN V6 + hostile core, and accepted fleet + hostile core, without rewriting other routes' profiles.


## 7. Latest runtime outcomes

### Explicit-LuaCs behavior wave 14 — run 48001764784

The corrected wave completed with these outcomes:

| Profile | Result | 24-sample mean CPU | Mean RSS | Hard / command errors |
|---|---:|---:|---:|---:|
| AVP Aliens | PASS | 20.81% | 1,312 MiB | 0 / 0 |
| High Difficulty Hunting | PASS | 20.08% | 1,249 MiB | 0 / 0 |
| EP + Kubek + Adaptive normal pirate1 | PASS | 22.05% | 1,181 MiB | 0 / 0 |
| Adaptive mission-mode ae_raiders_small | Harness-invalid for ownership | 27.92% | 1,521 MiB | 0 / 0 |

The aggregate workflow is red only because the final profile still demanded a Raider ownership marker from a mission-mode round. That profile has no spawned Raider submarine; the dedicated campaign gate is now the sole authority for this claim.

Important: normal pirate1 under explicit LuaCs passes with the updated `hostilesOnBoard` API bridge. The campaign/outpost stack-overflow/index exceptions from the focused campaign run do not reproduce in this normal pirate mission profile, so they are now isolated to campaign/outpost startup or the test-only campaign transition path rather than ordinary pirate combat.

### Campaign route unlock — run 48001839021

The fresh campaign outpost probe proves the actual Adaptive unlock path works:
- LuaCs active;
- current location `孙图哨站`, 2 connections;
- `ae_raiders_small` unlocked to `圣马斯克`;
- `ae_raiders_medium` unlocked to `托姆斯代尔航路居住哨站`;
- first Raider destination selected.

The run did not reach the next campaign round because the dedicated-server `end` command did not produce the expected round-ended marker. A direct `CampaignMode.LoadNewLevel()` call from inside roundStart was then found to risk re-entering campaign callbacks and was removed. Run 48003816986 had one connection and unlocked one Raider route (`蒂尼亚航路居住哨站`); `campaigndestination 0` produced no command error, but the old harness aborted before sending `start`. The missing `isEmergency` key error was absent; the separate MoonSharp stack-overflow and index-range exceptions remained. The current harness no longer requires a specific end text marker: it sends `end` then `start`, and requires a second non-outpost round. Current run: 48004957088.

The old `isEmergency` missing-key error is absent after the two-reference `hostilesOnBoard` patch. The separate MoonSharp stack-overflow and collection-index exceptions remain under investigation; do not attribute them to the parameter rename without a clean A/B.


### Campaign exception isolation queued

A matched campaign-outpost A/B now compares the full EP+Kubek+Adaptive+LuaCs stack against the same temporary stack with only `ShipCommandTweaks.Enable()` disabled. It preserves the current `hostilesOnBoard` API patch and all other EP/Adaptive instrumentation. The diagnostic records ScriptStackOverflowException and index-range counts, plus CPU/RSS, to determine whether ShipCommandTweaks is causal or merely correlated.

Workflow: `hostile-ep-shipcommand-isolation.yml`, run 48005201946 (in progress); a duplicate latest push run 48005274673 is pending.


## 8. Cross-route hostile + military + fleet evidence consumed

Military branch run 47976747989 (commit 8627f46) passed a real Linux round with the exact T.S.M heavy fire-support submarine **「关外」** selected and this combined stack:
- Barotraumatic + Kubek + Enhanced Pirates;
- expanded military packages and the QYZ Hostile Military Bridge V1;
- Enhanced Armaments / FFE / Tidebreaker and AdvancedArmor repair bridge.

Recorded proof:
- server started, exact submarine selected, round started;
- zero hard errors;
- hostile bridge: `targets=7/7 itemsets=18 weapons=18 ammo=36 blockerSkips=0 missingPrefabs=none`;
- 18 bridge applications;
- AdvancedArmor repair bridge: `standardAdded=1 divingAdded=27 exosuitAdded=14 ready=True/True/True failed=0`.

This is a strong cross-route result: the hostile NPC ecosystem and military gear bridge work together on the accepted Guanwai fleet baseline. It does **not** include Adaptive Europa, so it does not close the current campaign Raider gate.

The military branch's later run 47977466040 fails on a separate SAFS `hide` duplicate-affliction/load-order issue. Keep the earlier run2 as a valid baseline proof, but do not treat the later full military profile as finally promoted until the military route resolves that duplicate. The hostile route should consume the repaired military profile rather than independently rewriting SAFS order.
