# Performance Candidate Pool V1

Target: Barotrauma 1.15.34.1.

This pool separates generic performance infrastructure from domain-specific optimizers and diagnostic tools. Presence in the pool is not an endorsement.

| Candidate | Workshop ID | Class | Current route |
|---|---:|---|---|
| Performance & Anti-Rubberband / Rebound Guard | 3848036735 | targeted simulation/network/physics optimization | MAIN candidate; exact package audit |
| Enhanced Loading | 3623124595 | loading/generation/memory | MAIN candidate; transition-isolated |
| Shadow Culling | 3621263586 | client draw/render | MAIN candidate; client-isolated |
| ItemOptimizer | 3706355579 | whole-loop/item/zone/network | HOLD / isolated; package declares 1.12.6.2 |
| NoMoreRubberbanding | 3818688419 | movement synchronization rewrite | ALTERNATIVE network route |
| Performance Fix | 2701251094 | legacy general performance | LEGACY comparison only |
| Barotrauma Performance Enhanced (ProjectEP) | 3629459376 | broad multithread/core rewrite | EXPERIMENTAL / high-interference |
| PerformanceEnhancement | 3618710101 | aggressive client C# optimization | EXPERIMENTAL; source/package audit |
| EntityDisableDistance | 3617551399 | distant-entity simulation suppression | EXPERIMENTAL semantic-risk |
| NetworkTweaks | 3329396988 | legacy server networking constants | LEGACY / network comparison |
| NG Logger And Optimizations | 3742831029 | diagnostics + targeted item optimizations | DIAGNOSTIC candidate; next exact sweep |
| NG Network Tweaks | 3742709838 | server network tuning | NETWORK alternative; next exact sweep |
| Store Optimizer | 3761728882 | NPC store UI/data hotpath | SCOPED OPTIONAL; next exact sweep |
| Deprecated RenderCulling | 3617553039 | old off-screen render culling | HOLD; archived/replaced |
| IO Storage | 3646358075 | entity-count reduction by virtual storage | SCOPED OPTIONAL; architecture-level mitigation |
| Multithread Optimizer PRO | 3643634344 | claimed generic multithreading | HOLD; author later states optimization implementation failed |
| NeurotraumaOptimization | 3622155470 | Neurotrauma-specific server optimization | CONDITIONAL only when Neurotrauma is in profile |

## Route rules

MAIN candidates must be low-interference enough to compose after isolated gates.

ALTERNATIVE candidates solve the same bottleneck or authority problem as another candidate and are A/B compared rather than stacked.

EXPERIMENTAL candidates modify simulation cadence, ownership or threading broadly enough that a clean startup is not sufficient evidence.

DIAGNOSTIC candidates are evaluated first for observation perturbation. A profiler that materially changes Item.Update or network timing cannot be used as a neutral witness without a control.

SCOPED OPTIONAL candidates are preferred over broad global rewrites when the measured bottleneck matches their scope. Example: store UI stalls should prefer Store Optimizer over a whole-simulation optimizer.

HOLD candidates remain downloadable/researchable but do not enter the safe baseline.

## Discovery policy

Continue adding performance-relevant candidates found in:
- the frozen dual-ranking candidate universe;
- dependencies/companions linked from accepted candidates;
- current Workshop collections that contain the known performance ecosystem;
- maintained replacements named by archived candidates.

Do not promote a candidate from description-only evidence. Exact package/source and target-version checks are required.
