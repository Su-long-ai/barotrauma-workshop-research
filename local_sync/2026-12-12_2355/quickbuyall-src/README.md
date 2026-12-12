# QYZ Logistics Controller / Quick Buy All

Target: Barotrauma 1.15.38.1

## Release state

- Workshop release: **v1.9.4**
- Workshop item: **3854340017**
- Steam owner readback updated: **2026-12-12 23:25:59 +08:00**
- Workshop/local on-disk package layout: **Loader + Runtime**
- Current already-running Barotrauma process: **v1.9.3 remains loaded in memory until the next normal plugin/game reload**
- Client Loader SHA-256: **9118990A68ADA54337BF1BCF8A4BA69070B034BE861F72D4E8D002455BAB1B2D**
- Runtime SHA-256: **82113F259BBAECBCBD5BC2B9DBDF18CCDD264476452F27954E552B51C0291415**

### v1.9.4 hot-reload closure

The release uses a small permanent Loader plus an unloadable Runtime. After the one-time 1.9.4 bootstrap load, Runtime-only updates can be staged and applied with buyhotreload / buyreload without restarting the game.

Final isolated lifecycle matrix:

- normal replacement 9.9.3 -> 9.9.6: **PASS**
- replacement whose Init throws: automatic rollback to 9.9.6: **PASS**
- simulated process death during replacement: startup restores .previous.dll before loading Runtime: **PASS**
- old collectible AssemblyLoadContext observed reclaimed: **PASS**
- .next.dll and transaction marker cleanup: **PASS**
- Client Loader, Server Loader and production Runtime builds: **0 warnings / 0 errors**

Build intermediates are isolated per project through Directory.Build.props so client/server/runtime builds cannot contaminate one another.

## v1.9.2 trade coverage model

Every trade-visible item is assigned to exactly one explicit class:

1. **AdaptiveConsumable** — supplies/resources that the controller may buy toward adaptive stock targets.
2. **DurablePortfolio** — reusable equipment managed as capability/coverage portfolios instead of ordinary stockpiles.
3. **SurplusCommodity** — sell-only loot/commodities; never auto-bought, retained above a safety reserve, and only surplus may be auto-sold.
4. **ProtectedHold** — story, mission, blueprint, skillbook, special/scripted, novelty, hidden-dangerous, or otherwise protected items.

Unknown/modded goods no longer silently inherit the old generic stock target. Ambiguous items fail closed to an explicit HOLD unless runtime metadata establishes a safe operational or commodity role.

Runtime metadata includes identifier/name, tags, category/subcategory, ItemPrefab component structure, stack size, fabrication/deconstruction relationships, hidden/dangerous flags, modded status, and whether any native PriceInfo reports `CanBeBought`.

## BUY behavior

- Current merchant stock is enumerated dynamically.
- The existing live purchase eligibility gate remains authoritative for the current station.
- Adaptive supplies/resources use learned MIN/TARGET/MAX-style demand and risk logic.
- Durable items use coverage/upgrade logic.
- SurplusCommodity and ProtectedHold are never auto-bought.
- A positive manual target remains an explicit player BUY override where an item is actually sold.
- Manual target 0 disables automation for that identifier.

## SELL behavior

v1.9.2 retains the v1.9 exact-instance safety invariant and extends it to sell-only commodities.

Durables are sold only when redundant relative to capability/coverage requirements.

Sell-only commodities use a hysteresis reserve:

`reserve = max(target + max(2, ceil(target*0.25)), ceil(target*1.5))`

Only quantity above that reserve may be proposed for sale. Learned/manual demand can raise the reserve. Manual target 0 blocks automation rather than liquidating the item.

Every actual sale still requires:

- the planned instance set to equal the first N items of Barotrauma's fresh native sellable prefix for that prefab;
- positive live sell value;
- sufficient live merchant balance;
- unchanged protected/capability state;
- post-sale campaign balance to match the exact expected proceeds.

Any mismatch fails closed.

## Coverage audit

Command:

- `buytradecoverage` / `buycoverage`

It scans the current station's actually purchasable merchant entries plus `CargoManager.GetSellableItemsFromSub()` and writes:

`LocalMods/QuickBuyAll/trade_coverage_v192.json`

The live gate is:

`unaccounted == 0`

Explicit HOLD is counted as covered only when it has a non-empty reason.

## Current enabled-content static pre-audit

A broader static pre-audit of the current enabled package set completed with no parse/path errors:

- packages: **83**
- Item files: **250**
- unique prefabs with trade-price definitions: **1472**
- broad potentially store-sold subset: **939**
- AdaptiveConsumable: **693**
- DurablePortfolio: **512**
- SurplusCommodity: **124**
- ProtectedHold: **143**
- fallback unknown/unrecognized HOLD: **0**
- scan errors: **0**

Protected HOLDs are all semantic categories rather than unknown fallbacks.

## Regression status

- v1.8 logistics policy: **19/19 PASS**
- v1.9 exact-prefix safe sale: **11/11 PASS**
- v1.9.2 classifier + commodity policy: **45/45 PASS**
- v1.8 client acceptance compile: **0 warnings / 0 errors**
- v1.9 SELL client acceptance compile: **0 warnings / 0 errors**
- v2.0 craft-preview dependency/client compile: **0 warnings / 0 errors**
- main v1.9.2 build: **0 warnings / 0 errors**

The pure classifier harness emits one MSBuild assembly-version warning because the machine's net8 reference pack and the game's bundled Reflection.Metadata version differ; the tests themselves pass 45/45 and the production/client builds are clean.

## Automatic crafting

Automatic crafting remains intentionally disabled. Craft/deconstruct/compress paths stay recommendation-only.

## Remaining live campaign verification

This no longer blocks the v1.9.4 release or hot-reload architecture. The only remaining live-game verification is against the user's current campaign after the next natural 1.9.4 bootstrap load:

1. confirm buyhotstatus reports the Runtime loaded from the Loader + Runtime package;
2. run buycoverage / buytradecoverage and require unaccounted = 0 for the current station and enabled mod set;
3. run a trade preview;
4. perform one controlled real BUY/SELL transaction and verify the receipt.

Automatic crafting remains intentionally disabled.
