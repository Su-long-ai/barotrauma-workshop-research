# Global evidence sweep 2 — 2026-12-09

Selective positive-only import into the canonical global registry. Historical route evidence is reused; no runtime test is repeated here.

## Invariants

- B0 remains exactly 23 subscribed / 21 enabled.
- Existing accepted gate states are never downgraded.
- No G6 acceptance is introduced by this sweep.
- Only PASS_EXACT/PASS_PROFILE promotions, CURRENT evidence-import closure, merged evidence paths, and matching refreshed blockers are imported.

## Sources

- fleet/military registry blob: `ec5a4f28262c108ca3a8fcb5f4623209e1b93281`
- performance registry blob: `8675bb8ade07fd7aad643fb5bcc39b63f119756e`
- target registry pre-import blob: `079b74af777fa87b4cee4383e7f8209be679610e`

## Changes

- **Enhanced Armaments** (`2764968387`, NOT_RELEASED) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **Ssparky's Gunnery** (`2895083880`, NOT_RELEASED) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **奇点级Singularity** (`2911269447`, NOT_RELEASED) ← fleet-military: G8_FinalComposition:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **先进装甲AdvancedArmor** (`2964069479`, NOT_RELEASED) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **[LRSS] D-15歼星舰** (`3116931023`, B0_ACTIVE) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **海夜曲级洋誓歌号** (`3330701878`, NOT_RELEASED) ← fleet-military: G8_FinalComposition:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **S.A.F.S** (`3341377109`, NOT_RELEASED) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **星座潜艇（当前选用 Taurus）** (`3724580862`, NOT_RELEASED) ← fleet-military: G8_FinalComposition:PENDING→PASS_PROFILE; EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **Ammo Storage** (`3732248096`, NOT_RELEASED) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **海鲨号MK1** (`3744659028`, NOT_RELEASED) ← fleet-military: G8_FinalComposition:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **NoMoreRubberbanding** (`3818688419`, NOT_RELEASED) ← performance: G7_Lifecycle:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **红晨级重型潜艇（当前选用 红晨T级）** (`3844743799`, NOT_RELEASED) ← fleet-military: G8_FinalComposition:PENDING→PASS_PROFILE; EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **DTV-N（生成 QYZ DTV-N CN Local）** (`3851090051`, NOT_RELEASED) ← fleet-military: G8_FinalComposition:PENDING→PASS_PROFILE; EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
