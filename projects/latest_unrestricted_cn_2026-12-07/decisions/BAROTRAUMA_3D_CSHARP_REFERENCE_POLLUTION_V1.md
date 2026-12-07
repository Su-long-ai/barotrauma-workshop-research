# Barotrauma 3D C# reference-pollution decision — V1

Status: **OPEN / BLOCKING FORMAL CLIENT ACCEPTANCE**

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
