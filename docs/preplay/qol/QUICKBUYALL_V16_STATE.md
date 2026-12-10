# QuickBuyAll v1.6 state

Status: **CLOUD_FORECAST_V2_PASS / LOCAL_INTEGRATION_PENDING**

Branch: `agent/quickbuy-smart-v1-2026-12-11`

Validated cloud gates:
- route/history forecast behavior + 2000 seeded randomized invariants:
  - run: `48600939841`
  - result: PASS
  - head: `a90c5ef135de48767cd9537bf6deeb13e920f0e7`
- current Barotrauma route/store/equipment API contract:
  - run: `48600974029`
  - result: PASS
  - head: `84b16ce1333992819420761ec0a682a6b1b70bda`

Latest branch head additionally contains monotonicity/safety-floor tests, updated documentation, and a pinned `CurrentLocation.Connections` contract. Its newest full workflow may remain queued behind the repository Actions backlog; do not treat queue state as a product failure or as a PASS until the run finishes.

## Cloud-complete product behavior

- v1.6 is an in-place upgrade to existing QuickBuyAll v1.5.
- No second LocalMods/Workshop package exists.
- Shopping no longer depends on accepting a mission first.

### Pre-purchase forecast

`forecastRisk = clamp(routeRisk*0.55 + recentOperationalStress*0.35 + optionalMissionRisk*0.10)`

Route risk:
1. selected route exists -> use `Map.SelectedConnection.Difficulty / 100`;
2. no route selected -> use ~75th percentile of reachable/unlocked outgoing connection difficulties from `Map.CurrentLocation.Connections`;
3. no useful outgoing set -> fall back to current level difficulty;
4. known Hunting Grounds adds a bounded +0.15 environmental pressure.

Recent operational stress:
- can accept richer local telemetry later;
- already works without new telemetry by deriving pressure from v1.5's learned average consumption, recent peak consumption and near-empty frequency;
- emphasizes critical/medical/ammunition use and discounts unrelated materials.

Mission:
- optional only;
- maximum direct forecast weight is 10%;
- absence of accepted missions cannot suppress normal resupply.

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

### Budget profiles

- Quick / 急需: reserve about 60% cash;
- Standard / 标准: reserve about 30%;
- Combat / 战备: reserve about 10%.

Insufficient funds purchase the highest-priority valid subset rather than scaling every line equally.

## Cloud validation already passed

- compile and deterministic fixed regression suite;
- selected-route risk;
- no-selected-route 75th-percentile fallback;
- current-level fallback;
- Hunting Grounds bounded risk increase;
- route risk raises medical/ammo before mission acceptance;
- recent operational stress raises relevant demand;
- v1.5 history alone can derive stress with no new telemetry;
- route signal outweighs mission-only signal;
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
5. Add the thin Barotrauma adapter for route risk and installed-equipment compatibility.
6. Compile v1.6 with zero errors while preserving v1.5 state compatibility and rollback binary.
7. Run `QUICKBUYALL_V16_LOCAL_ACCEPTANCE.md`.
8. Only after local behavior PASS, switch the existing QuickBuyAll assembly reference to v1.6 on a game restart.

Do not mutate r20 collection and do not publish a second Workshop/LocalMods package.
