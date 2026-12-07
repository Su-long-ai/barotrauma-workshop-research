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


## External current-ecosystem additions — 2026-12-08

A current community performance collection exposed several candidates not fully represented in the frozen pool. They are being admitted only to the audit pool, not promoted from collection claims.

| Candidate | Workshop ID | Preliminary class | Gate |
|---|---:|---|---|
| Ben's Performance Base | 3811109891 | integrated client/shared performance stack | exact package audit; Workshop author last says updated to v1.13.5.0, so target-version mismatch is expected |
| Ben's Performance Server - Windows | 3811110261 | modified server executable | HOLD; author page says v1.13.5.0 and it is derived from ProjectEP; no reason to download the 186 MB executable unless base/current compatibility changes |
| Ben's Performance Server - Linux | 3811110582 | modified server executable | HOLD; author page says v1.13.5.0; same rationale as Windows route |
| PacketLossPatched! | 3757511891 | claimed narrow server packet-loss fix | integrity/exact-package audit required; Workshop comments conflict sharply about what the package actually contains |
| Item IO Framework | 2950383008 | entity-count reduction / virtual stacking | scoped architectural candidate; exact package + save/network safety audit required |
| DynamicEuropa Optimized 2 | 3430063294 | DynamicEuropa-specific NPC-count cap | CONDITIONAL scoped candidate only when DynamicEuropa is selected |

### Ben route

Ben's Base claims to integrate ideas from Performance Fix, NG Logger, NG Network Tweaks, ItemOptimizer, ProjectEP, Shadow Culling, RagdollOptimizer and PerformanceEnhancement. That makes it a broad integrated alternative, not something to stack on top of those sources by default.

Its separate Windows/Linux server packages are modified executables. The Workshop author states those server packages were updated to v1.13.5.0 on 2026-11-02. For a 1.15.34.1 target, that is already sufficient to keep them out of the active route unless a newer package/update appears.

### PacketLossPatched integrity gate

The page advertises a narrow packet-loss fix, but multiple Workshop comments allege the package is unrelated content. This is exactly the kind of case where description/community reputation is not evidence. The cloud audit must inspect the actual package file list, contentpackage metadata, source/DLL inventory and target methods before the candidate receives any technical classification.

### Item IO Framework

This is not a generic hotloop optimizer. Its value comes from representing up to many stored items with a much smaller active entity footprint.

That can be high-value for item-heavy submarines, but the author explicitly warns that networking is not well tested and current comments report item-loss/server-panic scenarios. Treat it as a storage architecture feature with save-integrity risk, never as an automatic FPS add-on.

### DynamicEuropa Optimized 2

This is intentionally domain-specific: it caps default outpost NPC counts under DynamicEuropa. It should be owned by the world/DynamicEuropa route and only referenced here as a measured performance mitigation when outpost human count is the bottleneck.


## External ecosystem exact-package first pass

Cloud package sweep 47881663333 materially changed the triage:

### Ben's Performance Base — integrated runtime route, not additive

Exact downloaded package:
- 515 files;
- 15 managed DLLs;
- 10 MapEntity.UpdateAll hits;
- 23 Item.Update hits;
- 14 ClientWriteIngame hits;
- 1773 Harmony-related hits;
- 130 parallel/task/thread hits;
- 161 network hits;
- 167 lifecycle hits;
- 230 concrete patch-declaration hits.

This confirms the Workshop description's broad integrated architecture. Treat it as a self-contained alternative runtime/performance stack. Do not stack it on top of Rebound Guard + Enhanced Loading + Shadow Culling and then interpret the result as evidence for those individual candidates.

### PacketLossPatched! — HOLD on package/claim mismatch

Exact downloaded package:
- 7 files;
- no managed DLL;
- no detected MapEntity/Item/network/Harmony/parallel/lifecycle patch code.

The package therefore does not contain a detectable implementation of the advertised network optimization in the code/script surfaces scanned by the audit. This is a technical claim/content mismatch, not by itself an attribution of malicious intent.

Until the exact package contents can explain a network mechanism, keep it out of all network-performance profiles.

### Item IO Framework — scoped candidate strengthened

Exact package:
- 35 files;
- 6 managed DLLs;
- no MapEntity.UpdateAll or Item.Update takeover;
- 53 Harmony-related hits;
- 7 patch declarations;
- 4 lifecycle hits;
- no generic parallel/network hotpath signature from the scanner.

Combined with current source inspection, this supports keeping it in the scoped entity-count/storage route rather than the global performance stack.

### DynamicEuropa Optimized 2 — conditional narrow mitigation

Exact package:
- 5 files;
- no DLL;
- no MapEntity/Item/Harmony/network/parallel hotpath signature;
- one round-hook textual hit.

This is consistent with a content/configuration-level population reduction rather than an engine optimizer. Keep it owned by the DynamicEuropa/world-content route and only benchmark it when DynamicEuropa is active.
