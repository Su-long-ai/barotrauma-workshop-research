# BAROTRAUMA_3D V4 client acceptance

**Result: PASS**

Environment: Barotrauma 1.15.34.1, Windows client, Simplified Chinese.

The full **17-Workshop + 2-Local** BAROTRAUMA_3D V4 route is accepted with a reproducible, hash-gated local assembly repair.

## Why a repair is required

Barotrauma 3D 0.1.5 embeds its own `System.Runtime.CompilerServices.IgnoresAccessChecksToAttribute`. MonoMod.Utils 25.0.11 exposes the same public type, so LuaCs later sees two definitions and the unmodified full route produces CS0433 failures in five runtime-CSharp packages.

Pure package-order A/B did not solve the problem after a real campaign load.

The accepted repair:
- verifies the exact Barotrauma 3D 0.1.5 source DLL SHA256;
- backs up the original DLL;
- uses the game's Mono.Cecil.dll;
- retargets Barotrauma3D's sole assembly-level `IgnoresAccessChecksToAttribute("Barotrauma")` to the public MonoMod.Utils implementation;
- removes Barotrauma3D's duplicate embedded type;
- validates the resulting assembly;
- is idempotent.

Original SHA256:
`14BD63D7B5918A1E51103B8AD4CC42BBDA9E90C94CD39E1D23B78E2CB1039AD4`

Accepted patched SHA256:
`6923E111B2CDB7123736DECE6ADE3D82B0E183619C8764A49C011E6B1CA3468C`

Script:
`scripts/patch_barotrauma3d_ignores_access_checks_windows.ps1`

The normal profile activator now invokes this repair automatically for BAROTRAUMA_3D. The first patched launch can show Barotrauma's normal custom-code trust prompt because the Workshop DLL hash differs from Steam's original.

## End-to-end result

Validated on the full route:
- main menu reached;
- accepted campaign save loaded into a playable round;
- LuaCs entered gameplay CSharp running state;
- Enhanced Loading, item-details, Movable and Sellable Wrecks, Rebound Guard and T.S.M no longer produce the previous CS0433 compilation failures;
- F8 entered real first-person 3D;
- movement worked in the live 3D scene;
- F7 entered third-person 3D;
- root-before-Chinese-patch order preserves Chinese Barotrauma 3D settings;
- client exited gracefully.

Latest complete log:
`DebugConsoleLog_Client_12072026_1408.txt`

Material-error scan: **0**.

Tight post-smoke collector:
- `materialErrorCount=0`
- `pass=true`

The prior 12-Workshop isolated route remains preserved as:
`profiles/QYZ_TEST_BAROTRAUMA_3D_ISOLATED_FALLBACK_V4.xml`

This fallback is no longer the preferred route because the reproducible repair preserves all five high-value runtime-CSharp packages while remaining clean in the accepted full-load smoke.
