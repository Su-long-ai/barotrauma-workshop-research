# LOCAL v1.9.2 RESULT — universal trade coverage candidate

Generated: 2026-12-12

## Goal

Close the gap between:

- dynamically seeing merchant stock; and
- explicitly accounting for every item the game can expose to BUY or SELL.

v1.9.2 now has one unified runtime classifier shared by BUY, durable portfolio logic, protected-item logic, coverage auditing, and the SELL candidate path.

## Production isolation

The running client was deliberately left on production v1.9.1.

Active production artifact:

- `bin/QuickBuyAll_v191.dll`
- SHA-256: `DBB2814E6D4F17A350325E9DC359A76DD043261075F02FED73F1960EC55A8979`

Active `PluginInfo.xml` SHA-256:

`C01191BEAC579DA99D9617A8F811FA8600184E0BFB1C5B9208B62D162259F501`

The active configuration was not modified during candidate development.

## Candidate artifact

- `bin/QuickBuyAll_v192.dll`
- SHA-256: `86781B29963F35263602FDE9EF0481D6370C40ED77A26EF4A12D7EDC22D22AEA`
- main build: **0 warnings / 0 errors**

Sidecar candidate files exist for a future safe activation; the live `PluginInfo.xml` is unchanged.

## Unified disposition model

### AdaptiveConsumable

Operational supplies/resources with adaptive stock targets: medicine, ammo/explosives, reactor/oxygen/welding consumables, material/resource families, wiring/components, food/agriculture and recipe-backed stackable resources.

### DurablePortfolio

Reusable equipment managed by capability/coverage rather than raw count. Classification uses both semantic metadata and strong prefab components such as Wearable, RepairTool, RangedWeapon, Sonar, LinkToolComponent, MiniMap/RemoteController and portable electrical component combinations.

Examples closed during this pass include exosuits/deep-diving gear, shields, handheld sonar, prosthetics, mobile radios, scopes, medical pods, item finders, reactor PDAs and portable junction-type tools.

### SurplusCommodity

Items that are natively sellable but are not sold as player-buyable stock are treated separately from purchased supplies.

They are never auto-bought. They receive a small safe reserve, which can be raised by learned/manual demand. Only inventory above a hysteresis reserve may be proposed for sale.

This path covers sell-only monster loot/materials and other commodity-type rewards without pretending they are ordinary consumables.

### ProtectedHold

Protected/story/mission/artifact/ID items, blueprints/unlocks, skill books, lore/readables, scripted/internal projectiles, biological special items, special containers, novelty/instruments, installed fixtures, pet identity accessories, hidden dangerous items and special event objects remain explicit HOLD.

No fallback unknown/unrecognized HOLD remains in the enabled-content static universe.

## SELL execution

The existing v1.9 exact-native-prefix transaction safety is retained.

v1.9.2 appends SurplusCommodity sale lines to the same sale plan used by the durable planner. Before commit the existing executor re-reads Barotrauma's native sellable list, requires every planned prefab to match the exact first-N native instance prefix, re-reads live sell value, checks merchant balance, executes through `CargoManager.SellItems`, and verifies exact campaign-balance gain.

The commodity planner additionally caps quantity by:

- stock above the hysteresis reserve;
- native sellable quantity;
- live merchant balance;
- maximum 128 instances per type per cycle.

Manual target 0 blocks commodity automation.

## Static enabled-content pre-audit

The scanner resolved both ordinary `%ModDir%` paths and cross-package `%ModDir:PackageName%` references.

Final result:

- enabled packages: **83**
- parsed Item files: **250**
- unique trade-price prefabs: **1472**
- broad potentially store-sold subset: **939**
- AdaptiveConsumable: **693**
- DurablePortfolio: **512**
- SurplusCommodity: **124**
- ProtectedHold: **143**
- store-side explicit HOLDs in the broad static subset: **63**
- fallback unknown/unrecognized HOLD: **0**
- store-side fallback unknown/unrecognized HOLD: **0**
- parse/path errors: **0**

The 143 HOLDs all map to named protection semantics. Top categories include protected/story items, novelty/sound devices, scripted items, blueprints, special containers, biological/scripted specials, lore/readables and skill books.

The static scan is deliberately broader than a particular station. Final authority remains the live `buycoverage` command.

## Regression results

### v1.8 logistics policy

**19/19 PASS**

Includes adaptive bands, manual target 0, emergency preservation, pending-delivery accounting, high learned demand, anti-repurchase, compression-before-sale recommendation, uncertainty HOLD, craft recommendation-only and dynamic ship entity budgets.

### v1.9 exact-prefix SELL

**11/11 PASS**

Includes exact prefix, reordered planned-set acceptance, non-prefix rejection, duplicate/oversize rejection, protected item preservation, confidence protection, last-capability-provider preservation, merchant-balance blocking and multi-prefab prefix correctness.

### v1.9.2 classifier + SurplusCommodity policy

**45/45 PASS**

Includes vanilla/modded medicine, ammo, resources, durable gear, component-only gear detection, mission/story protection, false substring protection (`submissionbaton` is not treated as a mission item), semantic HOLD families, sell-only loot/material classification, skillbook/internal-projectile protection, item-finder/PDA utility recognition, hysteresis reserve, surplus quantity, merchant-balance cap, native-sellable cap and protected-sale blocking.

The pure harness has one non-production MSBuild warning caused by the local net8 reference pack versus the game's bundled Reflection.Metadata assembly version. It has 0 errors and all 45 tests pass.

## Client compile closure

All current source/dependency closures build cleanly:

- `QuickBuyAllV18ClientAcceptance.csproj`: **0 warnings / 0 errors**
- `QuickBuyAllV19SellClientAcceptance.csproj`: **0 warnings / 0 errors**
- `QuickBuyAllV20CraftClientAcceptance.csproj`: **0 warnings / 0 errors**

## Live audit command

`buytradecoverage` / `buycoverage`

writes:

`LocalMods/QuickBuyAll/trade_coverage_v192.json`

It uses current merchant entries that pass the real purchase eligibility gate plus the game's native current-submarine sellable-item list.

Release gate:

`unaccounted == 0`

## Remaining work before production promotion

The only material gate not yet executed is a real client run with v1.9.2 loaded. The current Barotrauma process is already using v1.9.1, so no hot swap was attempted.

On the next safe restart:

1. load v1.9.2;
2. run `buycoverage`;
3. require `unaccounted = 0`;
4. run trade preview;
5. make one controlled BUY/SELL transaction and verify receipt;
6. then promote the candidate and update Workshop.
