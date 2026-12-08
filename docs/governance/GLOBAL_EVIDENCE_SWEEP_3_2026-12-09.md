# Global evidence sweep 3 — 2026-12-09

Rebased positive-only migration from route registries into the current canonical global registry. No runtime was repeated.

- Base main: `8cacaa63b0b9bf595bc8761998da43ea2088eff4`
- performance registry blob: `bbe26c4a38d789efae267551f4cd369cce8c5647`
- fleet/military registry blob: `bd0b58df9b83df7281cd0574763e4b8981f2a1f9`
- canonical registry pre-import blob: `d70fe69095abf720dcfe8594897465242d798a67`
- B0 remains exactly 23 subscribed / 21 enabled.
- No B0 G0-G8 or ClientGate field changes.
- Existing accepted states and the Crew Health support row merged in #97 are preserved.
- Level Catchup Crew G3 remains deliberately unimported because its cited evidence/blocker do not justify the branch-side PASS.

- **Enhanced Armaments** (`2764968387`) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT
- **Ssparky's Gunnery** (`2895083880`) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT
- **先进装甲AdvancedArmor** (`2964069479`) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT
- **S.A.F.S** (`3341377109`) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT
- **Shadow Culling** (`3621263586`) ← performance: G5_Campaign:PENDING→PASS_PROFILE
- **Ammo Storage** (`3732248096`) ← fleet-military: EvidenceImportState:IMPORTED_PARTIAL→CURRENT
- **NoMoreRubberbanding** (`3818688419`) ← performance: G5_Campaign:PENDING→PASS_PROFILE; G7_Lifecycle:PENDING→PASS_PROFILE
- **Rebound Guard** (`3848036735`) ← performance: G5_Campaign:PENDING→PASS_PROFILE
