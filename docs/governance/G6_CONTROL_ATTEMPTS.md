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


### Run 48105793408

Result: **DESTINATION_TEXT_RECEIPT_REJECTED**

All setup/build steps passed. A real campaign save was written, but the harness required the noisy server console to emit a fresh `"<location> selected."` line after `campaigndestination`. File-transfer redraw traffic obscured that textual receipt, so the run stopped before claiming travel.

Fix: destination selection is now proven from the campaign save itself. After ending the source outpost round, `GameSession.xml` must contain `selectedlocation >= 0` and `selectedlocation != currentlocation`. Console text is diagnostic only.

### Run 48107312733

Result: **HARNESS_PATCH_FAILURE_BEFORE_GAME**

A parallel protocol-client hardening patch correctly attempted to acknowledge the campaign save/update IDs supplied by `QUERY_STARTGAME`, preventing the load-test client from repeatedly advertising campaign-save ID zero. The first patch assumed two `no campaign save` source lines had identical whitespace; upstream uses two different alignments, so only one anchor matched.

Fix: retain the ACK design but replace both source sites using a whitespace-tolerant regular expression. This failure occurred before fake-client compilation and is not gameplay evidence.

### Current protocol-client contract

The G6 control client now aims to behave like a normal ready campaign client without injecting a custom or cheat character:

- consume the full `QUERY_STARTGAME` payload including campaign ID, save ID and all campaign update IDs;
- send `RESPONSE_STARTGAME` with ReadyToStart=true, AFK=false, Spectating=false and CampaignCharacterDiscarded=false;
- leave custom CharacterInfo absent so the server's normal start path assigns a job and creates the campaign character;
- acknowledge the observed campaign save/update IDs in subsequent lobby/in-game sync packets;
- require `clientlist` to show `playing <character>` before a G6 transition is accepted.

The saved campaign state, not terminal wording, remains authoritative for selected/current location.

### Run 48109255896

Result: **REAL_PROTOCOL_CLIENT_READY_BUT_NO_CHARACTER**

Observed:

- current 1.15.34.1 server installed and started;
- patched protocol client compiled successfully and reached `ingame=1`;
- campaign save existed and remained readable;
- the gate rejected the run before transition because `clientlist` did not show a server-side `playing <character>` for the protocol client.

Root cause:

The patched `RESPONSE_STARTGAME` encoded `Spectating=false` and `CampaignCharacterDiscarded=false`, but then set `readInfo=false`. In current server code, `UpdateCharacterInfo` returns immediately when `readInfo=false`; therefore `sender.CharacterInfo` stays null. The earlier harness comment that the server would create a normal campaign CharacterInfo from an absent client CharacterInfo was incorrect.

Fix:

The control client now sends a minimal full `NetCharacterInfo` in `RESPONSE_STARTGAME` (empty name/tags/job preferences with bounded attachment indices and colors). The server still performs normal validation/job assignment; the harness does **not** inject a server character or bypass the campaign transition state machine. G6 remains fail-closed until `clientlist` proves a real server-side playing character and the saved campaign progresses A -> B -> reload -> B -> C.

No candidate G6 status changed.


### Run 48124442411

Result: **FALSE_NEGATIVE_PERMISSION_RECEIPT**

Observed:

- the vanilla control reached a live campaign round with the protocol client connected;
- the server transferred the campaign save successfully;
- no material package/compile/fatal error was recorded;
- the harness stopped before sending the production transition request because terminal capture did not contain the expected human-readable `Granted ManageRound permissions ...` line.

Root cause:

The dedicated-server `giveperm` command mutates the server-side Client permission synchronously, while its `NewMessage(...)` console text is only a diagnostic rendering surface. Under heavy file-transfer/protocol output that line is not a reliable PTY receipt. The harness therefore made terminal wording stricter than the actual server state and rejected the control before testing the real transition.

Fix:

- keep `ManageRound` + `ManageMap` grants;
- fail immediately only on explicit command rejection;
- record visible grant/showperm text as diagnostics only;
- make the subsequent production `ManageRound(false,false)` request plus real `Transitioning to`, `Round started`, and saved `currentlocation` advancement the authoritative proof.

This preserves fail-closed behavior: if `ManageMap` was not actually applied, the production campaign-transition path cannot advance and G6 still fails.


## 2026-12-08 source-verified ManageMap ordering fix

Official Barotrauma source commit `d0f6921309e3e172ca9e6113bea8335d5bd35324` was checked before changing the harness:

- `GameServer.ClientReadServerCommand` dispatches `ClientPermissions.ManageCampaign` to `MultiPlayerCampaign.ServerRead`.
- `MultiPlayerCampaign.ServerRead` only applies `Map.SelectLocation(...)` when `AllowedToManageCampaign(sender, ClientPermissions.ManageMap)` is already true.
- The previous G6 harness sent the production `ManageCampaign` selection packet before granting `ManageMap`, so a correctly encoded packet could be parsed and then legitimately ignored.
- Commit `fbbdd7923773b0ef5d090c078b919cceec4b5aa0` grants `ManageMap` before the A->B/B->C selection packet. The transition request still uses the real `SERVER_COMMAND / ManageRound` path.
- Commits `c95c38d56fa22ee3b8a260fe434cfb5a56fcbc71` and `77911370bab1249dc39e164ecd4a8bbebb666bf3` make persisted arrival at the selected destination and actual B/C outpost round starts mandatory, preventing random-route or partial-transition false positives.

These are harness/control fixes only. They do not promote any registry row until a complete receipt passes.


## 2026-12-08 run 55: production control succeeded through B reload; route selector chose a non-station C

Run `48132920986` is the first failure in this series that moved the blocker beyond PTY/control plumbing:

- A->B production `ManageCampaign` selection and `ManageRound` departure were consumed by the protocol client.
- The campaign persisted B and the second process reloaded the same B location successfully.
- At reloaded B, the client was naturally attached to a live character and had visible `ManageRound` + `ManageMap` permissions.
- B was `Bramerton Outpost` (index 3), with adjacent indices `[4, 31]`.
- The old selector chose index 4 merely because it was first. Save metadata proves index 4 is `Asmundur`, type `None`; index 31 is `Phoenix Linea Outpost`, type `Outpost`.
- The production B->C departure request was sent, but controlled travel acceleration correctly failed with `no outpost at the end of the level` because C was not a station.

This is a path-selection/acceptance harness defect, not a PTY defect and not a mod failure. The temporary `647d34b...` rule that required C itself to be a station was later superseded after re-reading `SERVER_ACCEPTANCE_GATES.md`: canonical G6 requires A->B to arrive at a real station B, then a clean B reload and a second departure into a distinct real B->C travel round. C may be an ordinary map node; the canonical receipt does not claim C settlement unless a stronger profile-specific gate explicitly asks for it.


## 2026-12-08 run 61: over-strict three-station topology rejected

Run `48134520410` failed before production control because the temporary selector demanded an A->station-B->station-C graph. The generated campaign started at index 121 and had a valid station B candidate at index 108, but no distinct station C from that B. This proved the three-station interpretation was stricter than the repository G6 contract, not that vanilla failed G6.

The canonical rule was corrected to:

- A is the source outpost round;
- B must be a real station/outpost and A->B must persist that selected B;
- a second DedicatedServer process must reload the same B;
- from reloaded B, the production client must select a distinct adjacent C and start a real B->C travel round;
- C may be a normal map node and is not required to contain an outpost.

## 2026-12-08 deterministic campaign topology preflight

Workflow run `48135919845` / job `147724238426` passed a topology-only preflight. This preflight is explicitly **not G6 evidence**; it only removes random map topology from the control experiment.

Pinned campaign seed: `QYZG6V1-01`.

First candidate already produced the required shape:

- A index 17: `Butterdon Linea Habitation Outpost`;
- B index 20: station = true;
- C index 24: station = false, but it is a distinct real onward node.

The formal probe now sends `seed "QYZG6V1-01"` before campaign creation and requires the persisted save `mapseed` to match before continuing.

## 2026-12-08 run 66: A->B PASS, second-process network witness did not reconnect

Run `48135703660` moved the production path through the first half of G6:

- protocol client was in-game with a live server-side character;
- A->B production selection and `ManageRound` departure succeeded;
- controlled traversal used `teleportsub endoutpost` only as travel acceleration;
- server emitted the production transition;
- selected B was persisted and the B outpost round started.

The second DedicatedServer process itself reached `Server started`, but the fresh protocol witness received no network response for the single 80-second connection attempt. This is a control-channel/rebind failure, not campaign-state evidence. Earlier run 55 had already shown that a clean second-process B reload can work, so the canonical probe now retries only the network witness connection (bounded, recorded attempts) while never retrying or mutating campaign state.

No registry row is promoted from runs 61 or 66.


## 2026-12-08 run 70: canonical vanilla G6 PASS

Workflow run `48137298337`, job `147729427937`, head `a555d58114121bfaa77f94e03ffd063ebbc93a05` completed successfully with the canonical fixed-seed harness.

Immutable downstream baseline: `projects/g6_station_transition/vanilla_control/PASS_LOCK.json`.

Observed proof chain:

- fixed campaign seed `QYZG6V1-01`;
- A index 17 -> selected B index 20;
- production `ManageCampaign` selection packet was consumed and `ManageMap` was granted before selection;
- production `ManageRound` departure packet was consumed;
- A->B entered a real travel round;
- controlled traversal acceleration used `teleportsub endoutpost` only after the real travel round had started;
- the server executed the production transition and persisted B = `Arnthor Prospecting Outpost`, index 20;
- the B outpost round started;
- a fresh second DedicatedServer process loaded the same campaign save and the same B index 20;
- the production client selected distinct onward C index 24 (`Yelland Linea`) and sent the second `ManageRound` departure;
- the reloaded B campaign entered a real B->C travel round;
- strict G6 result validation, identity packing, and artifact upload all passed;
- no registry row was promoted by the vanilla control.

Frozen evidence identities:

- RESULT SHA256: `c8ec2375a49971e8b8990805348aac76cb35ef63973f6925db72632f69d7db6f`;
- vanilla profile SHA256: `bd334dcd2d4cd0beb742756e27832b675ebdac059cc7d41559bc736175422d18`;
- Linux DedicatedServer binary SHA256: `b98dc71a75c24c7c83111e3c7f44531cd87cb5672298dfd5a0f0bbdd7597a778`;
- artifact `g6-station-transition-vanilla-control`, artifact id `16203890716`, artifact digest `sha256:411c354adfe7230d2e1b8140a31177511135486dafbfeb42d4678ad2bb81cc7a`.

This closes the original PTY/control-channel blocker for vanilla. Downstream mod/profile rows still require their own exact-profile identity and candidate/profile evidence; vanilla PASS is only the control prerequisite.

## Evidence-layer separation after vanilla PASS

The G6 infrastructure now deliberately separates three claims:

1. **Vanilla control** — `qyz.g6.vanilla-baseline-lock.v1` proves the control path itself is viable and freezes the successful run-70 identities. It never promotes a mod.
2. **Profile/candidate runtime** — `qyz.g6.acceptance-receipt.v1` binds a strict station-transition result to profile SHA256, server binary SHA256, package identities, and (for new batches) observed runtime version/vessel log identity. This can recommend `PASS_PROFILE` or `PASS_EXACT`.
3. **Registry import** — `apply_g6_receipt_to_registry.py` targets explicit RegistryIds only. The global registry validator now rejects G6 `PASS_PROFILE/PASS_EXACT` rows without a hashed receipt token whose status matches the CSV state.

A successful profile run therefore cannot silently become a broad per-mod exact claim, and a CSV edit cannot manufacture G6 PASS without a machine-addressable receipt.


## 2026-12-08 non-ASCII vessel selection: behavior PASS with wrong vessel identity

B0 regression run `48156416071` isolated Bastion and D-15 into separate freshly materialized server roots. That removed the earlier cross-vessel Bastion carry-over, but exposed a second control-channel defect:

- Bastion completed exact-profile G6 normally.
- The D-15 probe completed the station-transition behavior and the strict transition validator passed.
- Save-root identity then correctly rejected the run because the authoritative campaign save recorded `submarine="Azimuth"`, not `[LRSS] D-15歼星舰`.
- Therefore the failure was not G6 transition behavior and not residual cross-vessel state. The Linux PTY `sub "[LRSS] D-15歼星舰"` command had not reliably selected the non-ASCII target and the server continued with its default vessel.

Official Barotrauma source at `d0f6921309e3e172ca9e6113bea8335d5bd35324` defines `ServerSettings.SelectedSubmarine` as a saveable property. Canonical commit `73e3ff1b52b0e49c3e0fa0e295f0baeebf134007` now writes the exact target vessel into `serversettings.xml` as UTF-8 **before** server startup. The console `sub` command remains diagnostic only; the campaign save-root `submarine` field remains the acceptance authority.

The combined canonical fast gate, including a non-ASCII `[LRSS] D-15歼星舰` persistence unit test, passed in run `48159945448`.
