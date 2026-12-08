# Performance + Stability continuation — current-main state

Updated: 2026-12-09 (UTC+08)
Branch: `performance/stability-current-main-2026-12-09`

## Authority and release identity

- Synced main head used to start this continuation: `48e6400a69c1e9882cce79157f20727225a9a620`.
- Gate authority remains `docs/governance/GLOBAL_MOD_REGISTRY.csv` plus `docs/governance/SERVER_ACCEPTANCE_GATES.md`.
- Current B0 exact profile is not reconstructed from memory. The accepted source is pinned by main evidence:
  - source commit: `60890d66644d370dc6e7962201cbc01f460b893e`
  - profile: `QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml`
  - profile SHA-256: `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`
- Current B0 performance member remains **Enhanced Loading (3623124595) only**. Rebound Guard, Shadow Culling and QYZ Enhanced Loading Exception Cleanup are research/non-B0 unless a new exact composition is intentionally promoted.
- Historic complete freezes remain **UNATTRIBUTED**. No result below changes freeze causality.
- No user live configuration was modified.

## G6 harness result and pivot

The Linux protocol fake-client G6 control progressed far enough to:

- start the dedicated server;
- connect/authenticate a protocol client;
- start a campaign/outpost round;
- transfer and acknowledge the campaign save.

But two targeted attempts still could not produce a server-side playable `Client.Character`:

- run `48112451308`, commit `bf9ee01f...`: full CharacterInfo added to RESPONSE_STARTGAME;
- run `48113689621`, commits `6e019f0e...` + `bcb6e1eb...`: proactive lobby UPDATE_CHARACTERINFO plus processing window.

The second run still failed the same explicit `clientlist -> playing` witness. A campaign save was produced (SHA-256 `8dcc97ecc1b8b22e721f7e70b6090e0e9b79e116896fb66efd05cb94918bfeee`), but A→B was never entered.

**Classification:** HARNESS/PROTOCOL LIMIT, not a freeze and not a mod regression. Stop spending the primary G6 path on fake-client character emulation.

The preferred next G6 architecture is the exact upstream 1.15.34.1 Windows client networking stack plus a server-side transition harness. Existing fleet/military work already provides most of this architecture.

## Official Windows cloud client blocker

Existing fleet/military evidence had a cloud-built exact upstream client that remained alive for the whole probe but never appeared on the server. Source review found a concrete startup gate:

- initial `GameMain.waitForKeyHit = true`;
- `ConnectCommand` is only processed after `loadingScreenOpen` becomes false;
- a non-interactive Windows runner cannot provide the key hit.

A performance-lane probe now builds the exact upstream SHA `d0f6921309e3e172ca9e6113bea8335d5bd35324` with **one test-only startup change** (initial key gate false). Network code is not modified. Workflow:
`.github/workflows/performance_official_cloud_client_connect.yml`.

This is a harness-enablement patch, never a claim about production client behavior or FPS.

## Resource soak control result

Run `48113472008` used vanilla 1.15.34.1 Linux DedicatedServer with 30 spawned Crawlers.

Observed before natural round termination:

- server started: yes
- round started: yes
- hard/material errors: 0
- responsiveness barriers: PASS at ~20/40/60/80/100 s
- natural/no-level state observed around 120 s under enemy pressure
- samples: 121
- RSS mean: ~509.59 MiB
- RSS peak: ~513.41 MiB
- last-quartile RSS minus first-quartile RSS: **-11.09 MiB**
- last-quartile threads minus first-quartile threads: **-1.5**
- CPU mean: ~14.72%
- CPU p95: ~17%

The workflow failed because the probe treated the natural end of the stressed no-client round as a responsiveness failure. This is **not G7 FAIL**.

The stress and long-residency semantics are now separated:
- 30-Crawler pressure window: 90 s;
- no-enemy long residency: 300 s.

### Exact current-B0 footprint signal

Run `48114408569` successfully materialized the pinned B0 profile and downloaded all 15 Workshop roots before running the earlier 180-second pressure form of the probe. The round naturally ended at about 120 seconds, so the job result is a harness/stress-duration failure rather than a G7 failure.

Observed while the exact B0 round remained live:

- hard/material errors: 0
- responsiveness barriers: PASS at ~20/40/60/80/100 s
- samples: 121
- RSS mean: ~1049.99 MiB
- RSS peak: ~1052.98 MiB
- last-quartile RSS minus first-quartile RSS: **-7.97 MiB**
- threads: 22.0 first-quartile mean → 22.0 last-quartile mean; peak 23
- CPU mean: ~21.17%
- CPU p95: ~23.9%

Compared with the vanilla control, this is a **profile footprint signal only**: B0 carries much more content and roughly doubles the observed RSS in this scenario, so it is not an Enhanced Loading A/B efficacy claim. Crucially, neither run showed monotonic RSS/thread growth during the valid live-round window.

## Cross-route lifecycle signal to investigate

The latest fleet/military branch has a reusable Windows ConPTY + psutil lifecycle probe. Its four-cycle route result passes lifecycle semantics with no hard errors but records:

- start RSS: 1,573,834,752 → 1,702,203,392 → 1,869,852,672 → 1,877,618,688 bytes
- total start-to-start growth: **303,783,936 bytes**
- threads: 36 → 30 → 34 → 33
- handles: 801 → 770 → 777 → 774

Threads/handles are not monotonic. The RSS increase is therefore a **review signal**, not a leak claim and not a freeze witness.

The performance lane now generalizes that probe to eight current-B0 Windows cycles and records immediate + cooldown resource samples. Lifecycle success is evaluated separately from resource trend; RSS growth alone does not reject a high-value candidate.

## New current-main tooling

- `scripts/probe_server_resource_soak.py`
- `.github/workflows/performance_resource_soak_smoke.yml`
- `.github/workflows/performance_current_b0_resource_soak.yml`
- `scripts/probe_performance_cloud_client_connect.py`
- `.github/workflows/performance_official_cloud_client_connect.yml`
- `scripts/probe_windows_lifecycle_resources.py`
- `.github/workflows/performance_current_b0_windows_lifecycle.yml`

All current-B0 workflows bind to the pinned B0 source/profile hash. Old performance FULL results cannot become current B0 G8 evidence by reference.

## Gate status affected by this round

No performance candidate is promoted by this round yet.

- Enhanced Loading: current registry G6 stays PENDING.
- Rebound Guard: G6/G8 stay PENDING/non-B0.
- Shadow Culling: graphics/FPS remains LOCAL_GATE; no cloud result may override that.
- ItemOptimizer remains blocked on exact 1.15.34.1 API incompatibility.
- Historic freeze attribution remains F0 / UNATTRIBUTED.

The current jobs must produce exact receipts before any registry status moves.

## Current-B0 pressure / empty-server lifetime result

Run `48115981566` split the exact pinned B0 resource test into a 90-second pressure arm and an attempted 300-second no-enemy arm.

### 90-second pressure arm — VALID

- pinned B0 profile SHA-256: `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`
- 30 Crawlers
- server started / round started / explicit end: yes
- responsiveness barriers: PASS at ~20/40/60/80 s
- hard/material errors: 0
- samples: 90
- RSS mean: ~1068.43 MiB
- RSS peak: ~1069.79 MiB
- last-quartile minus first-quartile RSS: **-4.66 MiB**
- threads: ~23.45 first quartile -> ~21.73 last quartile; peak 28
- CPU mean: ~16.65%; p95 ~17.9%

This is useful high-load G7 supporting evidence. It is not a full long-duration G7 by itself.

### Attempted 300-second no-enemy arm — harness shape invalid after ~120 s

The server stayed responsive and produced no hard errors through ~100 s, then naturally ended the empty round around 120 s. During the valid live-round window:

- samples: 121
- RSS mean: ~1070.95 MiB
- RSS peak: ~1082.83 MiB
- last-quartile minus first-quartile RSS: **-46.24 MiB**
- threads: ~24.77 first quartile -> ~22.07 last quartile; peak 35
- CPU mean: ~17.40%; p95 ~18.9%

Upstream 1.15.34.1 `GameServer.Update` explains the 120-second boundary: with zero connected clients,
`connectedClients.All(...)` evaluates true for `isCrewDown`; the release-server no-player/no-respawn branch then advances `EndRoundTimer` with `EndRoundDelay = 120.0f` and calls `EndGame`.

**Classification:** expected vanilla empty-server lifecycle, not a freeze, not a B0 regression, and not evidence of a memory leak. Do not patch production server semantics merely to force a longer soak. The >120 s long-residency test will be rerun once the official cloud client can remain connected with a real server-side Character.

## Current-B0 Enhanced Loading exception cleanup proof

Run `48116459134` is a PASS for the narrow current-B0 cleanup claim:

- pre-generation GC mode: `Interactive`
- injected Enhanced Loading exception path before throw: `SustainedLowLatency`
- cleanup finalizer before/after: `SustainedLowLatency -> Interactive`
- observer finalizer sees: `Interactive`
- original exception remains observable as `System.InvalidOperationException`
- server remains responsive to `gameversion` after the fault
- hard/material errors: 0

The persisted receipt is `projects/performance_stability_current_2026-12-09/enhanced_cleanup_current_b0/RESULT.json`.
This proves only the narrow exception cleanup on the exact pinned B0 package set plus the isolated test overlay. It does **not** promote normal-round G2, G5, G6, G7 or G8 and does not attribute historical freezes.

## Current-B0 Enhanced Loading fixed-seed semantic ABBA

Run `48116953346` is a PASS for the current release composition's Enhanced Loading semantic-equivalence question.

Single production-package change:
- CONTROL: exact pinned B0 minus Workshop `3623124595`
- ENHANCED: exact pinned B0

Order: `CONTROL#1 -> ENHANCED#1 -> ENHANCED#2 -> CONTROL#2`.

Results:
- all four runs valid: yes
- CONTROL repeat stable on semantic gate fields: yes
- ENHANCED repeat stable on semantic gate fields: yes
- CONTROL vs ENHANCED semantic differences: **none**
- `level_cells_sha256` in all four runs: `D68125CEBD3B259C11CD13FEBDAAE1B776EA0F8BE341EDBAE05ABE0F1CCF4035`
- `submarines_sha256` in all four runs: `BD157323C5AEA08DCC17D20E29AF987510EBBF0398917145DD09BD5C64748DED`
- hard errors: 0 in all four runs

Post-`RoundStarted` Item/MapEntity snapshots varied even between repeats of the same arm (for example CONTROL item count 2326 vs 2328 and ENHANCED 2327 vs 2332), so they remain observations rather than semantic gates.

Persisted receipt: `projects/performance_stability_current_2026-12-09/enhanced_semantics_current_b0/RESULT.json`.

This replaces reliance on old FULL-profile semantic evidence for the current-B0 Enhanced Loading claim. It does not close G6 or final G8 acceptance by itself.

## Exact current-B0 Windows eight-cycle lifecycle

Run `48117257475` is a PASS for current-B0 Windows server G7 lifecycle/resource evidence and first reuses the accepted preplay runner to prove fresh campaign + exact second-process reload.

- profile SHA-256: `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`
- fresh and reload both start, sustain 20 s, end cleanly, and exit 0
- save SHA-256 remains `762c30f26c37269b602e6c53bed7e01e5abb2852180211cdc9276a35f4124736`
- 8/8 lifecycle cycles start and end; hard/material errors: 0
- RSS starts (bytes): 1583939584, 1698828288, 1702359040, 1701216256, 1706622976, 1572569088, 1544241152, 1549070336
- first-to-last RSS: **-34,869,248 bytes**
- RSS slope: **-16,678,375.62 bytes/cycle**
- cooldown RSS slope: **-19,318,247.62 bytes/cycle**
- threads: 35, 31, 31, 33, 31, 28, 28, 29
- handles: 795, 767, 776, 779, 776, 764, 770, 764
- resource signal: `NO_MONOTONIC_RESIDUE_SIGNAL`

Therefore the earlier fleet/military four-cycle +~304 MB RSS observation is not evidence of a sustained current-B0 leak; the longer exact-B0 run shows early warm-up followed by a lower plateau. This strengthens G7 only; G6 and final G8 remain separate.

## Official client depot availability

Run `48119291383` directly requested Windows client depot `602961` at public manifest `1646995716997024636` using anonymous SteamCMD.

Steam returned:

`Depot download failed : missing license for depot (No subscription)`

No `Barotrauma.exe`, `MainIconsAtlas.png`, `MapHUD.png`, or `waterbump.png` was delivered. Artifact ID: `16195410172`; artifact SHA-256: `76c7fb77b761f6e2b143f8d660ed028854300f4c538420cb358d0131539bb6a9`.

**Decision:** stop anonymous client-depot retries. The cloud official-client path must use either an upstream-supported headless/no-render path or a narrowly scoped test bootstrap. This is a harness availability issue, not a mod failure and not a freeze attribution.

## Current-B0 cleanup G5 persistence

Run `48119251824` is a PASS for the exact pinned B0 + cleanup campaign persistence profile.

- base B0 SHA-256: `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`
- ephemeral test profile SHA-256: `488b37951f7c0635ca1bd9ad4aa0d6fa334483f1a6a2a8d396389977a75104ce`
- semantic SHA-256: `9e15d2833a875c45f57f4e98bdc0d11d86a53f90dec29cdbc48b66f78d9c5012`
- 23 profile entries
- fresh campaign: PASS
- exact D-15 vessel identity: PASS
- fresh save: `qyz-preplay-ci.save`, 289511 bytes, SHA-256 `c1cf9ad933627dbc8b24d2d519c2c43971b4afa0af826d90769f44b9a89cb346`
- package payload drift before reload: none
- second-process same-save reload: PASS
- reloaded round: PASS
- fresh/reload material errors: none

Cleanup support G5 is therefore `PASS_PROFILE`. A later eight-cycle lifecycle run promoted G7 to `PASS_PROFILE`; G8 and client acceptance remain independent pending gates.



## Continuation: gate repair, G7 evidence import, protocol/G5 expansion

This continuation keeps the historical complete-freeze incident **UNATTRIBUTED** and separates test-infrastructure failures from mod/runtime failures.

### Gate/harness false failures repaired

1. **Protocol round-start witness** — `scripts/probe_current_b0_protocol_clients.py` used a double-escaped round-start regex, so a real `Round started.` could never satisfy the witness. Fixed in commit `defac3352002092ac368ad9048d9f08fb3ffb827`.
2. **Cleanup G7 dependency** — the lifecycle semantics had already passed, but one rerun failed because the Windows runner lacked `psutil`. The workflow now installs it explicitly; commit `c228728d8f1c5d7d15f574c5041a04cd004e5789`.
3. **Current-B0 acceptance membership** — the validator incorrectly used `DriftState` as B0 membership. It now checks `ReleaseRole == B0_ACTIVE`; commit `44b46efb5352770819f44477abea1cb3309672df`. After this repair the acceptance gate reduces correctly to **Enhanced Loading G6=PENDING** rather than a false drift failure.
4. **Rebound pressure ABBA summary schema** — the comparator read `resource_summary`, while the soak probe emits `summary`. Fixed in commit `0128ee147305156a21ba62202c5141b85910b2c6`.
5. **Protocol fake-client server settings** — the current protocol workflows had regressed from the older successful 32-client harness by copying production settings with `RequireAuthentication=True` and `MaxPlayers=10`. The test clients intentionally have no Steam ticket. Protocol/composite harnesses now use `RequireAuthentication=False`, `MaxPlayers=40`, private server scope only; commits `340221d2a841f9d5a67efe7df721988ac222134a` and `c01b5512d08bd703bfa7ef60860188e59f1c4704`. This is test-only server configuration, not a release-setting change.
6. **Workshop transport noise** — a protocol rerun then failed before runtime because SteamCMD returned repeated `No Connection` while downloading Workshop roots. Protocol download now retries and verifies missing roots before runtime; commit `d25e51ed725b19cc160dab95d2f758261e7e2620`.

### Existing G7 evidence promoted instead of rerun

Two successful eight-cycle Windows lifecycle runs were converted into durable receipts and imported into the registry:

- QYZ Enhanced Loading Exception Cleanup: run `48121108514`, job `147671724401`, eight rounds, no hard errors, resource signal `NO_MONOTONIC_RESIDUE_SIGNAL`; receipt `cleanup_g7/ACTIONS_RECEIPT.json`; registry G7 -> `PASS_PROFILE`.
- NoMoreRubberbanding: run `48122466684`, job `147676474124`, eight rounds, no hard errors, resource signal `NO_MONOTONIC_RESIDUE_SIGNAL`; receipt `nomore_g7/ACTIONS_RECEIPT.json`; registry G7 -> `PASS_PROFILE`.

NoMore's positive RSS slope is preserved as an observation, not promoted to a leak claim because RSS and thread starts are not monotonic. Registry/freeze/localization gates all passed after the import. Commits: `2fe498c234f3ba52193d08bc46d1d2c73fe0adff`, `2f4c8fb0c847c139f2465de3dfa75be5954a509c`, `bd42591d8fd612b985574d2611fafcf3cc1220e1`.

### Long-residency boundary

The 300-second no-client soak ends at about 120 seconds because upstream server logic treats an empty connected-client set as crew-down and advances the release-server no-player end-round timer to 120 seconds. This explains the prior `No level loaded` barrier without requiring a mod or leak hypothesis. The next >120 s long-residency proof must keep a protocol/real client present; do not weaken the barrier or patch production semantics.

### New G5 matrix

`.github/workflows/performance_current_b0_overlay_g5.yml` (commit `e223098849c82fc98c336d59830a35d9c1bb8cad`) reuses the accepted Windows `preplay_exact_server.py` pipeline to test Rebound Guard, NoMoreRubberbanding and Shadow Culling as separate exact-B0 ephemeral Workshop overlays against the same D-15 campaign save -> second-process reload path. This closes three G5 gaps without duplicating harnesses.


## Continuation: protocol load, composite stress, and real long residency

The protocol and residency harnesses have now been corrected and converted into durable positive evidence. These results do **not** change the historical complete-freeze posture, which remains `UNATTRIBUTED`.

### Rebound protocol load: 8 and 32 clients

Run `48135121331` at head `c50b1bb1465247741cac7f8568390030e249850a` restored the known-good lobby-first protocol ordering and passed both matrix arms:

- 8 clients: 8 connected, 8 ingame, 0 disconnects, no hard errors; RSS mean ~1.220 GB, peak ~1.225 GB; threads 23–26, last 23.
- 32 clients: 32 connected, 32 ingame, 0 disconnects, no hard errors; RSS mean ~1.289 GB, peak ~1.291 GB; threads 22–26, last 23.

Receipt: `rebound_protocol_load/ACTIONS_RECEIPT.json`.

The earlier 8/32 failures are therefore classified as harness regressions (authentication/max-player settings plus post-start connection ordering), not Rebound instability and not evidence for the historical freeze.

### Rebound D-15 + hostile + 32-client composite stress

Run `48135121161`, job `147721419450`, exact B0 + Rebound research profile, passed a 120-second composite window with `[LRSS] D-15歼星舰`, 30 spawned crawlers, and 32 protocol clients:

- 32 connected / 32 ingame
- 0 disconnects
- no material server errors
- RSS mean 1,677,467,750 bytes, peak 1,694,236,672 bytes
- server thread count 22–25, last 23

Receipt: `rebound_composite_stress/ACTIONS_RECEIPT.json`.

This is strong multiplayer/cross-route stress evidence but is explicitly not a G8 receipt and does not substitute for G6.

### Exact current-B0 300-second residency

The previous 120-second “No level loaded” barrier was proven to be the vanilla no-player round-end boundary rather than resource exhaustion. A one-client lobby-first keepalive was first validated in vanilla run `48136426373` for 150 seconds, then used only to keep the exact current-B0 long-residency arm alive.

Run `48135251492`, job `147721896909`, exact B0 profile hash `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`, passed both arms:

- 90 s high-load: 90 samples, no material errors, RSS mean 1205.70 MiB, peak 1213.36 MiB, late-minus-early quartile +3.05 MiB, thread quartile delta -2.0.
- 300 s one-client keepalive: 300 samples, no material errors, RSS mean 1157.74 MiB, peak 1180.16 MiB, late-minus-early quartile **-19.42 MiB**, thread quartile delta **-0.67**, thread peak 25, CPU mean 20.17%, p95 24.9%.

Receipt: `resource_soak/ACTIONS_RECEIPT.json`. The exact current B0 therefore has a genuine >120-second residency proof with no monotonic RSS/thread residue signature.

### Rebound background task lifecycle audit

Pinned upstream source `NewBlackovo/mod-optimization@8bd21ea459c9e0bdba90fa4b636006acf42901e5` shows that Rebound uses a central `ModWorkScope` with cancellation, task tracking, bounded wait and reset on shutdown. NearbyItemIndex background builds use that scope and cancellation token. Plugin disposal shuts the scope down before cache teardown. DiagnosticLog owns one writer thread and joins it with a 500 ms bound.

Receipt: `rebound_task_lifecycle/SOURCE_AUDIT.json`.

Runtime G7 remains authoritative: source-level lifecycle design is corroboration, not a substitute for process/thread residue measurement.


## Continuation: exact-B0 multiplayer gate and G8 closure

### Enhanced Loading current-B0 evidence is now machine-pinned

`scripts/validate_current_b0_performance_acceptance.py` now refuses release acceptance if any of these exact/current B0 receipts disappear or drift:

- fixed-seed semantic equality: `enhanced_semantics_current_b0/RESULT.json`;
- Windows eight-cycle lifecycle/resource residue: `windows_b0_lifecycle/RESULT.json`;
- exact B0 300-second one-client-keepalive residency: `resource_soak/ACTIONS_RECEIPT.json`;
- Enhanced Loading 2.2 source-visible worker audit: `enhanced_loading_worker_audit/ACTIONS_RECEIPT.json`.

G1/G2/G5/G6/G7/G8 registry gates and the historical-freeze `UNATTRIBUTED` witness remain independent mandatory checks. At this continuation point the acceptance gate is still expected to be blocked by **G6=PENDING**, not by a stability regression.

### Final B0 multiplayer stress is now separate from Rebound research

Earlier 8/32 and D15+hostile+32 positive runs were exact B0 **plus Rebound**, therefore they are research-overlay evidence and must not substitute for final-composition load proof.

`.github/workflows/performance_current_b0_protocol.yml` now runs the exact released B0, with no performance research overlay, in three same-harness scenarios:

1. 8 protocol clients / Dugong / 75 s;
2. 32 protocol clients / Dugong / 75 s;
3. 32 protocol clients / `[LRSS] D-15歼星舰` / 30 crawlers / 120 s.

The workflow uses the corrected lobby-first client ordering, `RequireAuthentication=False`, `MaxPlayers=40`, pinned fake-client source, exact B0 profile hash, and Workshop download retries. These are final-B0 protocol/stress gates, not G8 by themselves.

### G8 closure boundary is now explicit

The historical `CURRENT_MAIN_COMPOSITION_RECEIPT.json` correctly identifies the exact B0 composition but explicitly records **G6=PENDING**, so it remains a historical `PASS_PROFILE` composition receipt rather than a final closure receipt.

`scripts/build_current_b0_g8_receipt.py` and `.github/workflows/performance_current_b0_g8.yml` now build a fresh final receipt only when the current registry has G1/G2/G5/G6/G7 accepted for Enhanced Loading and all exact-B0 semantic/lifecycle/300 s/worker evidence remains valid. The first run is intentionally red while G6 is pending; this is a gate working as designed, not a runtime failure.

### G6 lanes

The canonical vanilla G6 control remains PASS_PROFILE and cannot be inherited by Enhanced Loading.

- The dedicated exact-B0 server batch was manually retriggered after the run-70 lock, authoritative B0 payload verifier and reusable fake-client fixes. Its latest fast failure occurred before the game transition state machine; the baseline lock was revalidated locally, so no mod/freeze claim is made from that failure.
- The performance Windows official-client exact-B0 G6 lane now uses fixed campaign seed `QYZG6V1-01`, avoids dead-end B destinations by requiring an onward C connection, and retries Workshop downloads. Its latest run reached a long runtime window before failing. The workflow already persists per-phase `AB.json`, `BC.json`, `C_RELOAD.json`, save inspections and aggregate `RESULT.json`; diagnosis is waiting only on temporary GitHub Actions log/artifact API rate limiting.


## Continuation: exact-B0 multiplayer stress and G6 convergence

### Exact released-B0 multiplayer/composite stress is now durable evidence

Workflow run `48143198519` at `2f8cfb71c59d207bac75c860452b3fe63e334f1f` passed all three exact released-B0 scenarios against profile SHA `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`:

- 8 protocol clients: 8 connected / 8 ingame / 0 disconnects; no hard errors; thread range 21-25, last 22.
- 32 protocol clients: 32 connected / 32 ingame / 0 disconnects; no hard errors; thread range 21-27, last 22.
- D-15 + 30 crawler + 32 protocol clients: 32 connected / 32 ingame / 0 disconnects over the 120 s composite arm; no hard errors; thread range 21-25, last 22.

Normalized receipts are committed under `current_b0_protocol/`, with `AGGREGATE_RECEIPT.json` requiring all three scenarios. Historical complete-freeze attribution remains **UNATTRIBUTED**.

The fresh G8 builder and current-B0 acceptance validator now both require this exact-B0 aggregate. Therefore multiplayer/composite stress can no longer disappear while an old G8/registry value remains green.

### G6 has become the sole server-side release blocker for Enhanced Loading

Canonical vanilla G6 is already independently PASS, but it is deliberately **not transferred** to Enhanced Loading/B0.

The exact-B0 G6 branch initially failed before game runtime because the B0 public-payload lock was incorrectly requested from historical source commit `60890d6`, where that metadata file did not yet exist. The metadata first exists at `9289b5f847ffbcb2d2adeee53109aed1beed3371`, which carries the matching current release profile SHA. The G6 workflows now keep:
- frozen B0 profile/local package source: `60890d66644d370dc6e7962201cbc01f460b893e`;
- frozen payload lock/server evidence/STATUS metadata: `9289b5f847ffbcb2d2adeee53109aed1beed3371`.

After this separation, G6 tooling run `48151382079` passed, and exact-B0 batch run `48151389185` advanced through profile materialization, 17 public-root payload-tree verification, canonical protocol witness build, and into real Bastion G6 runtime.

A strict importer now exists at `.github/workflows/performance_import_exact_b0_g6.yml`. It refuses vanilla inheritance and only promotes Enhanced Loading G6 after an exact-B0 artifact proves profile hash, payload lock MATCH, and both Bastion/D15 G6 variants PASS.

### Official-client G6 remains an independent corroborating lane

The earlier Windows official-client lane loaded server+B0+harness without material errors but did not actually connect the client, so no A->B transition started. This is a client-harness failure, not a mod failure. The probe now adds `-skipintro`, records the client exit code, and collects fresh client debug/log tails; run `48151168764` is the diagnostic rerun. Graphical/FPS client acceptance remains separate from server G6.

### ItemOptimizer remains repairable HOLD, not discarded

The first compatibility ABBA produced four valid pressure arms and no hard errors, but its witness collector incorrectly looked for `SERVER.txt` while the soak probe writes `server.txt`. That explains the two missing semantic witnesses and is fixed in commit `19dac1b7c1ba48ffd684fa07b5a51289bdd21daf`.

The same first ABBA also observed about +0.85% mean RSS and +10.24% mean CPU for the safe-degraded ItemOptimizer arm. This is an observation, not historical-freeze causality. The rerun explicitly separates:
- compatibility/safety witness PASS;
- promotion recommendation, which requires actual whole-profile benefit.

Because the removed `mapEntityUpdateTick` causes the core UpdateAll takeover to fail closed, future ItemOptimizer work should test useful peripheral subsets rather than promote the current default bundle merely because it compiles.


## Final current-B0 performance acceptance closure

The current released B0 performance route is now **closed at final acceptance**, while optional research continues.

### Exact-B0 G6

Canonical exact-B0 station-transition run `48139473724` / job `147736850176` passed on game 1.15.34.1 with exact profile SHA `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`, public payload `MATCH`, scope `EXACT_B0_21_ENABLED_PRODUCTION_PACKAGES_NO_TEST_MOD_OVERLAY`, and both:
- Bastion F 1.06: PASS;
- [LRSS] D-15歼星舰: PASS.

The normalized performance receipt is `g6_current_b0/ACTIONS_RECEIPT.json`; Enhanced Loading G6 is `PASS_PROFILE`. Vanilla G6 was not transferred as candidate evidence.

### Fresh exact-B0 G8

`current_b0_g8/RECEIPT.json` is persisted, schema `qyz.performance.current-b0-g8-final.v1`, errors empty, `pass=true`, `recommended_registry_status=PASS_PROFILE`.

Fresh G8 directly binds the frozen B0 identity plus:
- fixed-seed semantics;
- Windows eight-cycle lifecycle;
- 90 s high-load and genuine 300 s one-client residency;
- source-visible Enhanced Loading worker audit;
- exact-B0 8-client, 32-client, and D-15 + 30 crawler + 32-client protocol/composite stress;
- exact-B0 Bastion+D15 G6 receipt.

The G8 workflow persists the receipt and registry citation; an old registry G8 value cannot substitute for this fresh receipt.

### Enhanced Loading Windows ClientGate

Historical Windows client acceptance was migrated only after exact package identity matched current B0 Enhanced Loading 2.2:
- filelist SHA-256 `583eb7410ca7637f5cd353dc4f9c0d48238fcab10053690f7b4ab755bc9424fa`;
- Barotrauma 1.15.34.1;
- new campaign -> playable/movement -> autosave -> graceful exit -> full restart -> same save reload -> playable/movement again;
- zero material runtime errors.

Normalized receipt: `enhanced_loading_client/ACTIONS_RECEIPT.json`. Enhanced Loading `ClientGate=PASS_PROFILE`.

The separate cloud official-client lane remains an environment blocker only: the GitHub runner lacked Steam client bootstrap and complete graphical client content. It is not a mod failure and does not override the accepted Windows client evidence.

### Final acceptance

GitHub Actions run `48154633940`, job `147790566931`, head `ed0bd4b32b316431f8f1b8312dd50aa773287807`: **SUCCESS**.

The final validator printed:
- current-B0 Enhanced Loading has G1/G2/G5/G6/G7, fresh exact G8, and exact-package Windows ClientGate acceptance evidence;
- fixed-seed semantics, Windows eight-cycle lifecycle, 300 s residency, exact 8/32/D15-hostile stress, and source-visible worker audit are pinned;
- historical complete freeze remains **UNATTRIBUTED**.

Therefore the current B0 performance default is no longer blocked by a server-side acceptance gap. Optional performance candidates remain separate research.

### ItemOptimizer continuation

Corrected safe-degraded ABBA run `48151733781` / job `147780335968` is now durable at `itemoptimizer_compat_abba/ACTIONS_RECEIPT.json`.

All four arms were valid, no hard errors, stale UpdateAll takeover safely failed closed, current StartRound hook was witnessed, and the stale hook did not return. However the paired comparison observed:
- RSS mean +1.398%;
- RSS peak -0.392%;
- CPU mean +2.078%;
- CPU p95 +1.149%;
- thread peak -2.222%.

So compatibility/safety is PASS, but default promotion remains `NOT_RECOMMENDED_CPU_REGRESSION`. The original Workshop stays HOLD while the symmetric all-off/minimal/default subset matrix searches for a safe positive-benefit frontier. The 1.15.34.1 UpdateAll takeover itself requires semantic redesign, not a constant-value API shim.

Historical complete-freeze attribution remains **UNATTRIBUTED** throughout.
