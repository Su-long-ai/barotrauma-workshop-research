# Hostile Ecology Round 04 — Windows Wave 1

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

## AVP-Aliens additive profile

Roots:
- Barotraumatic 2518816103
- Kubek 3822006749
- AVP-Aliens 2510534927
- AVP-Aliens CN patch 3659141035

Result:
- dependency closure downloaded successfully;
- profile materialized successfully;
- Windows DedicatedServer reached `Server started`;
- no material compile/package/MoonSharp/duplicate-identifier error was detected;
- no round signal was observed because the first Windows harness used redirected stdin, which does not reliably drive the Barotrauma interactive console.

Interpretation: **Windows compile/load/startup PASS; round behavior still gated.**

Combined with zero exact Barotraumatic top-level definition collisions and zero AVP code patch surface, this materially strengthens AVP-Aliens as the preferred additive monster/theme layer.

## Original pirate/faction fallback — 3006663408

Roots:
- Barotraumatic
- Kubek
- original pirate/faction suppression expansion 3006663408

Result:
- dependency closure and profile materialization PASS;
- Windows DedicatedServer reached `Server started`;
- zero material hard errors;
- same redirected-stdin harness did not prove round start.

Interpretation: **Windows compile/load/startup PASS; round/mission behavior gated.**

This makes the original route a real fallback, not merely a static-paper fallback, while Enhanced Pirates compatibility work continues.

## XCOM isolated profile

Roots:
- XCOM:TFTA 3428506670
- XCOM Alien Intelligence Patch 3797834409
- Affliction Resistance Rework(Cs) 3561979908
- Vanilla_Components_Expanded 3606054332
- recursively discovered LuaCs dependencies 2559634234 and 3693624471

The server process reached startup, but the profile has material current-version failures:

1. Vanilla_Components_Expanded server plugin:
   - missing `System.Collections.Immutable, Version=9.0.0.0`.

2. XCOM root C#:
   - `CosmeticProstheticPrototype.cs`: `Inventory.IsLimbIntactForSlot` no longer exists.
   - same file: `IEnumerable<InvSlotType>.Any` does not resolve in the current compilation context.

Interpretation: **XCOM is currently PATCH_REQUIRED even in isolation.** This is independent of its separate Kubek AI method collisions. Do not spend coexistence effort until the isolated dependency/API failures are repaired.

## Test-harness correction

Windows CI is now treated as a compile/load/startup gate. Round-start remains a distinct gate and will be proven only with a harness that can reliably drive the dedicated-server console. A missing round signal alone is no longer counted as a mod failure on Windows.

## Next work

1. Identify current Barotrauma replacement semantics for `Inventory.IsLimbIntactForSlot` and audit the XCOM call site.
2. Audit Vanilla_Components_Expanded packaging and whether the missing .NET 9 immutable assembly is an author package defect, a loader/runtime mismatch, or safely replaceable dependency.
3. Finish patched Enhanced Pirates Windows compile/load gate.
4. Consume shared-hook semantic audit for EP/Kubek/Adaptive.
5. Move AVP-Aliens to mission/spawn/pressure behavior tests after its startup gate.
