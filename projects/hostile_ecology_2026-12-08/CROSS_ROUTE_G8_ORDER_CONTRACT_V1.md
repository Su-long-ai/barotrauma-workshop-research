# Hostile + World + Fleet/Military G8 Order Contract V1 — 2026-12-09

This is the current cross-route ordering contract for the future **test-free**
combined G8 profile. It does not mutate the current B0 collection/profile.

## Frozen source sets

World source:
- `QYZ_WORLD_MAIN_V8.xml`
- source branch: `agent/world-exploration-ecosystem-20261208`
- V8 content shape is dependency-ordered and uses canonical ADV Beacon CN Runtime 1.4.

Fleet/military source:
- `QYZ_FLEET_MILITARY_FULL_FINAL_V1.xml`
- source branch: `integration/fleet-military-continuation-2026-12-08`
- existing content/economy/ship evidence remains reusable.

The combined profile keeps the accepted **content set** from FULL_FINAL_V1 but does
not blindly preserve every old line position. Filelist dependency declarations
are authoritative when an old profile order conflicts with them.

## Proven dependency-order corrections

The following local supports declare `<Dependency ... order="Below">` and
therefore must appear after the named dependencies in the combined profile:

- `QYZ EA CN Delta 1.45`
  - after Enhanced Armaments (2764968387)
  - after Enhanced Armaments CN (3736991687)
- `QYZ FFE CN Delta 1.6.12`
  - after FFE (2976013863)
  - after Enhanced Armaments (2764968387)
- `QYZ Tidebreaker CN Delta 1.0.59`
  - after Tidebreaker Arsenals (3516482057)
- `QYZ SAFS Hide Effect Fix 1.15.34.1`
  - after S.A.F.S (3341377109)

This means the old FULL_FINAL_V1 positions of those local packages are not
copied literally into the final cross-route profile. That is a compatibility
correction, not a rejection of the military stack.

World V8 already enforces:
- Barotraumatic + its public CN before QYZ BT Delta;
- New Wrecks + LuaCs before QYZ New Wrecks CN Runtime;
- ADV Beacon + LuaCs before QYZ ADV Beacon CN Runtime 1.4;
- EA + EA CN before QYZ EA CN Delta.

## Hostile ownership/order

Required hostile AI/content order:
1. LuaCsForBarotrauma
2. Barotraumatic/world content roots
3. Kubek Advanced AI
4. **patched current-version Enhanced Pirates**
5. **patched current-version Adaptive Europa**

Ownership remains:
- Kubek: battery / oxygen refill selection
- Enhanced Pirates: weapon / ammunition restock and ordinary hostile-sub behavior
- Adaptive: authored special Raider/director behavior

`QYZ Hostile Military Bridge V1` is a final support layer. It must be active
only after:
- patched Enhanced Pirates;
- Enhanced Armaments;
- FFE;
- Tidebreaker.

Its mappings remain MID→EA, HEAVY→FFE, ELITE→Tidebreaker. No blanket NPC
health/damage multiplier is introduced by this contract.

## High-level topological order

The final materializer should satisfy this ordering, while preserving internal
relative order where no dependency edge exists:

1. Vanilla
2. LuaCs and accepted performance/QOL infrastructure
3. world roots (Astrobiology, Barotraumatic, public BT CN, New Wrecks, ADV Beacon)
4. military roots (EA, EA CN, FFE, Tidebreaker, SAFS, AdvancedArmor, Gunnery, Ammo Storage)
5. T.S.M and other accepted world mission roots
6. Kubek
7. patched Enhanced Pirates
8. patched Adaptive Europa
9. accepted fleet/submarine packages and local full-sub packages
10. text/runtime/fix supports after their declared dependencies
11. QYZ Hostile Military Bridge V1

Optional AVP / HDH / Evil Fish layers are appended only in profiles that
explicitly opt into those themes. XCOM remains isolated.

## Promotion gates

No combined G8 is promoted until:
- EP real production EnemyScaling G4 closes without recursion/hard errors;
- Adaptive real Raider route is committed through production ManageCampaign /
  ManageRound and yields real BIND/NAV;
- Astrobiology natural authored instance G3 closes;
- World MAIN V8 exact G6 and exact LF-stable G7 close;
- the combined profile gets its own exact G5/G6/G7/G8 after ordering freezes.

No probe package, force-bind helper, debug-only mission injector, or test-only
hook-removal package may be present in final G8.
