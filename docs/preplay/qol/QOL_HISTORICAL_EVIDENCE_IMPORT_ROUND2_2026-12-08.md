# QOL historical evidence import round 2 — 2026-12-08

Authority reused without re-running generic audit:

- route commit: `18241a61e915f0419a67a037fede86472af28029`
- file: `projects/latest_unrestricted_cn_2026-12-07/qol/QOL_DECISIONS_V1.csv`
- file blob: `66a0d33140c90637fe9a8141c9a0b559654faee2`

This batch only repairs stale ownership/blocker state in `GLOBAL_MOD_REGISTRY.csv`. It does **not** create new G0-G8 runtime claims.

| Workshop | Existing QOL decision | Imported conclusion |
|---|---|---|
| 2652506080 Better XP Rates | OPTIONAL_TEST_CN_BLOCKED | keep optional; hard-coded English DLL settings remain the blocker; do not fork while cleaner/native-CN progression options exist |
| 3153737715 Soundproof Walls 2.0 | OPTIONAL_MAJOR_AUDIO_PROFILE_NOT_DEFAULT_QOL | QOL-researched major audio profile; not default QOL |
| 3258325564 Enhanced Medical Operation | OPTIONAL_MAJOR_MEDICAL_PROFILE_CN_BLOCKED | current 1.15.34.1 broad medical overhaul, English-only payload; major isolated profile only |
| 3622045010 JanitorPlus | HOLD_DEFAULT_LOW_VALUE_CN_OVERRIDE | HOLD; root `scr` override plus visible EN/RU content, low incremental value |
| 3646358075 IO Storage | HOLD_DEFAULT_OPTIONAL_MAJOR_SERVER_PROFILE | HOLD default; broad virtual-storage/campaign hooks and normal-SP warning require isolated major profile |
| 3647060108 More Informative Descriptions | HOLD_DEFAULT_CN_BROAD_PATCH_SURFACE | HOLD default; broad description generation/patch surface, overlaps existing item-detail value, no CN |
| 3726361404 In Game Character Customizer | OPTIONAL_MAJOR_COSMETIC_PROFILE_CN_PATCH_HARNESS_PASS_CLIENT_GATE | optional major cosmetic/permission profile; 17-literal CN companion harness passes but actual in-game client acceptance remains |

HOLD here means “not default / not current promotion target”, not permanently rejected. No candidate is removed from the registry.
