# Hostile Ecology Round 13 — Cross-Platform Closures and Residual Ownership

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

## Closed evidence carried forward

### XCOM:TFTA isolated route

The isolated XCOM route has now crossed the compatibility boundary on both server platforms used by the route:

- Windows current dedicated server: full workflow PASS after the XCOM source compatibility patch and VCE binary bridge.
- Linux current dedicated server: real `XCOM_ocean_floater` mission command accepted, server started, round started, zero hard errors and zero command errors.
- Linux proof load order: `2559634234 -> 3428506670 -> 3797834409 -> 3561979908 -> 3606054332`.
- VCE bridge remains fail-closed at exactly 6 `ItemPrefab.tags` reads + 1 write on the active server binary.

Disposition stays **OPTIONAL isolated high-intensity route**, not MAIN, because the route is a broad campaign/AI conversion and its Alien Intelligence patch overlaps the same controller domains used elsewhere.

### EuropaWar

The corrected real-mission gate passes `killEWmonster1` beside Barotraumatic + Kubek with startup, round start, zero hard errors and zero command errors.

Disposition advances to **OPTIONAL isolated broad enemy route / real mission proven**. It remains outside MAIN because its broad enemy/event surface duplicates the default ecology role.

### Military x hostile-human bridge

The military route's Windows bridge is green for both:
- `EXPANDED_EP_BRIDGE`
- `EXPANDED_EP_ADAPTIVE_BRIDGE`

Both show:
- server start PASS;
- zero hard errors;
- 18 bridge applications;
- `targets=7/7`;
- `weapons=18`;
- `ammo=36`;
- `blockerSkips=0`;
- `missingPrefabs=none`.

This is retained as a cross-route regression gate rather than duplicated on the hostile branch.

### Evil Fish

The exact `Item::fishscale` collision with Barotraumatic is material. A temporary fail-closed namespace patch rewrites Evil Fish's 15 exact tokens to `evilfish_fishscale`, after which a real `killfish` mission round passes.

Disposition: **OPTIONAL boss module, namespace patch required**. Final remaining gate is actual loot/drop semantics for the renamed scale.

### Fake Mission

Campaign lifecycle remains green through:
create -> initial round -> end -> server restart -> save rediscovery -> reload.

Reward analysis is now stronger:
- `CanGrant` is confirmed to be resource availability, not the exactly-once lock.
- Most `Grant` callers are guarded by durable state such as `RewardClaimed` or prior reward-source records.
- Haven reward flow has explicit outcast consumption/removal state.
- Beacon claim flow persists ownership before reward grant, gates the choice through `pendingState/choiceOffered`, and `ReadChoice` consumes the campaign metadata choice value by resetting it to 0.
- receipt synchronization deduplicates by Sequence, but this is treated only as network/UI protection, not server-side settlement proof.

Disposition advances only to **campaign lifecycle + static reward-guard pass**. A repeated settlement behavior A/B is still preferred before calling the reward path fully exactly-once proven.

## Adaptive Raider ownership residual

The real `ae_raiders_small` round is healthy:
- server started;
- round started;
- no hard errors;
- no command errors;
- 120-second sample completed.

However the Enhanced Pirates test-only navigation instrumentation still does not emit `EP_NAV_BEFORE_YIELD_ADAPTIVE_RAIDER`.

This is not a compatibility failure. The unresolved question is narrower: whether the exact EP `ShipCommandManager.UpdateNavigation` invocation observed during the test is operating on the same submarine object that Adaptive binds into `st.sub` while `st.phase != "none"`.

A dedicated source/state audit now owns this question. Do not rerun the full Fake Mission A/B matrix merely to debug this ownership marker.

## Current frontier

1. Adaptive Raider: bind `st.sub/st.phase` transition timing to the EP navigation callback and prove or revise the ownership shim.
2. Fake Mission: repeated-settlement A/B for one representative reward path, unless durable call-site state makes a runtime duplicate impossible by construction.
3. Evil Fish: namespaced loot/drop semantic proof.
4. XCOM: broader isolated campaign/outpost/multiplayer soak, no longer API compatibility recovery.
5. Military bridge: consume as regression evidence; do not duplicate the military branch's work.


## Recovered behavior-wave subprofile proofs

The aggregate behavior workflow remains red only because the Adaptive Raider ownership marker was intentionally a hard gate. Its independent completed subprofiles are valid evidence and are now retained separately:

- **AVP-Aliens**: `killxenoqueen` real round PASS, explicit `Xenok-seriesqueenchestburster` spawn accepted, 24 pressure samples across ~120 seconds, zero hard errors and zero command errors. Mean sampled CPU 15.7%; max sampled CPU 91.5%; mean RSS ~642.94 MiB; max RSS ~643.86 MiB.
- **高难狩猎**: `killcrawlerswarm10DH` real round PASS, 24 pressure samples, zero hard errors and zero command errors. Mean sampled CPU 14.15%; max sampled CPU 123.5%; mean RSS ~622.22 MiB; max RSS ~622.64 MiB.
- **Enhanced Pirates + Kubek + Adaptive normal pirate path**: `pirate1` real round PASS, 24 pressure samples, zero hard errors and zero command errors. Mean sampled CPU ~12.01%; max sampled CPU 120.7%; mean RSS ~598.14 MiB; max RSS ~598.28 MiB.

These proofs must not be downgraded merely because a later, narrower Adaptive Raider ownership assertion failed inside the same aggregate job.


## Evil Fish namespace semantic closure

The follow-up namespace semantic gate is now green: workflow run `47983755888`.

The fail-closed 15-token rewrite preserves one actual `Items.xml` prefab definition and exactly 12 character loot/drop references, all pointing to `evilfish_fishscale`. Together with the already-green namespaced `killfish` real mission run `47974105186`, the identifier/drop linkage is closed.

The raw package remains incompatible beside Barotraumatic because the original `fishscale` identifier collision is material. The namespace patch is therefore mandatory, not optional.


## XCOM campaign lifecycle closure

Workflow run `47983004546` is green on the isolated Linux XCOM profile.

The gate proves:
- current dependency-correct XCOM closure + source patch + VCE binary bridge materialize cleanly;
- fresh campaign `hostile_xcom_lifecycle` is created;
- initial campaign round starts;
- `end` completes the first round;
- the server is terminated and restarted;
- the campaign save is rediscovered at the multiplayer save path;
- selecting save index 0 reports `Campaign loaded!`;
- the resumed campaign round starts;
- the outpost level identifier and seed remain consistent across reload;
- no hard errors are emitted.

This moves XCOM beyond startup and one-off mission compatibility. Remaining XCOM work is now long campaign evolution, outpost-heavy content, and multiplayer—not API recovery.


## Anomalous Artefacts three-path runtime proof

Workflow run `47983934442` is green beside Barotraumatic + Kubek.

The current server accepts all three selected identifiers and enters a real round without hard or command errors:
- `scp_anomalousartifactruin`;
- `scp_anomalousartifactcave`;
- `scp_killpsimosses`.

The server emits fallback mission-type warnings and adds compatible mission types during these mission-mode probes. Therefore this is recorded as **command-selected real-round compatibility**, not as proof that the exact ruin/cave salvage objective was completed or rewarded. The next gate is objective-level salvage completion plus the previously reported portrait/prefab regression.


## High Difficulty Hunting reward definition

Static mission audit run `47984565173` extracts the current `killcrawlerswarm10DH` definition:

- reward: **4000 mk**;
- reputation: **location +2**, **clowns +3**;
- targets: 7–10 `Crawler_largeSubspecies` plus 3–5 `Crawlerbroodmother_mSubspecies`;
- success message: `藻类爬行者群已被清除`;
- player-facing completion message says to return to station for the reward.

This complements the already-green real-round + ~120-second pressure proof. It does **not** yet prove that killing the targets on 1.15.34.1 produces exactly the declared bank/reputation settlement; that remains the next behavior gate.


## AVP-Predators behavior closure

Dedicated workflow run `47984221399` is green beside Barotraumatic + Kubek:

- `killpredhuntingparty1`: real round PASS, 24 pressure samples over ~120 seconds, zero hard/command errors, mean CPU ~12.05%, max sampled CPU 112.7%, mean RSS ~598.71 MiB;
- `killpredhuntingparty2`: real round PASS, zero hard/command errors;
- `predpirate1`: hostile Predator-sub mission real round PASS, zero hard/command errors.

Together with the already-proven AVP-Aliens queen/spawn pressure path, the AVP theme is now behavior-proven on both major halves. Remaining risk is aggregate campaign density and save evolution, not basic compatibility.
