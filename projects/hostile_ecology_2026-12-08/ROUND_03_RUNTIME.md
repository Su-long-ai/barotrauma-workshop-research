# Hostile Ecology Round 03 — Runtime Gate Update

Date: 2026-12-08
Target: Barotrauma 1.15.34.1
Baseline: Barotraumatic + Kubek Advanced AI

## Cross-route runtime evidence consumed

This round consumes the newest global compatibility and integration evidence rather than duplicating those probes.

### Baseline

The composed COMBAT baseline starts successfully on Windows dedicated server.

### Adaptive Europa — 3810623890

The composed COMBAT + Adaptive profile also starts successfully on Windows dedicated server without material compile/package errors.

A separate Linux A/B used the same COMBAT profile, spawned 30 Crawlers, and sampled the server for 60 seconds:

- COMBAT CPU mean: 18.58%
- COMBAT CPU p95: 19.99%
- COMBAT + Adaptive CPU mean: 25.06%
- COMBAT + Adaptive CPU p95: 27.99%
- mean CPU ratio: 1.349
- p95 CPU ratio: 1.400

This is a real performance cost, but not a reason to discard the candidate: Adaptive Europa supplies campaign-persistent tactical adaptation that is not duplicated by Barotraumatic or Kubek. It remains a MAIN candidate behind a performance/soak gate.

Required next proof: longer mixed-hostile soak, including modded monsters and hostile humans, and no pathological growth across round transitions.

### Enhanced Pirates and Faction Bounty - Reconstructed — 3790825866

The raw current Workshop package starts the server process but fails its C# assembly gate on Barotrauma 1.15.34.1.

Confirmed compiler errors:

- CSharp/Server/PirateAiCore.cs: SubmarineInfo.IsEnemySubmarine no longer exists.
- CSharp/Server/TurretPatches.cs: Turret.ActiveUser no longer exists.

Therefore the raw Workshop package is not eligible for MAIN activation.

The global compatibility route has already built a fail-closed temporary compatibility recipe rather than committing third-party package contents. Its current intended migrations are:

1. IsEnemySubmarine -> SubmarineInfo.Type == SubmarineType.AIControlled.
2. Turret.ActiveUser -> Turret.User.
3. Remove the obsolete PirateMission.InitPirates hook.
4. Retarget remaining PirateMission CLR references to SubmarineEncounterMission.

The compatibility probe is responsible for proving compile + real round start before this route accepts the patched variant. Even after compile/runtime repair, Kubek shared-method behavior and Adaptive navigation patch order remain separate gates.

## Decision update

- Barotraumatic: MAIN baseline.
- Kubek: MAIN baseline.
- Adaptive Europa: MAIN candidate, GATED_PERFORMANCE.
- Enhanced Pirates raw Workshop package: BLOCKED_RAW_API; retain MAIN intent only through a proven compatibility patch.
- Original pirate/faction suppression 3006663408 remains the lower-coupling fallback if the reconstructed route cannot be repaired safely.
- AVP-Aliens remains the highest-confidence additive monster/theme runtime candidate because its current package is pure content with no Lua/C# patch surface.
- XCOM remains isolated; its exact Kubek AI method collisions make it unsuitable for default stacking without an explicit coexistence patch.

## Next execution order

1. Consume the Enhanced Pirates compatibility-probe result and either promote the patched route or demote it.
2. Run AVP-Aliens additive round-start/spawn-pressure smoke against the Barotraumatic + Kubek baseline.
3. Run XCOM in a dependency-complete isolated profile, including its Alien Intelligence patch and framework dependencies.
4. Run longer Adaptive mixed-hostile soak.
5. Only after those gates, test Enhanced Pirates + Adaptive together; their shared ShipCommandManager.UpdateNavigation target makes this a distinct test, not an inference from pairwise startup.
