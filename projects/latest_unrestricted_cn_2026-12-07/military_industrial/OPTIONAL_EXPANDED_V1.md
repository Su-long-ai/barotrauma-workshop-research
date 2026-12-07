# Expanded military optional stack V1

Composition:
- MAIN V1: Enhanced Armaments + S.A.F.S + AdvancedArmor + Ssparky's Gunnery + Ammo Storage
- QYZ FFE CN Delta 1.6.12 + FFE 1.6.12
- QYZ Tidebreaker CN Delta 1.0.59 + Tidebreaker 1.0.59

## Combined static closure
- 868 unique top-level Item IDs.
- 0 cross-package duplicate Item IDs.
- Shared concrete Override targets are limited to the 3 intentional EA↔FFE Job integrations (Captain, Engineer, Mechanic).
- No extra Tide/FFE collisions against SAFS, AdvancedArmor, Ssparky or Ammo Storage were found.
- FFE and Tide current visible Chinese worklists both close to 0 missing items.

## Runtime
- Strict current 1.15.34.1 Windows Dedicated Server profile `EXPANDED_OPTIONAL_V1`: **PASS**.
- Material errors: none.

## Decision
This is the **OPTIONAL_EXPANDED_V1** route: a technically and linguistically closed high-content extension over MAIN V1. It is not the default MAIN solely because progression, difficulty, visual clutter, turret/sub fit and economy balance remain client/gameplay choices.
