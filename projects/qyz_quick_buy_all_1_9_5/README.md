# QYZ Quick Buy All 1.9.5

Production candidate after the 2026-12-12 live purchase audit and 2026-12-13 Windows-client hardening.

## Logistics fix

v1.9.4 could learn false consumption for utility/building items when station/submarine structure changed. Concrete live-state examples were blue wire target 310, red wire 168, water detector 83 and text display 63.

v1.9.5 separates genuine consumable learning from structural/utility inventory:

- Utility/building components have an automatic target of **0**. Wires, switches, detectors, displays, logic components and similar construction stock are not spray-bought automatically.
- Utility/building components never contribute to EMA/peak/depletion consumption learning.
- An explicit positive manual target still buys the requested Utility quantity and bypasses the automatic zero-family cap.
- Existing polluted Utility learning is reset on v3 state migration; an explicit manual target is preserved.
- Protected HOLD learning is cleared; explicit protected-item manual overrides are preserved.
- Medical, ammunition, critical consumables, food and genuine materials such as steel remain adaptive.
- Non-learnable items never carry LastEffectiveCount across round/station loads.
- Crew-scaled demand and carried inventory use the actual campaign `CrewManager` roster. Friendly outpost Team1 NPCs are not counted as player crew or stock.
- ItemPrefab.IsModded is read reflectively so the same classifier source compiles against both client and DedicatedServer assemblies.

## Hot-reload hardening

The production Loader and Runtime are finalized at assembly version **1.9.5.0**.

- Runtime-owned state no longer uses generic `JsonSerializer<T>` reflection metadata.
- Existing `smart_stock_state.json` remains compatible through primitive `JsonDocument` parsing and `Utf8JsonWriter` output.
- Read-only preview/safe-sell/craft snapshots use explicit in-memory deep copies.
- Runtime trade-coverage evidence also uses `Utf8JsonWriter`.
- Real same-version Runtime hot reload collects the old collectible context: `oldContextCollected=True`.
- A deliberately invalid `QuickBuyAll_Runtime 1.9.5.999` fails with `MissingMetadata` and automatically rolls back to the known-good Runtime.
- Successful reload and rollback leave no transaction/next-DLL residue.
- If the old Runtime has not released before replacement begins, the unchanged known-good Runtime is reloaded, the transaction marker is cleared, and the staged next DLL remains available for explicit retry.

Production hashes:

- Loader 1.9.5.0: `4BF42761D489E3CED3BA98DB135705CE73CF84E863726F12C68A78A05E8B29D2`
- Runtime 1.9.5.0: `CC12A3C59CDC6C1DBFBDBA5A6A21A24C3AB2AAC15A5780A8D4E6FE2D4218C150`

## Verified regression coverage

Pure logic suites:

- adaptive logistics: **25/25 PASS**
- safe exact-prefix SELL: **11/11 PASS**
- trade classifier / commodity / migration suite: zero failures, including Utility=0/manual override, steel/material learning, blueprint HOLD and v3 polluted-state cleanup
- deterministic randomized fuzz coverage exercises buy budgets, family caps, durable acquisition/replacement, protected sale safety, merchant balances, dynamic entity budgets and planner actions

Real Windows client, current user mod environment:

- v2 -> v3 polluted-state migration: **PASS**
- current local static trade coverage: 1472 trade-price prefabs / 939 potentially store-sold / 0 classification errors
- disposable real campaign transaction after final ALC-unpin change: **PASS**
- first purchase pending delta: 28
- immediate duplicate purchase: 0
- native save/reload duplicate purchase #1: 0
- native save/reload duplicate purchase #2: 0
- purchased items survive both native save/reload cycles
- real campaign crew count: 8 / 8 / 8 across the three snapshots
- repeated post-migration hot reload preserves an identical semantic learning-state hash

Current Barotrauma Dedicated Server 1.15.38.1 validation on GitHub Actions:

- dedicated-server acceptance run **49088278365**: PASS
- vanilla real-round lifecycle run **49088282153**: PASS
- R20 real-round lifecycle run **49088286300**: PASS
- production classifier compiles against real DedicatedServer assemblies
- vanilla runtime registry: 1335 ItemPrefab, utility_learnable=0, nonutility_not_learnable=0, unaccounted=0
- frozen R20 public content closure: 67 enabled public Workshop roots + one Required Item
- R20 public runtime registry: 3369 ItemPrefab
- R20 classification: 979 Adaptive / 834 Durable / 877 Surplus / 679 HOLD
- repeated registry classification and cross-restart semantic determinism: PASS

The exact private/local owner-support layer is validated on the real Windows client rather than falsely represented as reproducible on an anonymous Linux runner.


## Published Workshop build

**1.9.5 is published to the existing private Steam Workshop item 3854340017.** No replacement/new item was created, so collection references remain valid.

Post-publish Steamworks readback:

- remote latest update: 2026-12-13 09:03:39Z
- Workshop manifest: `2062073418082958860`
- raw Workshop `filelist.xml`: `modversion="1.9.5"`
- Loader and Runtime SHA-256 hashes exactly match the production artifacts documented above
- Steam reports the item installed and not needing an update
- a clean ordinary Barotrauma startup loads Runtime 1.9.5 successfully


## 1.9.6.1 live-audit integration

The historical directory name remains `qyz_quick_buy_all_1_9_5`, but this is still the canonical production source tree.

1.9.6.1 integrates the 2026-12-13 live-campaign audit without discarding the prior 1.9.5 work:

- impossible single-item inventory cliffs are quarantined before they can become learned consumption;
- legacy learning dominated by one impossible drop is sanitized;
- pomegrenadeextract remains medical despite lexical "grenade";
- handheld ammo compatibility uses static container restrictions rather than current free-slot state;
- Enhanced Armaments .45 / 9mm fallback families are explicit;
- ammo family ownership now means public accessible spare reserve, excluding crew-carried, already-loaded, nested-payload and loader-committed ammo;
- `buyammodebug` exposes per-ammo onboard/pending/store/consumer/family diagnostics.

Regression policy is now deliberately split:

- current 1.9.6.1 suite: **102/102 PASS**;
- preserved 1.9.5 historical suite: **83/83 PASS** against the current implementation.

The old suite is retained as `TradeClassifierV195LegacyAcceptance.csproj` so locale/ration, hidden-dangerous-prefab, Utility=0, skillbook and v3 migration protections cannot silently disappear during future test refactors.


## Manual store cart preservation hardening

Current mainline development also preserves the player's manual **Buy** shopping crate instead of treating it as QBA-owned state:

- eligible manual cart quantities count as future reserved stock, so Quick Buy does not duplicate the same shortage;
- cart quantities reserve future entity headroom and their current store cost reserves cash;
- durable items already placed in the manual cart count toward acquisition coverage, but never justify auto-selling existing equipment;
- QBA purchase transactions use `removeFromCrate: false`, so automated purchases do not silently decrement the player's manual cart;
- stale/ineligible/negative-price cart entries fail closed; valid zero-price cart entries still reserve quantity and capacity;
- `buyammodebug` reports onboard / pending / **cart** / remaining store availability separately.

## Manual SellSub cart preservation hardening

Current mainline development also treats the player's manual **SellSub** shopping crate as user-owned intent:

- manual SellSub quantities are clamped to currently sellable inventory and modeled as future removals for durable coverage;
- QBA will not auto-sell any prefab that is present in the manual SellSub cart, because Barotrauma's native `SellItems` would otherwise decrement that cart automatically;
- the merchant balance required by the manual cart is reserved before QBA plans any automatic sale;
- surplus-commodity auto-sale obeys the same item and merchant-balance reservation;
- execution re-reads the cart immediately before the irreversible native sale and fails closed if a planned prefab became manually reserved;
- previews and safe-auto-sell diagnostics report the preserved cart quantity and merchant balance.

## 1.9.6.1 final server acceptance

Final evidence: [SERVER_ACCEPTANCE_1_9_6_1_2026-12-13.md](SERVER_ACCEPTANCE_1_9_6_1_2026-12-13.md)

- Dedicated Server: run `49120437993` — PASS
- Vanilla two-round lifecycle: run `49119828896` — PASS
- R20 two-round full-modpack lifecycle: run `49119833709` — PASS
- Current regressions: 102/102 PASS
- Historical regressions: 83/83 PASS
- R20 real-object EA .45 / revolver / harpoon ammo reserve scenarios: PASS
