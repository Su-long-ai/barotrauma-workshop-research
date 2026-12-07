# Military-industrial test profile index V1

All profiles are isolated research profiles on `agent/military-industrial-2026-12-08`; none changes the user's live game configuration.

| Profile | Current result | Purpose |
|---|---|---|
| QYZ_TEST_MIL_EA_BASE_V1 | baseline evidence already established | EA reference |
| QYZ_TEST_MIL_SAFS_ISOLATED_V1 | PASS | SAFS standalone |
| QYZ_TEST_MIL_EA_SAFS_PAIR_V1 | PASS | MAIN extension pair |
| QYZ_TEST_MIL_TIDEBREAKER_ISOLATED_V1 | PASS | Tide standalone |
| QYZ_TEST_MIL_EA_TIDEBREAKER_PAIR_V1 | PASS | EA optional pair |
| QYZ_TEST_MIL_EK_TIDEBREAKER_V1 | PASS | EK route + Tide |
| QYZ_TEST_MIL_EA_AMMO_STORAGE_V1 | PASS | ammo logistics |
| QYZ_TEST_MIL_EA_FFE_V1 | PASS | EA native expansion |
| QYZ_TEST_MIL_EA_DEEP_SEA_WARFARE_V1 | PASS | large additive firearm candidate |
| QYZ_TEST_MIL_EA_ANOMALOUS_V1 | PASS | EA-adjacent anomaly content |
| QYZ_TEST_MIL_EA_ANIMATED_ARMS_V1 | PASS startup only | systemic combat-overhaul compatibility |
| QYZ_TEST_MIL_EA_SPICETRAUMA_AMMO_V1 | PASS startup only | ammunition-semantic overlap |
| QYZ_TEST_MIL_EA_SSPARKY_V1 | PASS | EA + Ssparky turret route |
| QYZ_TEST_MIL_EK_SSPARKY_V1 | PASS | EK Remastered + Ssparky turret route |
| QYZ_TEST_MIL_EA_SAFS_ADVANCED_ARMOR_V1 | PASS | EA + SAFS + AdvancedArmor protection stack |
| QYZ_TEST_MIL_EA_VGM_V1 | PASS startup | VGM attachment route; semantic client gate remains |
| QYZ_TEST_MIL_EA_URSA_V1 | PASS startup | Ursa high-power route; CN/balance gate remains |
| QYZ_TEST_MIL_EA_POLYCORP_V1 | PASS startup | PolyCorp route; CN/value gate remains |
| QYZ_TEST_MIL_MAIN_COMPOSED_V1 | PASS | promoted military MAIN V1: EA + SAFS + AdvancedArmor + Ssparky + Ammo Storage |
| QYZ_TEST_MIL_DDA_ISOLATED_V1 | FAIL | VCE dependency blocker |
| QYZ_TEST_MIL_EA_DDA_PAIR_V1 | FAIL | same VCE blocker plus broad override overlap |
| DDA Immutable9 diagnostic | FAIL after advancing | Immutable9 injection removes first error, then VCE fails on `ItemPrefab.tags` API mismatch |

PASS here means the current Windows Dedicated Server reached startup without the strict material-error patterns used by the workflow. It does not claim client visuals, AI combat behavior, rack geometry, economy balance or long-campaign stability.
