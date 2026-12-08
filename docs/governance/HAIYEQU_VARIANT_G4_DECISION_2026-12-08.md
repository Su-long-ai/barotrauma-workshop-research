# Haiyequ carrier variant G4 decision — 2026-12-08

Workshop: `3330701878`

This decision corrects the fleet route's earlier eight-drone assumption without discarding a high-value carrier package.

## Exact active variant: 海夜曲级洋誓歌号

Evidence:
- `projects/fleet_military_2026-12-08/haiyequ_g4_v1/STATIC_LINKED.json`
- `projects/fleet_military_2026-12-08/haiyequ_g4_v1/RUNTIME.json`

Observed on current Barotrauma 1.15.34.1 Windows dedicated server with the military MAIN stack:
- exact selected vessel reached a real campaign round;
- 0 hard runtime errors;
- the selected `海夜曲级洋誓歌号.sub` statically declares **6** `LinkedSubmarine` nodes;
- runtime shows **6 linked entities / 6 loaded linked craft**, all connected to the main submarine;
- all 6 have distinct relative positions;
- the seventh non-main connected submarine in the log is the generated FriendlyNPC/outpost craft, not a carrier drone.

Therefore the current active successor variant is a valid **six-drone** carrier, but it does **not** satisfy an eight-drone claim.

## Same-package repair candidate: 海夜曲护航型无人机母舰

Evidence:
- `projects/fleet_military_2026-12-08/haiyequ_8drone_g4_v2/RUNTIME.json`
- `projects/fleet_military_2026-12-08/haiyequ_8drone_g4_v2/RESULT.json`

Observed:
- exact selected sibling vessel reached a real campaign round;
- **8 linked entities / 8 loaded linked craft / 8 connected craft**;
- **8 distinct relative positions**;
- all linked craft connected to the main submarine;
- 0 hard runtime errors.

Thus the Workshop package itself contains a real eight-drone carrier variant. The repair path is to qualify this sibling variant rather than eliminate the Workshop package.

## Promotion rule

Do not rewrite the currently active `海夜曲级洋誓歌号` as an eight-drone PASS. It remains a six-drone carrier unless the active fleet selection changes.

The eight-drone sibling can replace it only after its own G5 campaign save/reload and G7 lifecycle gates pass; G6, final composition and client-scoped command/GUI/handling acceptance remain separate gates.

No live user configuration or Steam collection is modified by this decision.
