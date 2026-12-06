# Improved Quick Interactions current C# compatibility decision

Target:
- Barotrauma 1.15.34.1
- current LuaCsForBarotrauma / MonoMod.Utils 25.0.11
- Improved Quick Interactions Workshop ID 3702794488

## Reproduction

Strict Windows dedicated-server isolation produced the following chain:

- IQI only + LuaCs: **PASS**.
- Movable and Sellable Wrecks only + LuaCs: **PASS**.
- Enhanced Loading -> Movable: **PASS**.
- IQI -> Movable: **FAIL**, reproducible:
  - `Package Error: Movable and Sellable Wrecks: Compilation failed for assembly InternalsAwareAssembly`
  - `CS0433: IgnoresAccessChecksToAttribute exists in both InternalsAwareAssembly and MonoMod.Utils 25.0.11`.
- Full Neutral V3: **FAIL** with the same ambiguity propagating into later Rebound Guard and T.S.M C# compilation.
- Full Neutral with Rebound removed: still FAIL.
- Full Neutral with T.S.M removed: still FAIL.
- Full Neutral with **IQI removed**: **PASS, 0 material errors**.

## Source-level cause

The current IQI Workshop source includes its own public/internal compatibility implementation under the namespace:
`System.Runtime.CompilerServices.IgnoresAccessChecksToAttribute`.

Its own source comments explain the relevant LuaCs behavior: compiled mod assemblies are referenced by later C# compilations, and duplicate public copies of this attribute can make later references ambiguous.

The current MonoMod.Utils already exposes the same type. Once IQI's compiled `InternalsAwareAssembly` is in the reference set, later C# mods that rely on the current MonoMod.Utils type can hit CS0433.

Rebound Guard and T.S.M current sources no longer carry their own duplicate class; both use the runtime/MonoMod-provided type. Rebound-only and T.S.M-only strict probes pass.

## Decision

- Keep IQI in the curated Steam subscription collection for visibility and future re-evaluation.
- Change activation from `DEFAULT_TEST` to **`OPTIONAL_CSHARP_HOLD`**.
- Remove IQI from **every active V4 profile**.
- Do not ship a local code fork in the one-day release merely to delete/rename this compatibility shim.
- Reconsider IQI when upstream removes the duplicate type or LuaCs/MonoMod changes the reference behavior.
- The first V4 client smoke should not enable IQI.

This preserves the higher-value Movable Wrecks / Rebound / T.S.M stack without carrying a known compiler-poisoning package in the active profiles.
