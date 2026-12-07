# Cloud integration status — 2026-12-08

Target: Barotrauma 1.15.34.1, Simplified-Chinese-first curated collection.

## Integration baseline
- Base branch: latest-unrestricted-cn-2026-12-07
- Integration branch: integration/cloud-continuation-2026-12-08
- Do not merge main wholesale: main and latest-unrestricted-cn-2026-12-07 are diverged.
- Existing accepted core remains NEUTRAL / BETTER_HEALTH_UI / BAROTRAUMA_3D until superseded by stronger evidence.

## Active lanes
- agent/world-exploration-ecosystem-20261208 — active; first cloud static workflow and candidate set landed.
- agent/military-industrial-2026-12-08 — branch exists; awaiting first evidence commit.
- fleet/super-submarines-2026-12-08 — branch exists; awaiting first evidence commit.
- localization/closure-2026-12-08 — branch exists; awaiting first evidence commit.
- enemy ecosystem / QOL / performance / global adversarial lanes — integrate when their branches appear.

## Global policy
- Route outputs converge to MAIN / OPTIONAL / EXPERIMENTAL / HOLD / REJECT.
- Judge total collection value, not isolated regressions.
- Prefer actual package files, XML/Lua/C# definitions and runtime evidence over Workshop description claims.
- Do not re-run broad discovery unless a lane identifies a concrete coverage gap.
- Cloud work should reduce the final local-machine phase to client visuals, subjective FPS/freeze validation, Steam cache behavior and actual submarine driving.

## Final profiles
- CORE: stable Chinese long-campaign baseline.
- FULL: CORE plus accepted high-value content.
- COMBAT: stronger player military ecosystem plus stronger enemies.
- FLEET: player submarine fleet layer.
- EXPERIMENTAL: high-value but save/performance/compat-risk routes.

## Current integration gate
1. Collect lane evidence.
2. Run static/definition/dependency/runtime-server checks.
3. Promote only evidence-backed candidates.
4. Build cross-lane profiles.
5. Reserve true client-only gates for the final local pass.
