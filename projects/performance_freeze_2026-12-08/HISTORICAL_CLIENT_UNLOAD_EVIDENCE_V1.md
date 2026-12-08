# Historical Windows Client Assembly-Unload Evidence V1

Scope: read-only audit of local Barotrauma client ConsoleLogs from 2026-12-07.

This is lifecycle evidence. It does **not** identify the cause of the user's prior complete freeze.

## Repeated host warning

Nine separate client lifecycle events contain:

`The following ContentPackages have not unloaded their assemblies:`

Observed timestamps:
- 18:01:37
- 18:13:28
- 18:27:50
- 19:09:45
- 19:35:50
- 19:46:54
- 22:23:44
- 23:06:17
- 23:10:14

The recurring cluster contains, across essentially every event:
- Enhanced Loading;
- LuaCsForBarotrauma;
- Movable and Sellable Wrecks;
- 显示物品属性-可显示详细信息;
- T.S.M MISSIONS;
- Barotrauma Performance & Anti-Rubberband / Rebound Guard.

Advanced AI / Kubek enters the warning cluster after it is added later in the session history. BuyAllButton appears once.

Some host warning blocks list the same package more than once, so raw name-counts are not interpreted as independent unload failures.

## 23:10 lifecycle context

Immediately before the 23:10 warning:
- Shadow Culling logs `Culling data cleared!`;
- Rebound logs `unloaded; version=0.4.17`;
- WreckRescue disposes;
- Kubek/AI cleanup logs;
- LuaCs transitions running -> unloaded -> no-execution;
- LuaCs reports services reset.

Then the built-in host still reports multiple package assemblies as not unloaded.

Therefore:
- a mod's own `Dispose` / "unloaded" log is not proof that its collectible assembly/load context has actually become collectible;
- the evidence is a shared loader/lifecycle cluster, not an Enhanced-only failure.

## Current mechanism lead: LuaCs AssemblyReferences operation counter

Exact LuaCs 1.0.122 client source was decompiled from the installed package.

`AssemblyLoader.AssemblyReferences` still has the shape:

1. `AreOperationRunning = true`;
2. iterate/yield metadata references;
3. `AreOperationRunning = false` only at normal iterator completion.

There is no source-level try/finally around the whole iterator operation counter.

An iterator consumer that disposes early can therefore skip the final decrement.

The exact 1.0.122 client raw-IL tuple is:
- getter: `7E2C21AE9982AEB8C88F7D9430801F28724476E40E7E85F6A11173E404F1DC40`;
- MoveNext: `67C98E9CE1D4199111F5FDAA6201CBFA6065D24F725300526B0C6CA09892CFD1`;
- IDisposable.Dispose: `B0A9C45FFA317B1F5BAFFEC40D13BE1717EAB46E3CE5BA1672430552F577BC88`.

Rebound 0.4.17 includes audited tuples for LuaCs 1.0.121 but not these 1.0.122 hashes, so its intended `LoadingLifecyclePatch` correctly fails closed on the current build.

This explains why the current Rebound status says:
`reference enumeration lifetime fix not installed: unknown code or competing patch`.

## What is and is not proved

Proved:
- repeated historical assembly-unload warnings exist;
- they are multi-package/shared-lifecycle warnings;
- exact LuaCs 1.0.122 still exposes the iterator counter shape that motivated Rebound's lifetime patch;
- Rebound 0.4.17 does not install that patch because exact fingerprints drifted.

Not yet proved:
- that the AssemblyReferences counter defect caused all nine host warnings;
- that it caused the user's prior complete freeze;
- that updating the fingerprint/fix eliminates the real client unload-warning cluster.

Next proof gate:
- exact 1.0.122 client+server fingerprint whitelist;
- controlled early-dispose reproduction against the exact current loader;
- narrow lifetime hardening;
- real client unload/reload A/B with host assembly-unload warnings counted.

## Separate historical log-noise issue

The old QYZ_MaxFactionReputation Lua implementation produced high-frequency errors on 2026-12-07:
`bad argument #1 to 'next' (table expected, got userdata)`.

This is definite historical logging/performance pollution, but not freeze causality.

The current local script uses `GetEnumerator()`, and the current 2026-12-08 log scan contains no recurrence of the old `next()` error.

## Freeze attribution

The prior complete freeze remains **F0 / UNATTRIBUTED**.
