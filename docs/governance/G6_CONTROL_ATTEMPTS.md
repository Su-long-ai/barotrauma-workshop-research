# G6 station-transition harness development log

Date: 2026-12-08

This file records **failed or superseded control attempts** while building the reusable G6 gate. A failed harness attempt is not a mod failure and must not be copied into `GLOBAL_MOD_REGISTRY.csv` as a candidate blocker.

## Acceptance target

A valid control receipt must prove:

1. campaign A location from the actual multiplayer save;
2. one real protocol client reaches server `InGame` and has a server-side playing character;
3. a destination is selected;
4. a real A -> B travel round starts;
5. the submarine reaches/docks with the end outpost;
6. the campaign itself automatically commits `ProgressToNextLocation`;
7. the saved `GameSession.xml` current-location index changes A -> B;
8. a second dedicated-server process reloads the same B save;
9. B -> C departure starts with a real in-game client;
10. the second transition changes B -> C.

The debug command `teleportsub endoutpost` is permitted only to accelerate traversal. It must not replace the real campaign transition state machine.

## Attempts

### Run 48099265935

Result: **HARNESS_FAILURE_BEFORE_GAME**

Fresh Linux DedicatedServer installation does not necessarily contain `config_player.xml`. The workflow assumed the file existed.

Fix: generate the deterministic vanilla `config_player.xml` from scratch.

No gameplay claim was made.

### Run 48099701169

Result: **HARNESS_DIAGNOSTIC_FAILURE**

The workflow reached server installation/configuration and protocol-client build, but the first console-based location receipt was insufficient for G6.

Fix: reuse the existing fleet save inspector and read `GameSession.xml` directly from the multiplayer `.save`.

No candidate G6 status changed.

### Run 48101551542

Result: **REAL_ROUND_AND_SAVE, LOCATION_NOT_PROVEN**

Observed:

- protocol client connected and reached `ingame=1`;
- initial campaign save existed at
  `~/.local/share/Daedalic Entertainment GmbH/Barotrauma/Multiplayer/qyz-g6-ci.save`;
- save SHA-256:
  `a56d248d60f16ec75093e591c5a83338dbe4fb434681e9bd3c6acd14b39c2935`;
- initial `GameSession.xml` current-location index: **41**;
- initial location: **Raicio Habitation Outpost**;
- a later real round started with the protocol client still in-game;
- no material package/compile/fatal error was recorded;
- the save still had the same SHA-256 and current-location index 41 after the attempted transition.

The run was therefore correctly rejected: `location_progressed=false`.

Two harness defects were identified rather than weakening the gate:

1. the old wait helper could match an earlier `Campaign saved` / `Round started` line, so every transition step now uses a fresh log window;
2. `teleportsub endoutpost` only teleports/docks. It does **not** itself commit a campaign transition. Conversely the debug-console `end` command calls `GameServer.EndGame()` with transition type None and also must not be used as a substitute for campaign progression.

Current harness therefore docks the sub, proves the protocol client has a server-side `playing <character>` receipt via `clientlist`, and waits for the campaign's own `MultiPlayerCampaign.UpdateGameModeSpecific -> LoadNewLevel -> DoLevelTransition` path to commit the save.

## Source-level guardrail

Current Barotrauma server logic records a campaign transition as successful only when at least one connected client satisfies:

`InGame && Character != null && !Character.IsDead`

Only the success branch performs player-save capture, `Map.MoveToNextLocation()` for `ProgressToNextLocation`, and `SaveUtil.SaveGame(...)`.

This is why a zero-client dedicated-server stop/reload sequence remains G5 evidence and cannot be promoted to G6.

## Next

The latest control workflow is intentionally kept isolated from B0. Only after the vanilla A -> B -> reload -> B -> C control passes will the same harness be attached to exact B0, New Wrecks, military and XCOM profiles.
