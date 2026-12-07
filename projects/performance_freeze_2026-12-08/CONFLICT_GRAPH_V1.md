# Performance Conflict Graph V1

Legend:
- HARD — same authority/control point; never default-stack.
- HIGH — substantial semantic/thread/network overlap; isolated conflict profile only.
- MEDIUM — bounded shared lifecycle or secondary overlap.
- LOW — currently orthogonal by source/package evidence, still smoke test.

| A | B | Edge | Exact reason / gate |
|---|---|---|---|
| ItemOptimizer | PerformanceEnhancement | HARD | both can replace/schedule MapEntity.UpdateAll semantics; IO also targets an obsolete 1.12 API |
| ItemOptimizer | ProjectEP | HIGH | IO takeover can bypass ProjectEP fork-level Hull/Gap batching; IO target API absent in ProjectEP 1.15 tree |
| ItemOptimizer | EntityDisableDistance | HIGH | Item.Update suppression/throttling semantics overlap |
| ItemOptimizer | Rebound Guard | HIGH | not UpdateAll-vs-UpdateAll; overlap is server network, ClientWriteIngame, parallel/physics and lifetime |
| ItemOptimizer | Enhanced Loading | MEDIUM | lifecycle/load state plus source-plugin compilation/unload |
| ItemOptimizer | Shadow Culling | MEDIUM | main surfaces differ; shared plugin/client lifetime only |
| PerformanceEnhancement | Shadow Culling | HIGH client probe | PE performs client update/culling scheduling and current package detects foreign UpdateAll; render/update culling interaction must be measured |
| PerformanceEnhancement | Rebound Guard | HIGH | aggressive client scheduler plus RG network/physics/correction paths; no default stacking |
| PerformanceEnhancement | ProjectEP | MEDIUM-HIGH intended companion | Workshop route is intended, but still requires exact client A/B because both are broad runtime/perf changes |
| ProjectEP | Rebound Guard | HIGH experimental | both touch physics/parallel/network/loader; ProjectEP may fallback when it sees Harmony owners, reducing benefit |
| ProjectEP | Shadow Culling | MEDIUM-HIGH | fork changes client rendering/light paths; Shadow Culling patches draw paths |
| ProjectEP | Enhanced Loading | MEDIUM | fork loader/lifecycle changes plus aggressive generation/load patches |
| Rebound Guard | NoMoreRubberbanding | HARD semantic alternative | both own anti-rubberband/movement authority; compare A/B, do not default-stack |
| Rebound Guard | Shadow Culling | LOW-MEDIUM | exact RG has no UpdateAll/Item takeover; primary surfaces differ |
| Rebound Guard | Enhanced Loading | MEDIUM | loader lifetime plus transition/network state |
| Shadow Culling | Enhanced Loading | LOW-MEDIUM | render vs load/generation; repeated load->draw->end->reload gate |
| EntityDisableDistance | Rebound Guard | MEDIUM-HIGH | simulation suppression can alter network/event workload and correction patterns |
| EntityDisableDistance | PerformanceEnhancement | HIGH | both skip/schedule updates; semantic double-throttling risk |
| IO Storage | broad item optimizers | MEDIUM-HIGH | IO Storage reduces/virtualizes item/entity/storage semantics; test before adding Item.Update suppressors |

## Route families

### P — low-interference baseline candidate
P00 Vanilla
-> P01 Framework control
-> P02 Shadow Culling
-> P03 Enhanced Loading
-> P04 Rebound Guard
-> P05 Shadow Culling + Enhanced Loading + Rebound Guard

Each P02/P03/P04 is isolated first. P05 is promoted only if those gates pass.

### I — ItemOptimizer compatibility route
I00 package compile/load/registration = FAILED on current 1.0.30 against 1.15.34.1 (missing MapEntityUpdateInterval, PoweredUpdateInterval, Item.IsLayerHidden).

I01+ are suspended. No performance or conflict A/B is meaningful until a source-compatible ItemOptimizer update/fork exists.

### N — alternate movement route
N00 NoMoreRubberbanding alone
-> N01 + Shadow Culling
-> N02 + Enhanced Loading
X Rebound Guard is mutually exclusive in the default route.

### EP — ProjectEP alternate runtime
EP00 ProjectEP alone
-> EP01 + intended PerformanceEnhancement companion
-> EP02 + Shadow Culling conflict probe
-> EP03 + Rebound Guard fallback/benefit probe

EP results are not mixed into P baseline results because the underlying runtime is different.

## Freeze rule

The previous complete freeze remains unclassified/F0 and unattributed. Conflict edges are risk mechanisms, not causal labels.
