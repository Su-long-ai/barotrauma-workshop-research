# Performance exact-package audit summary — 2026-12-08

Source: integration-branch Windows GitHub Actions run 47875843586. All four jobs downloaded exact current Workshop payloads and completed the package/text/decompile scanner successfully.

These are heuristic source/decompile text-hit counts, **not Harmony patch counts** and **not causal evidence** for the user's earlier complete freeze.

| Candidate | Files | DLL | MapEntity.UpdateAll | Item.Update | StartRound | EndRound | ClientWriteIngame | Harmony hits | Parallel hits | Network hits | Lifecycle hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Shadow Culling 3621263586 | 32 | 3 | 0 | 0 | 0 | 0 | 0 | 43 | 0 | 0 | 4 |
| Enhanced Loading 3623124595 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 83 | 0 | 0 | 16 |
| Rebound Guard 3848036735 | 64 | 0 | 0 | 0 | 0 | 0 | 6 | 208 | 30 | 69 | 15 |
| ItemOptimizer 3706355579 | 98 | 0 | 21 | 29 | 5 | 3 | 6 | 236 | 66 | 9 | 36 |

## Integration interpretation

- Shadow Culling remains the most structurally orthogonal baseline candidate in this scan: no named simulation-loop/network targets were found.
- Enhanced Loading also has no named MapEntity/Item/round/network target hit in this scanner; its risk remains transition/lifecycle behavior rather than steady-state simulation ownership.
- Rebound Guard's exact current Workshop package does **not** support the earlier hypothesis that it directly owns MapEntity.UpdateAll or Item.Update. It does expose network, parallel and lifecycle surfaces and ClientWriteIngame-related text, so multiplayer/network A/B remains required.
- ItemOptimizer remains isolated/high-risk: it is the only audited candidate with substantial MapEntity.UpdateAll + Item.Update + round-lifecycle + parallel coverage.
- Rebound Guard and ItemOptimizer share ClientWriteIngame evidence, so the pair remains a conflict-probe route rather than a default stack.
- The previous complete freeze remains unattributed. These results narrow the A/B search space but do not identify a cause.

## Next gates

1. Persist/inspect exact patch methods and priorities from the generated JSON artifacts.
2. Cloud dedicated-server lifecycle smoke for Rebound Guard and ItemOptimizer isolated.
3. Local client repeated load/end/reload A/B for Enhanced Loading.
4. Local render/FPS A/B for Shadow Culling.
5. Multiplayer correction/network A/B for Rebound Guard vs alternative anti-rubberband routes.
