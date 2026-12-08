# Passive Windows Client Snapshot — 2026-12-08

Purpose: preserve evidence from the user's currently running Barotrauma client **without** changing the live configuration, focusing the window, restarting the game, or performing an A/B switch.

This is observational evidence only. It is not a controlled performance benchmark.

## Live process

- Barotrauma client was observed running from the Steam installation.
- Initial passive process snapshot:
  - working set: about 1307.6 MiB;
  - private bytes: about 1961.5 MiB.
- No game-window automation or configuration write was performed.
- A later 20-second read-only process sample on a 32-logical-processor system observed:
  - total-machine-normalized CPU: ~0.43% average (background/live-state observation only);
  - working set: ~94.7–95.5 MiB during that sample;
  - private bytes: ~2286.2 MiB.
- The large working-set difference versus the earlier snapshot is itself evidence that uncontrolled live-client memory residency varies substantially; neither sample is accepted as an A/B efficacy result.

## Active performance-relevant packages in live config

Observed in the live config:

| Workshop ID | Package | Version | Declared game version | Live config |
|---|---|---:|---:|---|
| 3621263586 | Shadow Culling | 3.2.3 | 1.15.34.1 | ACTIVE |
| 3623124595 | Enhanced Loading | 2.2 | 1.15.34.1 | ACTIVE |
| 2559634234 | LuaCsForBarotrauma | current installed package | — | ACTIVE |
| 3848036735 | Rebound Guard / Performance & Anti-Rubberband | 0.4.17 target candidate | 1.15.34.1 target | **NOT PRESENT in this live config** |
| 3706355579 | ItemOptimizer | 1.0.30 | legacy/incompatible | NOT PRESENT |
| 3818688419 | NoMoreRubberbanding | 0.3.2 | 1.15.33.2 | NOT PRESENT |
| 3742831029 | NG Logger And Optimizations | 1.3.5 | current candidate | NOT PRESENT |

Exact local filelist evidence:
- Shadow Culling expectedhash: `1409BFB253E07CCA96DFC6F894E01BCC`;
- Enhanced Loading expectedhash: `104D1F2E3D426E3EB0DE29AF555088A7`.

## Canonical-profile warning

The running client config is **not treated as the current canonical CORE/FULL/COMBAT/FLEET profile**.

Reason:
- current canonical generated profiles require Rebound Guard + Enhanced Loading + Shadow Culling;
- the live config lacks Rebound Guard;
- it also contains local/probe packages, including a `__V10_PROBE_SKIPGATE__` entry.

Therefore:
- current live observations can inform Shadow Culling / Enhanced Loading client behavior;
- they must not be used as evidence for the final three-mod performance composition;
- a future controlled client A/B should begin only after the user is no longer actively playing.

## Rebound report provenance

Existing local ReboundGuardReports files predate this current live session. Since Rebound Guard is absent from the active config, those reports are historical client evidence only and are already summarized separately in `REBOUND_WINDOWS_CLIENT_EVIDENCE_V1.md`.

## Safety rule while live game is running

Until the active Barotrauma process exits:
- do not rewrite `config_player.xml`;
- do not switch Workshop packages;
- do not close/restart/focus the game;
- allow only passive process/log/package inspection.

The previous complete freeze remains F0 / UNATTRIBUTED.


## Active __V10_PROBE_SKIPGATE__ contamination

The live config also enables `LocalMods/__V10_PROBE_SKIPGATE__/filelist.xml`.

Exact read-only source inspection shows this is an executable client C# probe, not a metadata-only marker:
- subscribes to static `GameSettings.OnGameMainHasLoaded`;
- starts a coroutine named `V10AutoCampaignProbe`;
- reflects into the main menu;
- selects the New Game tab;
- calls `campaignSetupUI.FinishSetup`;
- waits up to 7200 frames for a live GameSession / GameScreen;
- writes progress to `V10_AUTOROUND_STATE.txt`;
- `Dispose()` is empty and does not unsubscribe the static event.

Consequences:
- the current live session is **not admissible for controlled client performance A/B**;
- passive package/process observations remain useful only as environment evidence;
- future Shadow Culling / Enhanced Loading efficacy tests must use a clean canonical client profile without this probe;
- because the probe has an empty Dispose despite static-event subscription, its own hot-unload lifecycle deserves cleanup before any client unload test.

This is test-profile contamination, not evidence that the probe caused the prior complete freeze.


## Session restart / current-disk preflight update

A later read-only process check observed a new Barotrauma PID, proving the earlier client process had exited and a new process had started.

The current `config_player.xml` was last written **before** the new process start and no longer contains `__V10_PROBE_SKIPGATE__`.

Therefore:
- the old session remains documented as V10-contaminated;
- the new session is not automatically classified as carrying that probe;
- the generic static-event leak reproduction remains relevant to future probe design, but is no longer used to label the current process.

The new session still fails canonical FULL preflight:
- Rebound Guard 3848036735 missing;
- S.A.F.S 3341377109 missing;
- multiple canonical local support packages missing;
- extra/noncanonical Workshop/QOL entries present.

So the current process is still **observation-only**, not an admissible Shadow/Enhanced/Rebound efficacy A/B control.
