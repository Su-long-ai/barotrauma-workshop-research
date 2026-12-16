# QBA 1.9.6.2 + IO Storage virtual cache acceptance — 2026-12-15

## Verdict

PASS for the current Quick Buy + virtual-inventory integration on Barotrauma Dedicated Server 1.15.38.1.

The validated implementation keeps physical entity pressure separate from logical inventory, counts player-craft IO Storage virtual stock in QBA planning, excludes off-sub sources, prevents loaded/carried/loader-contained virtual ammo from pretending to be public reserve, bounds virtual durable coverage to actual demand, and preserves logical stock across AI materialization, restart, and campaign save/reload.

## Dedicated-server evidence

- QBA latest shared-policy/server-probe acceptance: run 49377780205 — PASS — head `bd3b8c92`
- Full 9-case virtual-cache matrix: run 49376458579 — PASS — head `5f9745e6`
  - 50k / 200k / 300k / 500k logical stock
  - 4 / 6 / 8 / 12 bots
  - direct-prefetch and manager-bump/hybrid paths
  - two server starts per case with restart determinism
- 500k focused direct+bump diagnostic: run 49375295641 — PASS
- 300k / 12-bot / 5-minute cache resource soak: run 49376683259 — PASS
- Real campaign SaveAndQuit + two reloads: run 49376742246 — PASS
- Five cold lifecycle cycles: run 49377102645 — PASS
- Five-minute QBA server soak: run 49377113243 — PASS
- Current full-combination load shape: run 49377122849 — PASS
- Current source-equivalent load shape: run 49377131146 — PASS
- Current full core: run 49377142225 — PASS
- Current full public collection: run 49377154187 — PASS
- R20 real-round lifecycle, 4 cycles × 20 s: run 49377165230 — PASS

## Stress/resource observations

Cache resource soak (300k logical units, 12 bots, direct path):
- 31 samples over 300 s
- steady RSS: 481800–484980 KiB
- steady RSS growth: 3180 KiB
- threads: 21–22
- CPU median: 12.3%
- conservation / lease restore / AI demand bridge / QBA scope / multi-SKU: PASS

QBA server extended soak:
- 31 samples over 300 s
- steady RSS: 327656–327672 KiB
- steady RSS growth: 12 KiB
- threads: 21–22
- CPU median: 7.1%

R20 real-round lifecycle:
- 4/4 cycles completed
- 3379 prefabs each round
- stable classification digest:
  `59D0EBC04A3FBB4EF7502816433B55EC160DEDB6BFB6923BED93D43977B4410E`
- EA .45 / revolver / harpoon / MG turret loader scenarios: PASS
- loaded, spent, deconstruction and inactive-swap ammo exclusions: PASS
- compatibility and semantic-safety matrices: zero violations

## Bugs found and fixed in this hardening pass

1. Old R20 workflows hard-coded obsolete package counts and failed before server startup. Gates now bind to the authoritative current manifest.
2. Cache/probe JSON snapshots could be killed between truncate and rewrite, leaving zero-byte evidence. Writes are now atomic.
3. Large manager graphs needed adaptive refill/prefetch timing; AI rescans now wait for physically visible refill.
4. QBA previously counted only physical Items and could repurchase stock already virtualized by IO Storage. QBA now reads virtual stock without inflating physical entity headroom.
5. A 500-manager fixture exposed two loose owners with no Submarine/Hull/ParentInventory scope. Global IO conservation still counts them, while QBA/AI correctly exclude them from player-craft inventory.
6. Virtual durable stock now contributes only bounded protected coverage and can never become a native sell target.
7. Virtual ammo now contributes condition-weighted public reserve only when its owner chain is public storage; loader/turret/ammo-aggregate/character-carried/deconstruction chains are excluded.
8. Extreme logical/family counts now saturate at `int.MaxValue` instead of risking numeric overflow.

## Product activation / Windows closure

- Public IO Storage `3646358075` plus local `QYZ IO Storage AI Cache Bridge` remain the authoritative virtual-storage/cache stack.
- QYZ Quick Buy All `3854340017` 1.9.6.2 passed exact-commit Windows build and graphical-client acceptance at source head `a25a2283eedebab7d33d0932dfb0a8635da11c5b`.
- The existing Workshop item was updated in place and remains **Public**; remote update time is `2026-12-15T09:31:17Z`.
- Independent raw Steam readback matched the production Loader/Runtime SHA256 values exactly.
- A normal installed-client startup loaded the new production Runtime successfully at 17:37:48 +08:00.
- The single Steam collection `3852311895` already contained QBA, so no collection mutation was needed.
- B1 candidate Revision 22 now composes QBA with IO Storage/cache. Component acceptance is closed, but full-profile R22 runtime/SP1/G8/client/readback gates remain separate release requirements.

## Integration target

Validated work branch: `agent/qba-current-shape-gates-20261215`

Integrated target: `feature/qba-virtual-cache-20261214` (Windows/client fix head `a25a2283`, followed by Revision 22 product-composition closure)

The feature target was fast-forwarded after the server acceptance matrix passed. No main-branch integration is implied by this receipt.
