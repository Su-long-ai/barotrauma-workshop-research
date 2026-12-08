# Semantic .sub review integration

Authority: localization/subtext-world-2026-12-08 @ a82bb94e641718c559261d9a72fce6b3220bc760.

The broad .sub scanner deliberately over-collects English strings. This integration imports the exact context audit only as a semantic refinement:
- NONPLAYER_ONLY may clear a SUB_TEXT_REVIEW gate.
- PLAYER_VISIBLE_REMAINS keeps the gate and records the exact candidate count.
- Missing semantic evidence falls back to the conservative raw scanner.

No positive translation claim is inferred from metadata filtering. Runtime supports such as ADV Beacon remain independently gated.
