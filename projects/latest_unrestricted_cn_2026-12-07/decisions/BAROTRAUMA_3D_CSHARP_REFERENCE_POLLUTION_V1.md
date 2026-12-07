# Barotrauma 3D C# reference-pollution decision — V1

Status: **RESOLVED / FULL 17-ITEM ROUTE ACCEPTED WITH REPRODUCIBLE PATCH**

Date: 2026-12-07.

## Observation

Barotrauma 3D 0.1.5 is functionally capable on Barotrauma 1.15.34.1:
- plugin initializes;
- first-person and third-person 3D render;
- movement and mouse look work;
- accepted campaign save loads;
- Chinese settings patch works after correcting the root/patch order.

However the complete BAROTRAUMA_3D V4 route cannot yet be accepted.

The final authoritative-profile client log `DebugConsoleLog_Client_12072026_1341.txt` contains reference-pollution failures after LuaCs enters its CSharp running state. The duplicate type is:

`IgnoresAccessChecksToAttribute`

reported as existing in both:
- `Barotrauma3D.Workshop, Version=0.1.5.0`;
- `MonoMod.Utils, Version=25.0.11.0`.

## Impact

Observed material failures:
- post-smoke collector `pass=false`;
- `materialErrorCount=50`;
- 20 `CS0433` diagnostics referencing `Barotrauma3D.Workshop`.

Packages whose `InternalsAwareAssembly` compilation failed in the observed run:
1. Enhanced Loading;
2. 显示物品属性-可显示详细信息;
3. Movable and Sellable Wrecks;
4. Barotrauma Performance & Anti-Rubberband / Rebound Guard;
5. T.S.M MISSIONS-问君此去几时还.

This is materially similar to the earlier IQI reference-pollution class: a preloaded assembly contributes a duplicate internal-access attribute to later LuaCs compilation references.

## Current release rule

Do **not** mark BAROTRAUMA_3D V4 PASS while this remains.

Do not discard Barotrauma 3D merely because one combined profile ordering fails. Preserve the route and evaluate mitigations in this order:
1. move Barotrauma 3D after all other C# content packages while preserving its Chinese patch immediately after the root;
2. test placement after LuaCs;
3. if ordering cannot prevent pollution, create the highest-value isolated 3D route by removing only packages whose runtime C# compilation conflicts;
4. consider a local binary/source repair only if it can be built and audited reproducibly.

## Separate localization fix

The original V4 profile also had the 3D Chinese patch before the root. Live A/B proved that root-before-patch is required for the actual Mod Settings UI to remain Chinese. The authoritative profile has already been corrected for that independent issue.

## Proven mitigation — 2026-12-07 13:47 +08:00

A/B-1 moved the Barotrauma 3D root and Chinese patch to the latest safe position in the regular-package sequence:

1. all baseline content and runtime-compiled C# packages;
2. T.S.M;
3. Barotrauma 3D root 3847199015;
4. Barotrauma 3D Chinese patch 3850639038;
5. LuaCsForBarotrauma 2559634234.

No package was removed.

The resulting independent startup log `DebugConsoleLog_Client_12072026_1347.txt` reported:
- 0 Package Error;
- 0 assembly-compilation failure;
- 0 CS0433;
- 0 unhandled exception;
- 0 fatal error.

This proves the pollution is **order-sensitive** in the active client pipeline. The release profile should keep Barotrauma 3D as late as possible, immediately before LuaCs, with the Chinese patch immediately after the 3D root.

Formal acceptance remains pending one final end-to-end client run from the corrected authoritative profile.

## A/B-1 full-load correction — 13:53 +08:00

The apparent success at main-menu startup was not sufficient. On the subsequent full save-load run, LuaCs entered its running state and `DebugConsoleLog_Client_12072026_1353.txt` reproduced the same Barotrauma3D.Workshop vs MonoMod.Utils `CS0433` failures. Therefore placing the 3D root/patch immediately before LuaCs does **not** solve the pollution for real gameplay.

Release rule remains BLOCKING. Proceed to A/B-2: place root/patch after LuaCs.

## Main-menu-only mitigation invalidated — 2026-12-07 13:53 +08:00

The “3D immediately before LuaCs” order appeared clean only because that test stopped at the main menu. A subsequent full authoritative run loaded a campaign save, entered LuaCs gameplay CSharp running state, and reproduced the same 5 package failures / 20 CS0433 diagnostics.

Release rule tightened:
- a Barotrauma 3D order is not accepted merely because startup/main menu is clean;
- acceptance requires a loaded playable round after `LuaCs running state entered`, followed by a clean material-error audit.

Next experiment places LuaCs **before** Barotrauma 3D root/patch so runtime compilation can occur before the 3D assembly enters the reference set.

## A/B-2 result — LuaCs-first also fails

A clean run with LuaCs before Barotrauma 3D loaded a real campaign round and produced `DebugConsoleLog_Client_12072026_1357.txt`. It reproduces exactly 5 package compilation failures / 20 CS0433 diagnostics.

Therefore moving Barotrauma 3D before or after LuaCs is insufficient. The precompiled Barotrauma3D assembly is still present in the runtime compiler reference set once gameplay begins.

Next policy:
- preserve Barotrauma 3D as an isolated route;
- remove only the five empirically conflicting runtime-C# packages for A/B-3;
- retain all non-conflicting high-value content;
- only pursue binary/source repair if the isolated route is insufficient in value.

## A/B-2 result — 13:57 +08:00

Placing the Barotrauma 3D root/patch after LuaCs also fails. The client can eventually reach the accepted save and render first-person 3D, but `DebugConsoleLog_Client_12072026_1357.txt` still shows the same CS0433 reference pollution when LuaCs compiles the five InternalsAwareAssembly packages. Therefore package order is not a sufficient isolation mechanism.

A reproducible Mono.Cecil repair is now the preferred high-value mitigation before dropping those five packages. Static prototype result: the local Barotrauma3D duplicate type can be removed while retargeting its sole assembly-level attribute to the public MonoMod.Utils 25.0.11 implementation.

## A/B-3 result — isolated route removes the blocker

Removing only the five empirically failing runtime-CSharp packages eliminates the reference-pollution failure while retaining the rest of the rich 3D route.

Independent loaded-round log: `DebugConsoleLog_Client_12072026_1400.txt`.

After `LuaCs running state entered`:
- 0 Package Error;
- 0 assembly-compilation failure;
- 0 CS0433;
- 0 other C# error;
- 0 unhandled exception;
- 0 fatal error.

The authoritative BAROTRAUMA_3D V4 route is therefore changed from 17 Workshop items to **12 Workshop items + 2 Local support packages**.

Removed conflict set:
- Enhanced Loading;
- item-details display mod;
- Movable and Sellable Wrecks;
- Rebound Guard;
- T.S.M.

This is an isolation decision, not a global rejection of those mods: they remain in NEUTRAL/other profiles and in the curated collection. The 3D route keeps high-value non-conflicting world, weapon, ruin, beacon, performance/visual and QOL content.

Formal PASS still requires a fresh campaign created under this isolated profile so no T.S.M save residue contaminates the smoke.


## Final resolution — 14:08 +08:00

The preferred solution is no longer package removal.

A reproducible Mono.Cecil repair preserves the full 17-Workshop route:
- exact original Barotrauma3D.Workshop.dll SHA256 is required;
- the original DLL is backed up;
- the sole assembly-level `IgnoresAccessChecksToAttribute("Barotrauma")` is retargeted to the public MonoMod.Utils 25.0.11 implementation;
- the duplicate embedded Barotrauma3D type is removed;
- output structure and SHA256 are verified.

Accepted patched SHA256:
`6923E111B2CDB7123736DECE6ADE3D82B0E183619C8764A49C011E6B1CA3468C`.

Full gameplay validation after the repair:
- LuaCs gameplay running state reached;
- all five previously failing runtime-CSharp packages remained enabled;
- latest complete log has 0 Package Error, 0 compilation failure, 0 CS0433, 0 unhandled/fatal errors;
- F8 first-person 3D, movement and F7 third-person 3D all worked;
- client exited gracefully;
- tight smoke collector returned `materialErrorCount=0, pass=true`.

The 12-item isolation result remains valuable as a fallback, but is not the preferred route because it unnecessarily drops five high-value packages once the deterministic repair is available.
