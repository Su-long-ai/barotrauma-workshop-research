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
| NG Logger And Optimizations | 3742831029 | diagnostics + targeted item optimizations | DIAGNOSTIC, exact 1.3.5 / 1.15.34.1; metrics-only profile required |
| NG Network Tweaks | 3742709838 | server network tuning | REJECT for 1.15 baseline; exact package still declares 1.12.7.0 |
| Store Optimizer | 3761728882 | NPC store UI/data hotpath | HOLD / unavailable to anonymous SteamCMD in exact sweep; rediscover canonical item before testing |
| Deprecated RenderCulling | 3617553039 | old off-screen render culling | HOLD; archived/unavailable and replaced by Shadow Culling |
| IO Storage | 3646358075 | entity-count reduction by virtual storage | SCOPED OPTIONAL; exact 2.1.2 / 1.15.34.1, broad storage/network Harmony surface |
| Multithread Optimizer PRO | 3643634344 | claimed generic multithreading | REJECT/HOLD; downloaded package declares 1.11.5.0 and internal steamworkshopid differs |
| NeurotraumaOptimization | 3622155470 | Neurotrauma-specific server optimization | HOLD / exact item unavailable to anonymous SteamCMD; only revisit if Neurotrauma enters profile |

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


## Framework / runtime alternatives discovered

| Candidate | Class | Decision |
|---|---|---|
| NewGrafon/LuaCsForBarotraumaEP | server-side LuaCs/runtime performance fork | HOLD / legacy for this target: repository has no 1.15.34.1 sync; README still says hardcoded 30 TPS while current Timing.cs is 60 TPS, and latest substantive upstream sync predates the December 1.15.34.1 release |
| ProjectEP | fork-level Barotrauma runtime | ALTERNATIVE RUNTIME; current branch/package synced to 1.15.34.1 and audited separately |

Framework/runtime replacements are never mixed into ordinary mod A/B conclusions because they change the execution baseline itself.
