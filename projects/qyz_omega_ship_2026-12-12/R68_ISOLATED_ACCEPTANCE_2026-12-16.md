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

## Independent follow-up on official 1.15.40.0 (2026-12-17)

- Exact Windows Dedicated Server SHA-256 `835c3c94dc9a0f0e492d464e1007105696cbbf7ba9c3c01b0ee91285b20ef484`, revision `dc101808c1`, compatible LuaCs 1.0.125. The earlier LuaCs from the old install failed before the test during Character.Create patch initialization; its no-result rounds are not evidence about the hull. The server, default ports, mods and campaign for these tests were isolated from the user's active game.
- **Shoulder AI repair candidate, distinct from canonical R68:** SHA-256 `9a4af862794e2d7e5c21b483134f51a38c874592fe807f6c54e62c7c62028644`. XML five position-only changes: structure 1325 rect y +170; 1356/1374 rect y +120; pump 2298/2322 rect y –100. All ID, wiring, device parameters and other serialized entities unchanged. The position-only first test removed the path obstruction (both left/right mechanics entered their destination hull by 2.5 s) but neither could reach the high pump. The second candidate, including the pump shift, passed the unchanged `65c23396b29946bbcf6c0ce347416e488f4aef14` probe on clean official dedicated startup with licensed DLC: both real mechanics entered, interacted and repaired each pump from **25% to 100% by 15 s**; 2/2; native StartRound/EndRound, exit code 0, no hard errors. This is a narrow repair result, not a ship-wide R69 gate, and not a new shipped .sub. Review changed outer shell overlap/visual outline/flood containment before promotion.
- **D5 pump maintenance on exact canonical R68:** unchanged `4c1fdfb5ac9bb96345f244e816434732e790585f` probe, same native game/DLC; a disposable no-graphics test witness prevented the empty-round shutoff this time. The native mechanic with protective suit and wrench had eight real forced repair orders. Only pumps 2 and 5 met the original time/condition gate (both reached 100%). The other six remained at 25%; for two the mechanic reached the designated hull but could not interact, and for four it did not reach the hull within 14 s. Native round start/end and clean exit passed, but **the D5 repair assertion failed: 2/8**. Serialized D5 has cross-deck hatches in sectors 1/3/5 only; zones 2/4 require side routes. This, and the reached-but-inaccessible cases, are hypotheses to isolate, not an assertion that widening time or changing the fixture would fix the ship.
- **Compound damage on exact R68:** the original long probe reached its true terminal verdict with the same private witness; six crew survived, leak and damage cleared, no room exceeded 10% final water, maximum final water 4.880%, and minimum oxygen 89.069% at the conclusion. Original probe `PASS=true`; normal StartRound/EndRound, exit 0. Native probe findings here do not validate rendering or network clients: the synthetic witness has not been certified for full entity decoding and serves only to keep the private round active.
- The 16-weapon verdict, G6 multi-stop campaign transition, and graphical owner acceptance must be tracked separately. No game front-end action, actual campaign save change, Steam collection action, or workshop publication was performed.

### D5 route split and weapon probe correction

A read-only shortest-path trace of the exact saved WayPoint graph shows several D4→D5 approaches to pump-nearest nodes require large detours (1,196–2,656 pixels in the affected Z2–Z4 routes). There are also underperforming cases with short or successful hull-entry routes, so extra hatches alone do not explain all six faults. The existing probe reuses one mechanic between cases; the next separating test should use a fresh suited mechanic for each target (first a nearby same-hull control, then the original D4 start) and preserve the fixed 14-second result separately from a longer diagnostic. R68 and the R69 shoulder-only candidate were not edited to guess at a D5 fix.

The original 100 ms timer tested an intermittent trigger, not continuous weapon charge. Stock `Turret.Update` consumes and clears the charge request each frame ([official source](https://github.com/FakeFishGames/Barotrauma/blob/master/Barotrauma/BarotraumaShared/SharedSource/Items/Components/Turret.cs)); the old partial run fired three zero-charge guns and failed to build charge on charged guns. The round's synthetic witness also disconnected due to its unsupported event decoding; it is not a usable full game client. The [continuous-tick dedicated probe](./probes/R68_WEAPON16_NATIVE_TICK.lua) exercises the same native turret component on the unmodified ship and credits only a real `LastFiredTime` change. It does not check graphical periscope aim and controls.

### Terminal continuous-frame weapon receipt

Exact canonical R68 on licensed Windows Dedicated Server 1.15.40.0: **all 15 installed weapons fired** under the native trigger held every game update, with a positive `LastFiredTime` change for each, zero native-use exceptions, and clean native StartRound/EndRound and exit 0. They were 2 Thales cannons, 1 swarm launcher, 1 torpedo tube, 4 chainguns, 3 pulse lasers, 1 cutting laser, 2 railguns, and 1 coilgun.

The executed probe blob `fc4aa6337de2ebcb491222879fdfdee5cf3e12f5` still returned raw `PASS=false` (15/16). Its 16th entry was runtime item 567, official `turrethardpoint`, whose exact installed prefab declares zero projectiles and character use disabled. Its native fire time legitimately stays zero; it is an empty upgrade position, not a faulty gun. The superseded sparse-timer attempt cannot attest all weapons. The reproducible probe now asserts exactly 15 fitted weapons and one empty position separately ([classification fix](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/3195df24ec29a43ada268e33a5a8021e05ee9654)); that change is an explicit correction of the acceptance inventory basis, and the raw receipt is not rewritten. No evidence here claims testing a graphical periscope, aim coverage or upgrading the empty mount.
