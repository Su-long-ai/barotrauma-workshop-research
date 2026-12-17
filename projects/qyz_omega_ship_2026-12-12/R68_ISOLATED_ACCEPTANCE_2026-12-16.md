# R68 isolated licensed DedicatedServer acceptance — 2026-12-16

Scope: QYZ OMEGA R68 SHOULDER MAINT, exact ship SHA256
`18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4`.
The submarine was *not* modified.

## Verified: forward/reverse mobility in a real R68 round

- Installed Windows DedicatedServer **1.15.38.1**, native Home & Harbor loaded, SHA256 `5931cd955a1aac310384be5f78a2c88cb57069affba9ffb91724203f3626202a`.
- Submarine reported from the loaded game entity: **乾元·极 [R68 SHOULDER MAINT]**. Sandbox seed `s9vy6k4u`. Native round start and end both observed; server exited **0**, no hard errors.
- Pinned mobility assertions from `9e52c432684b37cb970ab933c44ff94153146983` (Git blob `b2b49ce65b20a50807c2c851f46f922f7fd59501`). One disposable test package appends the process driver after the exact assertions; shipping hull and propulsion unchanged.
- Three intended engine entities were found: **179**, **1428**, **1429**. Native steering response: **+8587.803 px** forward and **−13858.836 px** net reverse. Peak/min X velocity **+5.504 / −4.234** in game units; all three engines produced reverse force. Stock force values unchanged.
- The 30-second reverse attempt already demonstrated negative velocity but sampled before the boat passed its reversal point. The corrected test waited 60 seconds and kept the original negative net displacement gate. It now passes, not merely by a changed threshold.

## Isolation requirements

Do not test through the player's live client or mutate the installed config, saves, Workshop, foreground window, or other running process. Licensed assets stay on the owning Windows machine. The new [sandbox-only runner](scripts/run_r68_isolated_rounds.py) makes a fresh private runtime from an existing licensed installation and a trusted LuaCs test package, uses a separate test save root, non-public server settings, ephemeral ports and hidden, below-normal-priority process creation. It only stops the child it started. It needs multiple gigabytes of staging space. The original game need not be closed.

Start with `--preflight`: it does not launch anything. The exact committed launcher blob `18d002a38d13059cd6e90bddfc27d29c62a51521` passed the Windows no-launch readback for all ten pinned probe names, including a CRLF checkout simulation. The mobility PASS above came from the equivalent one-probe driver; do not infer the remaining gates from this preflight.

```powershell
python .\scripts\run_r68_isolated_rounds.py --install-root "<installed Barotrauma>" --luacs-root "<approved LuaCsForBarotrauma>" --ship "<canonical .sub>" --workspace "<existing separate scratch>" --preflight MOBILITY
```

To run the dedicated case, remove `--preflight`. Verify `MATRIX.json` and each per-case receipt. The runner matches Git blob digests even when the checkout converted LF to CRLF, confirms the exact ship at round start, distinguishes successful results from absent ones and refuses to treat a process-launch failure as a ship failure.

## Verified: a stock campaign saves and reloads on a second server process

A new native MultiplayerCampaign selected the exact R68 ship, opened the first outpost round and exited cleanly. Its isolated save was **173,052 bytes**, SHA256 `9dc907ad1d62be19eb9a80bdd16b7d492f1d5b4c92e740879c0b29575f49a0b0`. A separately started server used the stock loader with that explicit private file, recognized the native campaign and loaded the exact R68 submarine into another round. Both phases started/ended normally, loaded the official DLC, exited 0 and reported no hard error. The reload used no live client and did not enumerate the player's default saves.

## Open sandbox validation

The older shoulder probe could not resolve raw serialized IDs 2298/2322 in the server's runtime item table, despite resolving both named hulls. The candidate contains one stock `descendantsmallpump` in each named shoulder. The probe now checks that unique hull/prefab binding before applying the same native repair assertions. No test threshold or part of the submarine was modified. Likewise legacy `<Lua>` package entries were rejected by the installed server before LuaCs initialized, so the private runner now stages the same checked script as `<Other>`, as the successful fixtures already did. The package source blobs remain pinned and the normalization is recorded per case.

## Acceptance checkpoint: what failed and what was interrupted

The corrected shoulder fixture did start a real licensed R68 round. The two planned pumps were unambiguously bound (runtime IDs **2115/2139**, canonical serialized IDs **2298/2322**). Both stock repair orders were accepted and both mechanics had wrenches, but neither entered the shoulder or improved the damaged pump from 25% by the 20-second limit. Treat **that fixture** as a native assertion failure. It does not yet distinguish blocked movement from a repair-objective prerequisite; the native `GoTo` versus same-room repair control must still be read back.

The last directly observed D5 log showed live native repair attempts and then automatic end-of-round because no player was left standing at the stock 120-second limit. Treat that run as **incomplete**, not proof that all eight pumps failed, and do not shorten the test threshold to hide it. A repeat must supply a normal isolated test witness that keeps the round alive, or report explicitly that its probe did not finish. Do not connect to an external or live player server.

The isolated runner now records separate verdicts for a completed native check, setup failure, an empty-crew early end, and a host timeout. The [receipt regression](scripts/test_r68_isolated_receipt_verdict.py) covers 13 scenarios without launching a client or server. No new runtime result was inferred from those unit tests.

## Recovered terminal receipts (read back December 17)

Exact R68 hash and official Windows **1.15.38.1** stayed unchanged. Four of the nine additional isolated cases completed and passed: native ordinary-leak repair, the four distant battery/supercapacitor maintenance points, stabilizer cooling, and broad drainage. Each accepted case started and ended its own actual round and exited cleanly. This is in addition to the mobility and campaign initial-outpost/save-reload passes above.

- **Shoulder maintenance FAIL, reproduced.** Both target pumps remained at 25%. The follow-up found that the stock repair objective's `AIObjectiveGoTo` declared the pump route unreachable. A direct waypoint `GoTo` stayed on the original interior side at 12 seconds. The initial same-hull control could interact with the pump; after five seconds the test character was outside the hull in water, and the character died by the 13-second snapshot. This is not a successful local repair control and is not proof that adding more waypoints will fix the physical transition. Inspect the native obstruction and pressure containment before adjusting the ship.
- **Severe-breach fixture mismatch, with native repair observed.** Legacy R41 gate requires at least three pumps in the selected damaged room. Exact R68's target room contained one. The unchanged probe therefore returned false, even though stock AI stopped the leak after **31 s**, peak water was **43.08%**, final water and damage were **0**, and **all six** AI were alive. Keep the old gate and the observed successful sub-measurements distinct.
- **D5 all-pump maintenance, 16 in-game weapon operations, compound damage:** no final verdict before automatic round end. Partial traces showed real work, including compound damage leaking stopped by 15 s and a 4.849% maximum at the 90 s sample. These are not three passes or three hull failures.

## Not accepted by this note

The failed or incomplete cases above remain open, together with production G6 multi-stop transition and graphical client. Do not promote R68 as fully playable from the observed subset.
