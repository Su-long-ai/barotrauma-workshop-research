# Rebound Guard Windows Client Evidence V1

Target: Barotrauma 1.15.34.1, Rebound Guard 0.4.17.

Source class: real Windows client diagnostic report captured on 2026-12-07 from the user's installed game. Local filesystem paths and host-identifying details are intentionally omitted from this repository summary.

## Environment identity

Observed report identity:
- Rebound Guard 0.4.17;
- build `v115-measured-defaults-20261207`;
- Barotrauma 1.15.34.1;
- .NET runtime 8.0.0;
- client role;
- optimized/default profile;
- client correction patch reported installed/true;
- experimental correction setting reported true.

The report also records method IL fingerprints for the client GameScreen/physics/status-effect/item surfaces used by its safety checks.

## Installed client paths

The report explicitly records successful installation/activation of:
- limb wearable lazy-view pooling;
- FPS trade-off hook set (at the captured settings, projectile trails remained shown and projectile light shadows remained on);
- render-allocation fixes for ragdoll joints and limb tint parameters;
- container no-op nearby-search guard;
- native constraint-preparation parallel path;
- nearby item identifier/tag index;
- collider double-update fix;
- active-body index;
- allocation-free Powered.Voltage path;
- campaign upgrade-sanity fast path;
- cleanable-item index;
- auto-item-placer classification fast path;
- unread physics joint timer skip;
- network enum-range cache;
- AI target-priority fast path;
- property-change-list cache;
- status window;
- ordered parallel velocity solver.

## Explicit fallback / non-install states

The same report explicitly records:

1. Lua bridge optimization not installed — unsupported factory or competing patch;
2. reference-enumeration lifetime fix not installed — unknown code or competing patch;
3. Lua event fast paths not installed — current LuaCs fingerprint unaudited;
4. line-of-sight vertex render-allocation optimization skipped because another patch owns that surface.

Additionally:
- the old exit-lifetime fix is reported disabled/not needed on the 1.15 plugin build;
- body-maintenance optimization is reported retired because vanilla 1.15.34.1 already iterates ActiveBodyList.

These are not client load failures. They are explicit guarded fallback/retirement states.

## What this closes

This is stronger than package-load evidence: it proves the current 0.4.17 client can install a broad set of its protected optimizations against the real Windows 1.15.34.1 client binary, including the local-character correction patch.

It also proves at least one render optimization is intentionally suppressed by a foreign patch on the captured client profile, so client performance comparisons must record active-feature state rather than assuming every advertised Rebound optimization is enabled.

## Still open

This report does **not** clear:
- multiplayer correction quality under latency/jitter;
- input backlog behavior;
- entity-event/network queue behavior with real remote peers;
- client frame-time benefit;
- interaction with Shadow Culling under identical A/B/A scenes;
- repeated client round/menu unload with all final profile members active.

Those remain runtime behavior/efficacy gates, not installation gates.

The previous complete freeze remains F0 / UNATTRIBUTED.
