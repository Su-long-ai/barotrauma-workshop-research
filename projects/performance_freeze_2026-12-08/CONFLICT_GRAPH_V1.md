# Performance Conflict Graph V1

Legend: HARD = never in default stack; HIGH = isolate before combination; MEDIUM = shared lifecycle/threading or incomplete evidence; LOW = currently orthogonal but still smoke test.

| A | B | Edge | Reason / gate |
|---|---|---|---|
| ItemOptimizer | any other MapEntity.UpdateAll full replacement | HARD | ItemOptimizer takes over the full method and returns false |
| ItemOptimizer | PerformanceEnhancement / ProjectEP | HIGH | external maintainer crash report plus broad performance-rewrite overlap |
| ItemOptimizer | Rebound Guard | HIGH pending S2 | exact Rebound Guard patch graph unknown |
| ItemOptimizer | Shadow Culling | MEDIUM | main surfaces differ, but both execute parallel/client hooks |
| ItemOptimizer | Enhanced Loading | MEDIUM | steady-state vs transition paths differ, but plugin/lifecycle state can interact |
| Rebound Guard | NoMoreRubberbanding | HIGH | both alter anti-rubberband / movement synchronization semantics |
| Shadow Culling | Enhanced Loading | LOW-MEDIUM | primary surfaces differ; validate repeated load -> draw -> end -> reload |
| Shadow Culling | Rebound Guard | LOW-MEDIUM pending S2 | likely orthogonal; Rebound Guard exact code pending |
| Enhanced Loading | Rebound Guard | MEDIUM pending S2 | transition and client/server hooks need package inspection |
| EntityDisableDistance | ItemOptimizer | HARD/HIGH | both suppress or change entity/item update cadence |
| NG Logger optimizations | ItemOptimizer | MEDIUM-HIGH pending S2 | Item.Update instrumentation may perturb or collide with IO instrumentation |

## Safe-combination ladder

P00 Vanilla
-> P01 LuaCs/framework only
-> P02 Shadow Culling
-> P03 Enhanced Loading
-> P04 Rebound Guard
-> P05 baseline trio

Separate ItemOptimizer branch:
I00 LuaCs + ItemOptimizer
-> I01 takeover OFF / vanilla UpdateAll control
-> I02 takeover ON
-> I03 + Shadow Culling
-> I04 + Enhanced Loading
-> I05 + Rebound Guard, conflict probe only

Alternative movement branch:
N00 NoMoreRubberbanding
-> N01 + Shadow Culling
-> N02 + Enhanced Loading
X N03 + Rebound Guard, conflict-only

## Freeze classification

Before attribution, classify a freeze as render-only, main update stall, round-transition stall, worker wait/deadlock, network correction storm, GC pause, or external OS/GPU stall.

The previous complete freeze remains unclassified and unattributed until reproduction captures at least one such marker.
