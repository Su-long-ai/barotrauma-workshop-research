# Hostile Ecology Round 11 — Campaign Lifecycle and Next Binary Bridge

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

## Fake Mission campaign lifecycle A/B

The current PTY campaign A/B has now completed successfully for both:

- BASELINE: Barotraumatic + Kubek
- FAKE_MISSION: Barotraumatic + Kubek + Fake Mission 3844806077

For the Fake Mission profile the gate proved:

- DedicatedServer startup;
- fresh campaign creation;
- initial campaign round start;
- end-of-round transition;
- full server restart;
- campaign save discovery;
- campaign reload;
- resumed round start;
- zero material hard errors attributable to Fake Mission.

This closes the basic save/create/reload compatibility gate. It does **not** yet prove the package's defining value: fake/intrigue mission issuance, exactly-once reward/reputation semantics, or failure/abort behavior.

Disposition therefore advances from startup-only to **CAMPAIGN_LIFECYCLE_PASS / MISSION_SEMANTICS_GATED**.

## MAIN hostile AI stack

The composed patched Enhanced Pirates + Kubek + Adaptive profile has already passed:

- compile/load/startup;
- real `pirate1` mission-mode round;
- narrow ownership patch validation;
- 120-second pressure sampling.

A directed Adaptive Raider mission gate has also been added with test-only instrumentation that requires EP navigation to emit the explicit Adaptive-Raider yield marker. This is the correct next proof for the one remaining navigation-ownership edge case.

## XCOM / VCE

XCOM root source drift is no longer the blocker. Required Vanilla Components Expanded remains blocked in its compiled binary.

The current binary bridge audit confirms the only direct `ItemPrefab.tags` field accesses are inside `VCE_VirtualizedMagazine.VirtualizedTags`, while normal ItemPrefab APIs such as `Prefabs`, `Health`, `ConfigElement`, `VariantOf` and `DamagedByProjectiles` remain callable.

The next binary-bridge step is narrowed to the `VirtualizedTags` class:
1. inspect current `ItemPrefab.tags` field visibility/type and public `Tags` getter;
2. decompile `VirtualizedTags` exactly;
3. replace direct v9 field reads/writes with a 1.15.34.1-compatible bridge rather than shipping an unrelated Immutable 9 runtime;
4. rerun the dependency-complete XCOM isolated profile.

## Next execution

1. Finish exact VCE `VirtualizedTags` bridge surface extraction and implement a fail-closed binary patch experiment.
2. Consume the directed Adaptive Raider ownership result.
3. Add Fake Mission exactly-once mission/reward/reputation lifecycle instrumentation.
4. Consume military-hostile bridge output once its current source-fingerprint mismatch is reconciled; do not duplicate the military route's work.


## Exact VCE bridge surface confirmed

The follow-up API audit on the current 1.15.34.1 dedicated server confirms:

- current `Barotrauma.ItemPrefab.tags` still exists but is **Private**;
- its current field type is `ImmutableHashSet<Identifier>` from `System.Collections.Immutable 8.0.0.0`;
- current `ItemPrefab.get_Tags()` is **Public, Virtual** and returns the same v8 type;
- the old VCE server binary references the private field with an Immutable **9.0.0.0** signature;
- each platform's VCE server DLL has exactly **6 reads + 1 write** of `ItemPrefab.tags`;
- these accesses are confined to `VCE_VirtualizedMagazine.VirtualizedTags`.

The Windows compatibility experiment therefore uses the narrowest bridge:
1. retarget VCE Immutable 9 references to the server's v8;
2. rewrite the six Windows-server field reads to the public `Tags` getter;
3. rewrite the one field write to a tiny injected reflection helper that writes the current private `tags` field;
4. fail closed unless the Windows server binary is exactly 6 reads + 1 write.

The first bridge run correctly discovered three platform server binaries (18 reads + 3 writes total) and failed its aggregate 6+1 assertion. This was a harness-scope issue, not a semantic incompatibility. The next run scopes the field bridge to `bin/Windows/Server` while retaining version-reference normalization across the package.
