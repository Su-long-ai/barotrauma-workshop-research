# Hostile Ecology Round 05 — Patched Pirates Windows Gate

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

The first Windows gate still used the obsolete requirement that redirected stdin must produce a round-start signal. That requirement is now separated from compile/load/startup.

Despite the old job conclusion, both profiles reached the material loadability threshold:

## EP_PATCHED
- roots: Barotraumatic + Kubek + patched Enhanced Pirates;
- compatibility recipe applied successfully;
- server_started: true;
- hard_errors: [];
- no Enhanced Pirates C# compilation failure.

## EP_PATCHED_ADAPTIVE
- roots: Barotraumatic + Kubek + patched Enhanced Pirates + Adaptive Europa;
- compatibility recipe applied successfully;
- server_started: true;
- hard_errors: [];
- no package/compiler/MoonSharp hard error.

Therefore:
- patched Enhanced Pirates is no longer blocked on Windows loadability;
- patched Enhanced Pirates + Adaptive is also loadable as a stack;
- neither result proves AI semantics.

The remaining high-value gates are behavioral:
1. EP and Kubek both intercept AI item loading; verify batteries/oxygen/ammo are selected and loaded without starvation or objective loops.
2. EP TurretGuard observes Turret.CrewAIOperate in an After hook and explicitly does not overwrite vanilla return behavior; Kubek also instruments turret operation, so verify gunner assignment/top-up rather than assuming a registration collision.
3. EP registers ShipCommandManager.UpdateNavigation Before + After; Adaptive registers its own After navigation logic. This is the highest-risk silent conflict: both can load while the final navigation state/steering is wrong.

Promotion target remains MAIN, but only after these behavior gates.
