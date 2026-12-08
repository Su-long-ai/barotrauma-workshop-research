# Hostile Ecology Round 12 — Runtime Closures and Cross-System Bridge

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

## Closed in this round

### EuropaWar — real mission route

The corrected EuropaWar behavior gate now passes a real `killEWmonster1` mission round with:

- Barotraumatic + Kubek + EuropaWar;
- server startup PASS;
- round start PASS;
- zero hard errors;
- zero command errors.

The prior red run was a harness false negative: vanilla mission-type fallback warnings were incorrectly classified as command errors.

EuropaWar therefore moves from unproven HOLD to an **isolated broad OPTIONAL route with real-mission evidence**. It is still not a MAIN candidate because its >40-enemy/event surface overlaps the default Barotraumatic ecology too broadly.

### Evil Fish That Kills You — material collision repaired

The exact `fishscale` collision is not cosmetic:

- Barotraumatic `fishscale`: ordinary Fish Scale, 175 mk, small item, calcium/iron deconstruction.
- Evil Fish `fishscale`: Evil Fish Scales, 15000 mk, medium item, Lidensium/carbon deconstruction.

A load-order choice would silently destroy one definition. A fail-closed compatibility patch now rewrites all 15 exact Evil Fish `fishscale` tokens to `evilfish_fishscale` in a temporary package copy and verifies no old token remains.

With Barotraumatic + Kubek + namespaced Evil Fish, a real `killfish` mission round passes with no hard or command errors.

Disposition: **OPTIONAL boss module, namespace patch required**. Loot/drop validation remains the final narrow gate.

### Military × hostile-human bridge

The military route's Windows bridge is now fully green in both profiles:

- `EXPANDED_EP_BRIDGE`
- `EXPANDED_EP_ADAPTIVE_BRIDGE`

For both profiles:

- server_started = true;
- hard_error_count = 0;
- applied_count = 18;
- hostile military bridge summary reports `targets=7/7 itemsets=18 weapons=18 ammo=36 blockerSkips=0 missingPrefabs=none`.

This is the first runtime proof that the strengthened player military ecosystem can be propagated into the Enhanced Pirates hostile-human layer without breaking startup, and that the bridge still loads when Adaptive Europa is present.

## XCOM / VCE progress

The VCE private-field compatibility bridge is proven to apply:

- current `ItemPrefab.tags` is private Immutable v8;
- current public virtual `Tags` getter returns the same v8 type;
- Windows VCE server binary has exactly 6 reads + 1 write of the old direct field;
- the compatibility patch rewrites those 6 reads to the getter and the 1 write to a tiny reflection helper;
- VCE itself has zero remaining Immutable 9 AssemblyRefs after the bridge.

The next runtime failure exposed a dependency-resolution bug in our probe rather than another VCE API break: XCOM declares one Lua dependency with two alternative Workshop IDs, `2559634234,3693624471`, but the probe installed both. The closure resolver has now been corrected so multiple IDs inside one Dependency node are alternatives and only one is selected.

Current executable gate: dependency-corrected XCOM profile must start a real `XCOM_ocean_floater` mission round.

## Adaptive Raider navigation ownership

The current Adaptive package really exports:

- `AdaptiveEuropaRaiders=R`;
- `R.Owns(s) = st.sub ~= nil and s == st.sub and st.phase ~= "none"`;
- its own `ShipCommandManager.UpdateNavigation` patch.

The directed `ae_raiders_small` round itself is healthy: real round start, 120-second sampling, no hard errors. The remaining failure is only that the EP test marker proving the `Owns(sub)` yield branch was taken did not appear.

Therefore the stack is operational but ownership proof is incomplete. The next audit is restricted to `ae_raiders.lua` state binding to identify exactly when `st.sub/st.phase` are set and then instrument the EP hook at the correct point.

## Fake Mission

Basic campaign lifecycle is already proven through create -> round -> end -> server restart -> save rediscovery -> reload -> resumed round.

Reward-source auditing found:

- receipt synchronization deduplicates by monotonic Sequence;
- `CanGrant` is a resource-availability gate, not an exactly-once lock;
- several concrete reward callers set `plan.RewardClaimed=true` before Grant;
- other reward paths guard by durable reward-source records such as `plan.Rewards.Any(r => r.Source == ...)`.

The audit now persists all Grant callsites plus the subset without a nearby `RewardClaimed` marker. Exactly-once will only be promoted after those residual callsites are shown to have an equivalent durable state guard or an explicit repeated-settlement A/B passes.

## Current frontier

1. XCOM: dependency-corrected real `XCOM_ocean_floater` mission.
2. Adaptive Raider: prove EP yield on the actual Adaptive-owned submarine, not merely route startup.
3. Fake Mission: close residual reward callsites / repeated settlement.
4. Evil Fish: verify namespaced boss loot/reward drop.
5. Military bridge: retain the now-green EP and EP+Adaptive profiles as cross-route regression gates.
