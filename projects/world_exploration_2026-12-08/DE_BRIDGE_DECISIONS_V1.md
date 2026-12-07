# DynamicEuropa bridge decisions V1

DynamicEuropa itself remains **EXPERIMENTAL / DLC-blocked**. This document only determines what to use if testing that isolated route.

## Enhanced Armaments ↔ DynamicEuropa

**Preferred: 3588062852 — Enhanced Armaments DynamicEuropa Patch UPDATED**

Reasons:
- the older 3371111639 Patch Fix author explicitly says their patch is no longer relevant and directs users to 3588062852;
- 3588062852 was updated again on 2026-10-19 and its author is still answering load-order / NPC loadout reports in November 2026;
- actual package comparison confirms this is not just a renamed copy of the external 3666189743 fork: NPC override files differ, so stacking them would be wrong.

Load-order contract for the stress profile:
1. DE Simplified Chinese patch
2. EA-DE UPDATED 3588062852
3. Enhanced Armaments
4. DynamicEuropa

3371111639 is HOLD_SUPERSEDED. 3666189743 remains an external fallback/reference, not default.

## Stations From Beyond ↔ DynamicEuropa

Two **alternative** implementations exist:
- 2907491279 official DE-SFB pack: modversion 2.0.45, filelist 1.15.33.2, 223 package files.
- 3623856461 enhanced replacement: 250 package files and a substantially different module tree.

Only six paths are common, so these are not patches to stack. Keep two separate disposable profiles and compare generation quality; never enable both.

## Baroverhaul ↔ DynamicEuropa

- 3448276676: standard Baroverhaul-DE bridge.
- 3449453992: SFB-specific Baroverhaul-DE bridge.

They have the same small package shape but different OutpostGenerationParameters. Select the bridge that matches whether SFB is present; never stack the two.

## Mission offer expansion

Prefer **3802617374 More Mission Offers - DynamicEuropa** over 3327602118:
- current package: modversion 1.1.3 / 1.15.33.2;
- zero Override roots in cloud audit;
- old 3327602118 has a 1.5.9.2 header and four Override roots.

## Non-negotiable save policy

All DE profiles are fresh disposable campaigns until upstream declares Home & Harbor compatibility. Do not add DE to an established campaign and do not remove it from a DE campaign.
