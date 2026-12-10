# QuickBuyAll v1.6 state

Status: **CLOUD_V16_POLICY_PASS / LOCAL_INTEGRATION_PENDING**

Branch: `agent/quickbuy-smart-v1-2026-12-11`

Validated cloud gate:
- full dock-time forecast + consumable learning + durable/non-consumable coverage model:
  - run: `48614958769`
  - result: PASS
  - validated head: `6a429d0b3343296086621810b1f83ed522385c4c`
- includes:
  - compile/regression PASS;
  - 2000 seeded randomized inventory/store/risk/budget cases;
  - local recon script parse/read-only policy;
  - no parallel mod package;
  - current Barotrauma 1.15.38.1 Store/CargoManager/ItemContainer/Item.ConditionPercentage/Map/Location API contract;
  - product invariant gate.

State-only commits after this validated head do not change engine/runtime behavior.

## Cloud-complete product behavior

- v1.6 is an in-place upgrade to existing QuickBuyAll v1.5.
- No second LocalMods/Workshop package exists.
- Shopping no longer depends on accepting a mission first.

### Pre-purchase forecast

`forecastRisk = clamp(recentOperationalStress*0.60 + departureEnvironmentRisk*0.40)`

Dock-time departure environment:
1. do not assume a route has been selected while shopping;
2. use ~75th percentile of reachable/unlocked outgoing connection difficulties from `Map.CurrentLocation.Connections`;
3. blend with current local/level difficulty;
4. reachable Hunting Grounds contribute only through their fraction of possible exits;
5. no useful outgoing set -> fall back to current level difficulty.

Recent operational stress:
- can accept richer local telemetry later;
- already works without new telemetry by deriving pressure from v1.5's learned average consumption, recent peak consumption and near-empty frequency;
- emphasizes critical/medical/ammunition use and discounts unrelated materials.

Route/mission intent:
- not required and not part of the normal dock-time forecast;
- purchase behavior must remain identical in correctness when neither has been selected.

Forecast target effects at maximum forecast:
- medical: up to about +55%;
- ammo: up to about +75%;
- critical/fuel/repair: up to about +20%;
- manual targets remain exact.

### Existing v1.5 authority retained

v1.5 remains authoritative for:
- whole-ship/pending-delivery inventory discovery;
- `smart_stock_state.json`;
- EMA consumption learning;
- recent consumption peak;
- near-empty frequency;
- anomaly/submarine-change protection;
- manual targets;
- cross-store cheapest valid offer;
- existing commands and F8 behavior;
- absolute item cap 6500;
- managed/purchasable cap 3500;
- learned target cap 1200;
- manual target cap 2500.

### Inventory-bloat control

- <=700 managed owned items: no pressure;
- pressure rises smoothly above 700 and caps at 0.60;
- critical and medical safety stock is never reduced by inventory bloat;
- low-priority utility/material/ammo overstock is progressively suppressed;
- at pressure >=0.25:
  - no novel material types;
  - at most one novel ammo type.

### Installed-equipment compatibility

The adapter will use:
- `Submarine.MainSub.GetItems(true)`;
- `Item.GetComponent<ItemContainer>()`;
- `ItemContainer.CanBeContained(ItemPrefab)`.

Current upstream `CanBeContained(ItemPrefab)` follows RelatedItem matching and therefore supports item identifiers, tags, exclusions and variants. Modded tag-based ammo does not require a hardcoded item-ID table.

Rules:
- compatible novel ammo outranks unrelated modded ammo;
- when a compatible novel ammo exists, unrelated novel ammo is rejected;
- if no compatible novel ammo can be identified, Standard/Combat permits at most one conservative fallback;
- Quick mode introduces no discretionary novel ammo/material types.

### Durable / non-consumable goods

Durable gear is intentionally separated from consumable learning.

Target:
`coverage + bounded fixed spare + min(3, ceil(durableLossEma*2))`

Rules:
- no explicit coverage -> auto target 0;
- stale v1.5 consumable targets are ignored for durable goods;
- manual targets remain authoritative;
- environment/combat forecast does not multiply durable quantity;
- `EffectiveOwned` can use `Item.ConditionPercentage` to represent degraded physical gear;
- rechargeable/refillable depletion does not reduce physical owned count;
- moving gear between crew/cabinets is not a confirmed loss;
- only whole-ship disappearance may feed slow `DurableLossEma`;
- inventory bloat can remove optional spares, never required coverage;
- durable loss reserve is capped at +3;
- required modded durable gear with explicit coverage may bypass novelty suppression;
- unknown/collectible durable gear with no coverage need is not auto-bought.

Validated fixed regressions include:
- coverage+spare already met -> buy 0;
- one missing unit -> buy exactly 1;
- condition-weighted deficit -> bounded replacement;
- high environment risk does not inflate durable target;
- confirmed loss EMA adds only bounded reserve;
- extreme inventory bloat removes optional spares but preserves coverage;
- durable pseudo-consumption never raises consumable stress forecast;
- stale learned target cannot resurrect a durable purchase without coverage.

### Budget profiles

- Quick / 急需: reserve about 60% cash;
- Standard / 标准: reserve about 30%;
- Combat / 战备: reserve about 10%.

Insufficient funds purchase the highest-priority valid subset rather than scaling every line equally.

## Cloud validation already passed

- compile and deterministic fixed regression suite;
- dock-time reachable-environment risk;
- 75th-percentile reachable-route distribution;
- current-level fallback;
- Hunting Grounds bounded risk increase;
- dock-time environment raises medical/ammo before route/mission selection;
- recent operational stress raises relevant demand;
- v1.5 history alone can derive stress with no new telemetry;
- recent operational stress outweighs environment-only signal;
- manual target preservation;
- inventory-bloat novel-material suppression;
- installed-equipment ammo selection;
- conservative unmatched-ammo fallback;
- budget truncation;
- price/sale ranking;
- deterministic purchase ordering;
- 2000 seeded randomized inventory/store/risk/budget cases;
- local recon PowerShell parses and is statically constrained to inventory/readback plus its temp report;
- current v1.15.38.1 upstream Store/CargoManager/ItemContainer/Map/LocationConnection/LevelData API surfaces.

## Local-only remaining work

When the owner's PC/tunnel returns:

1. Run `scripts/quickbuyall_v16_local_recon.ps1`.
2. Re-read the exact configured v1.5 DLL, source/project/build path, state file and rollback DLLs.
3. Merge `quickbuyall_v16_engine/SmartPolicy.cs` into the existing QuickBuyAll source tree.
4. Feed v1.5's already-computed targets/history/store offers into `StockSignal`.
5. Add the thin Barotrauma adapter for dock-time departure-environment risk, installed-equipment compatibility, durable classification, explicit coverage targets, condition-weighted effective ownership, and confirmed-loss tracking.
6. Compile v1.6 with zero errors while preserving v1.5 state compatibility and rollback binary.
7. Run `QUICKBUYALL_V16_LOCAL_ACCEPTANCE.md`.
8. Only after local behavior PASS, switch the existing QuickBuyAll assembly reference to v1.6 on a game restart.

Do not mutate r20 collection and do not publish a second Workshop/LocalMods package.
