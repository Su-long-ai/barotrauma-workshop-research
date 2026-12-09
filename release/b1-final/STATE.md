# B1 final release pipeline state

## Scope

Single existing private Steam collection `3852311895`; release preparation for revision-13 exact `B1_FINAL` on Barotrauma `1.15.34.1`. This route does not create another collection, change visibility, mutate the live game configuration, or expose private support Workshop IDs.

## Current decision

**BLOCKED / RUNTIME_PASS_PREPARED.** The direct-delivery final composition is SHA-256 `701727a52ff5822389ffa9f72423f01154a461e5dc9d081d2bfdf94db0ba1155`: 47 nodes including Vanilla, 30 active public Workshop entries and 16 active owner-support entries. Steam write authorization remains false.

Revision 13 removes Enhanced Pirates and `QYZ Hostile Military Bridge V1` rather than shipping a CI-only mutation of third-party Workshop bytes. The one-click membership for this candidate is therefore 48 members: 30 active public Workshop items, 16 private owner-support items, and 2 public subscribe-only Required Items. Subscribe-only items are downloaded but not enabled.

## Exact evidence now bound

- Exact no-EP Windows runtime: Actions run `48268602506`, job `148180305252`, tested head `5d4ce329d87267de11eb5a126d9425ef00fbd0ed`.
- Exact 46-package materialization, military G3, and Haiyequ two-cycle lifecycle all passed with zero hard errors.
- Dependency closure is a strict removal-only projection of the prior exact owner-session readback: the Enhanced Pirates / Better Submarine Upgrades cycle disappears and no new Required Item is introduced.
- The 16 surviving private support payloads are an unchanged strict subset of the previously owner-downloaded and per-file-SHA256-verified 17-support ledger. No fresh private ID or payload is claimed.
- The frozen 23-member B0 receipt remains the rollback anchor. The existing Private collection has now been synchronized to the exact 48-member revision-13 target: 25 additions, 0 removals, followed by two independent owner-session readbacks with 48 unique / missing=0 / extra=0 and the same member-set SHA. No game config or visibility change was made.

## Evidence

- Composition: `projects/product_candidate/B1_FINAL_V1.xml`
- Binding: `projects/product_candidate/B1_FINAL_V1_BINDING.json`
- Runtime: `projects/product_candidate/runtime/b1_final_no_ep_v1/RESULT.json`
- Runtime Actions receipt: `projects/product_candidate/runtime/b1_final_no_ep_v1/ACTIONS_RECEIPT.json`
- Public release plan: `release/b1-final/PUBLIC_RELEASE_PLAN.json`
- Dependency closure: `release/b1-final/DEPENDENCY_CLOSURE_PUBLIC.json`
- Owner-support public receipt: `release/b1-final/OWNER_SUPPORT_BINDING_PUBLIC.json`
- B0 rollback receipt: `docs/preplay/collection/B0-final-owner.json`
- Exact collection sync + double readback: `release/b1-final/PREGRAPHICAL_COLLECTION_SYNC_PUBLIC.json`
- Preflight: `python scripts/validate_b1_release_plan.py`

## Remaining blockers

1. Machine-side exact revision-13 G8 closure, including current performance/protocol/G6 evidence and remaining hostile behavior evidence.
2. Owner Windows graphical acceptance of this same `701727a52ff5822389ffa9f72423f01154a461e5dc9d081d2bfdf94db0ba1155` payload.

Collection membership synchronization and its double owner readback are already closed; they are not a remaining READY blocker.

No graphical CLIENT_PASS is claimed by automation.
