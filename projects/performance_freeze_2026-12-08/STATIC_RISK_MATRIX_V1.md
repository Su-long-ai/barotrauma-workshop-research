# Static Risk Matrix V1

Target: Barotrauma 1.15.34.1.

| Candidate | Current evidence | Main patch / behavior surface | Lifecycle / concurrency / network | Risk | Default |
|---|---|---|---|---|---|
| Shadow Culling | S1 current public source | rendering, Submarine.DrawBack and drawing hooks; no MapEntity.UpdateAll or Item.Update hit found | built-in plugin services; client culling parallelism capped at 4 | LOW-MEDIUM | MAIN candidate |
| Enhanced Loading | Workshop/package metadata; public source not yet located | loading transition, level generation decompression, GC/object pressure, temporary FPS uncap | client-side transition-sensitive behavior; currently advertises LuaCs dependency | MEDIUM | MAIN candidate, isolate load/end transitions |
| Rebound Guard / Performance & Anti-Rubberband | current Workshop metadata; public source not yet located | advertised performance + anti-rubberband, client/server | likely movement/network and performance hooks; exact ownership pending package decompile | MEDIUM-HIGH pending S2 | MAIN provisional |
| ItemOptimizer | historical public source targets gameversion 1.12.6.2; exact 1.15 Workshop S2 audit in progress | Prefix takeover of MapEntity.UpdateAll returning false; Item.Update transpilers; many item/component/character patches | Parallel.Invoke; StartRound/EndRound lifecycle; GameServer.ClientWriteIngame transpiler; server perf hooks | HIGH | ISOLATED / OPTIONAL only |
| NoMoreRubberbanding | S1 current public source | GameScreen.Update, Character.Update, Character.UpdateAll, UpdateNetInput and animation hooks | built-in IGameNetwork custom messages; round-start hook | MEDIUM-HIGH | ALTERNATIVE to Rebound Guard |
| PerformanceEnhancement / ProjectEP | Workshop evidence | aggressive core performance rewrite | external maintainer conflict report says ItemOptimizer pairing can crash server | HIGH pair risk | HOLD against IO; independent A/B only |
| EntityDisableDistance | Workshop evidence | pauses distant entity updates | changes simulation cadence; author warning of crash with some mods | HIGH semantic risk | EXPERIMENTAL |
| NG Logger And Optimizations | Workshop evidence; source package pending | diagnostics + event queue health + Item.Update attribution; targeted container/nearby-search optimizations | exact lifetime/patch graph pending | MEDIUM pending S2 | DIAGNOSTIC candidate |

## Interpretation

Risk means interaction and silent semantic divergence risk, not that a mod is defective.

The highest-risk pattern is a Harmony Prefix that returns false for MapEntity.UpdateAll. It inherits responsibility for matching relevant vanilla phases and every mod assumption attached to that phase. A thrown exception can be caught, but an exception fallback does not cover deadlocks, infinite waits, missed lifecycle transitions or silent semantic omissions.

Shadow Culling is a different class: current source concentrates on rendering/draw hooks. It still needs client and worker-thread testing, but its source-level overlap with server simulation-loop ownership is materially smaller.

Enhanced Loading must be tested around repeated campaign load, round start, round end, return-to-lobby and load-unload-load cycles. Steady-state FPS alone cannot clear it.

Rebound Guard and NoMoreRubberbanding are treated as alternatives until package/source evidence proves a safe composition.
