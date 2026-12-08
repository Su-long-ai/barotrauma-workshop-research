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

Cleanup support G5 is therefore `PASS_PROFILE`. G7 and G8 remain independent pending gates.

