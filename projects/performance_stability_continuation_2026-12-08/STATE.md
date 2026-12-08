# Performance + stability continuation state

Branch: `performance/stability-continuation-2026-12-08`  
Base: `main@0e4b0919ab52dd92f912f49d01b7cf62c5f895ba` when this continuation lane was created.

## Authoritative split

The detailed performance research remains on `performance/freeze-diagnostics-2026-12-08`. This continuation lane imports only evidence that survives the current global G0-G8 semantics and the current released-composition identity.

Current released B0 is **not** the older performance-lane default trio:
- released performance membership: Enhanced Loading `3623124595` only;
- Rebound Guard `3848036735`: researched, explicitly not in B0;
- Shadow Culling `3621263586`: researched, not in B0;
- QYZ Enhanced Loading Exception Cleanup: verified support candidate, not in B0.

Pinned B0 identity:
- profile SHA-256: `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`;
- semantic profile SHA-256: `cc1a36e0b628679409451fe073279e7be146d76e38dab97720e33adcd2fb9fed`;
- owner full-target SHA: `0c16f9e37264bfa714b3d18cbfe44203c7f578c49f9ae4e6aba8a71bd327541f`;
- owner Steam-order SHA: `ff850581099c9f6575004e00549664febb7de34c8719b657a8e7144f5f8e564c`.

Machine receipt: `CURRENT_MAIN_COMPOSITION_RECEIPT.json`.
Old CORE/FULL/COMBAT/FLEET performance-composition success does not silently transfer G8 to B0.

## Inherited route evidence

- Rebound Guard 0.4.17: exact load/round/lifecycle clear; 8/32 protocol smoke clear; 32-client efficacy A/B and parallel-path isolation preserved as route evidence.
- Enhanced Loading 2.2: exact load/round/lifecycle clear; fixed-seed semantic equivalence clear; exception cleanup defect reproduced.
- QYZ Enhanced Loading Exception Cleanup: exception-only finalizer independently verified to restore the exact pre-generation GC latency mode while preserving the original exception.
- Shadow Culling 3.2.3: server inclusion/lifecycle evidence exists; graphical correctness/FPS/unload remain LOCAL_GATE.
- ItemOptimizer 1.0.30: exact current-package API compile failure; BLOCKED for 1.15.34.1; explicitly non-causal for the historical freeze.
- NoMoreRubberbanding 0.3.2: alternative route; never default-stack with Rebound without an explicit comparison.
- NG Logger 1.3.5: diagnostic only; default configuration is not a neutral witness.

## Registry import

`docs/governance/GLOBAL_MOD_REGISTRY.csv` now contains current evidence mappings for:
- Enhanced Loading;
- Rebound Guard;
- Shadow Culling;
- ItemOptimizer;
- NoMoreRubberbanding;
- NG Logger;
- QYZ Enhanced Loading Exception Cleanup.

This lane additionally requires G5 for final performance candidates. That is intentionally stricter than the repository minimum performance applicability rule.

Current G5:
- Enhanced Loading: `PASS_PROFILE` from exact released-B0 Windows save/reload evidence, including second-process reopening of the same archived save bytes on Bastion F and D-15 with Enhanced Loading server marker present.
- Shadow / Rebound / NoMoreRubberbanding / QYZ cleanup: `PENDING`.
- ItemOptimizer: `BLOCKED`.

Current G6:
- Shadow / Enhanced / Rebound / NoMoreRubberbanding: `PENDING`.
- No candidate is allowed a G6 pass without a machine-readable A->B->C receipt.

## Machine gates landed and passing

- freeze witness gate: PASS;
- current-release performance composition gate: PASS;
- performance G5 persistence receipt gate: PASS;
- performance G6 receipt gate: PASS as a validator, with zero forged receipts and four candidates explicitly pending.

G5 validator output:
`PASS: 1 performance G5 receipt(s); pending=4`
`PENDING: workshop:3621263586,workshop:3848036735,workshop:3818688419,support:qyz-enhanced-loading-exception-cleanup`

G6 validator output:
`PASS: 0 performance G6 receipt file(s); pending=4`
`PENDING: workshop:3621263586,workshop:3623124595,workshop:3848036735,workshop:3818688419`

## Freeze attribution

Historical complete freeze remains **F0 / UNATTRIBUTED**.

`scripts/validate_freeze_witness.py` blocks a CAUSAL promotion unless either:
1. a single-change A/B/A reproduces (A yes, B no, A2 yes), or
2. captured thread stack / hang dump / last-progress evidence directly identifies a candidate path.

Compile incompatibility, shared hotpath ownership, Workshop reports, benchmark regressions, or one-off non-reproduction are not causal evidence.

## Active cloud reruns

The following existing heavy route workflows were re-dispatched on `performance/freeze-diagnostics-2026-12-08@953119f6f6b1564c1c8550c2dc9a798cdac4247a`:
- FULL Rebound lifecycle;
- Rebound 8/32 protocol clients;
- Enhanced Loading fixed-seed generation equivalence;
- Rebound parallel-path isolation.

These runs refresh route evidence only. They cannot upgrade current B0 G8 by themselves.

## Next execution queue

1. Finish/inspect the four re-dispatched heavy route workflows and classify any failure as infra, gate, or candidate evidence.
2. Build a current-composition G6 runner that emits the new receipt format: A->B->C, same-save second-process reload, exact hashes, state preservation, CPU/RAM/thread/task samples and responsive barriers.
3. Add sustained-run/high-load receipts for cross-route compositions as hostile ecology, fleet/drone, military and QOL final membership changes.
4. Re-run 8/32 protocol and lifecycle gates on the exact final composition after membership/order drift.
5. Keep Shadow graphical measurements LOCAL_GATE and never infer freeze causality from FPS/render results alone.


## Fresh route rerun receipt

Run `48096951343` / commit `ea995337c8ebc8544c9e2a2477685fad8339b050` completed successfully on the performance research lane.

Receipt facts:
- exact research FULL profile SHA-256 `cecb788b526f693b585d10e9963dc1eec41bb117758fe6d6bea99dd59346da91`;
- 2 real Round starts, 2 EndRound, 2 post-EndRound `No level loaded` confirmations;
- responsive command barriers before/after both cycles;
- zero material errors;
- Rebound report present after both starts;
- 18 installed paths and the same 3 known Lua/LuaCs fail-closed paths.

Classification: fresh G7/lifecycle route evidence. It is **not** current-B0 G8 because the profile identity differs from B0.
