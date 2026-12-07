# Shortlist cross-stack decisions V1

Cloud run 47876336199 cross-audited the current world baseline, Enhanced Armaments, New Wrecks, Movable/Sellable Wrecks, More Content for Europa, the retained beacon pair, four additive wreck families, three additional beacon families, Wreck Locator, Display Ruin Map and Creaosis' Pirates/Wrecks.

## Result

The only shared top-level identifiers in the entire shortlist cross-stack are:

- New Wrecks ↔ Movable and Sellable Wrecks: dockingportwrecked and dockinghatchwrecked.
- The targeted semantic probe shows dockingportwrecked is byte-identical and dockinghatchwrecked becomes identical after whitespace normalization.

No additional top-level identifier collision was detected between the current baseline/Enhanced Armaments and:
- [BOS] Wrecks
- Astra's Wrecks
- SOFA'S WRECKS
- Ssparky's Reduxed Wreck Collection
- Facehurt's Beacon Stations
- SIN Beacon Stations
- Beacon Variety [Beacon Reworks]
- Wreck Locator
- Display Ruin Map
- Creaosis' Pirates and Wrecks

## Tiering

- **New Wrecks:** MAIN candidate, awaiting real dedicated-server startup/content parse before promotion.
- **[BOS] Wrecks:** OPTIONAL preferred additive wreck extension. Small, vanilla-strength, Simplified-Chinese text present, no override/root collision.
- **Ssparky's Reduxed Wreck Collection:** OPTIONAL secondary additive wreck extension; 16 wrecks, 0 overrides.
- **Astra's Wrecks / SOFA'S WRECKS:** OPTIONAL lab-only until visual/quality/runtime sampling justifies more wreck-pool dilution.
- **Facehurt / SIN / Beacon Variety:** OPTIONAL lab-only. Current MAIN already has ADV Beacon Stations + Beacons Extended, so zero static conflict is not enough reason to increase beacon density.
- **Wreck Locator:** OPTIONAL QOL handoff; static-clean, but not a world-content requirement.
- **Display Ruin Map:** OPTIONAL QOL handoff; one override root and old header make it lower priority than Wreck Locator.
- **Creaosis' Pirates and Wrecks:** EXPERIMENTAL cross-lane. Broad pirate/enemy/event content belongs with hostile-ecology integration, not stable world expansion.
- **Simplified Wrecks:** HOLD; excluded from this cross-stack because current public compatibility evidence is negative.

## Profiles

- QYZ_WORLD_NEW_WRECKS_CANDIDATE_V1.xml: current MAIN_SAFE plus New Wrecks; Movable/Sellable already present.
- QYZ_WORLD_ADDITIVE_VARIETY_LAB_V1.xml: disposable maximum-variety profile; deliberately includes several zero-override wreck/beacon packs to stress generation density. It is not a MAIN recommendation.
