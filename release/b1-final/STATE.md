# B1 final release pipeline state

## Scope

Single existing private Steam collection `3852311895`; release preparation for the exact `B1_FINAL` candidate only, Barotrauma `1.15.34.1`. This route does not create another collection, change visibility, mutate the live game configuration, or expose private support Workshop IDs.

## Current decision

**BLOCKED / RUNTIME_PASS_PREPARED.** The exact final composition remains SHA-256 `467437a65ae4d273f546e47115a7527f94b2e18d60c7e3ff5511b656ff77bcfa`: 49 nodes including Vanilla, 31 active public Workshop entries and 17 active local-support entries. Steam write authorization remains false.

The release-side dependency and owner-support blockers are now closed exactly. A released one-click membership for this exact candidate requires 51 collection members: 31 active public Workshop items, 17 private owner support items, and 3 public subscribe-only Required Items. Subscribe-only items are not enabled.

## Completed this round

- Bound and recursively read the Required Items graph for all 31 public active roots through Steamworks. The closure reaches 34 public items total and has exactly 3 subscribe-only members.
- Bound all 17 local-support slots to owner/private Workshop payloads without exposing their IDs publicly.
- For the 11 supports added by B1, downloaded owner payloads without subscribing and compared recursive filenames plus per-file SHA-256 against the selected source package: 11/11 exact.
- Rejected a stale Enhanced Armaments support payload after detecting an internal 1.46/required-1.45 mismatch, then prepared and verified an exact 1.45 owner payload instead.
- Re-read the existing collection after support preparation and confirmed it is still the exact 23-member B0 set. No B1 collection membership was written early.
- Ingested the exact-final runtime receipt for the same composition hash: 31 Workshop + 17 Local packages, successful Actions receipt, zero hard errors, lifecycle coverage, and campaign-save submarine identity confirmation.
- The fail-closed validator now requires the public dependency, owner-support, and exact-runtime receipts when those gates claim `PASS_EXACT`.

## Evidence

- Composition: `projects/product_candidate/B1_FINAL_V1.xml`
- Binding: `projects/product_candidate/B1_FINAL_V1_BINDING.json`
- Public release plan: `release/b1-final/PUBLIC_RELEASE_PLAN.json`
- Dependency closure: `release/b1-final/DEPENDENCY_CLOSURE_PUBLIC.json`
- Owner-support public receipt: `release/b1-final/OWNER_SUPPORT_BINDING_PUBLIC.json`
- B0 rollback receipt: `docs/preplay/collection/B0-final-owner.json`
- B0 payload lock: `docs/preplay/collection/B0-public-payload-lock.json`
- Preflight: `python scripts/validate_b1_release_plan.py`
- Focused tests: `python -m unittest scripts.tests.test_validate_b1_release_plan`

## Remaining blockers

1. Exact-final Windows graphical client acceptance for this same composition hash.
2. Exact-final G8 receipt for this same composition hash.
3. Owner collection double-readback after the READY-gated update of the original private collection.

## Next actions

Continue following the exact B1 hash and ingest runtime/client/G8 receipts as they land. If the composition hash changes, dependency and support receipts must be re-bound before release. When the product target reaches READY with all exact-final evidence, update only the original private collection, then capture two independent owner readbacks and preserve the frozen B0 hashes as the rollback anchor.
