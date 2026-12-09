# B1 revision 16 curation decision

Revision 16 reduces the default B1 exact composition from 30 Workshop + 17 local supports to **26 Workshop + 13 local supports** without changing the frozen B0 rollback baseline or the private Steam collection.

Exact final composition:
- path: `projects/product_candidate/B1_FINAL_V1.xml`
- SHA-256: `c1da60d606a17958b2856465eb1c9fc5c8d53f3848d5fac71c45ad406de55edd`
- 40 nodes including Vanilla
- 39 non-Vanilla packages

## Removed from the default B1

| Removed root | Why it leaves the default | Support removed with it |
|---|---|---|
| Tidebreaker Arsenals | High-quality arsenal, but it remains an OPTIONAL research root and adds another weapons/equipment lane on top of the much larger Enhanced Armaments core. Revision 16 prefers one dominant arsenal instead of additive arsenal stacking. | QYZ Tidebreaker CN Delta 1.0.59 |
| S.A.F.S | Valuable specialist equipment, but the route already needed a private behavior fix and the latest Home & Harbor compatibility surface adds new prosthetic/augmentation risk. Its incremental value no longer justifies default maintenance. | QYZ SAFS Hide Effect Fix 1.15.34.1 |
| Crew Health Display | Overlaps the BetterHealthUI medical/status HUD lane. Its own exact evidence still leaves real Windows HUD/settings, Alt+U behavior and BetterHealthUI overlap/performance as client blockers. | QYZ Crew Health Display CN Compat 3.1.0 |
| QoL - Medical Icons | Useful presentation layer, but it adds a client Lua/C# bridge plus separate menu/icon/persistence acceptance while the collection already has a strong medical UI baseline. The incremental value is lower than the remaining acceptance/maintenance surface. | QYZ Medical Icons CN Delta 2.1.1 |

## Kept deliberately

- **Enhanced Armaments** remains the dominant military root: broad equipment content and extensive existing exact route evidence.
- **AdvancedArmor** remains because it adds a distinct armor lane; its compatibility bridge is bounded and already behavior-proven.
- **Ammo Storage** remains because it is tiny, current-version, native Simplified Chinese and low-interference while solving a universal ammunition-storage problem.
- **BetterHealthUI** remains the main medical UI because it has materially higher user value and prior Windows client acceptance; current-version drift still requires owner client revalidation.
- **ConditionBars Fixed** remains because its function is distinct and its localization support is only a bounded four-key delta.
- **More Orders** remains because the collection targets single-player-with-AI use and its command-layer value is materially higher than generic cosmetic QOL.
- **Barotraumatic + AVP** and the three-ship fleet remain unchanged.

## Evidence reset

This is a product membership change, so revision 16 intentionally resets every affected exact scope to **COMPOSED**. Revision-13/14 runtime, SP1, G8 and collection receipts remain historical evidence only. They are not transferred across the new exact composition hash.

The next work is minimal exact revalidation of revision 16, not retesting removed content.

## Next replacement comparison

The strongest existing large-world consolidation candidate is **More Content for Europa (3696204435)**. Repository evidence already has G0 exact, G1/G2 profile, natural G3, G5 persistence and G7 lifecycle credit, but G6, exact G8 and graphical/client acceptance remain open. It should be compared against the current beacon/wreck fragmentation in a separate product decision after revision 16 is machine-closed; it is not silently added by this curation change.

No Steam collection mutation is part of revision 16 curation.
