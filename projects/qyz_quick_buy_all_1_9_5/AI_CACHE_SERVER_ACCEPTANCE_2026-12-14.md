# QYZ IO Storage AI Cache Bridge — dedicated-server acceptance

Date: 2026-12-14

Game server: Barotrauma Dedicated Server **1.15.38.1** (`release/dlc-hotfix-1`, revision `3e91b3ac4d`)

IO Storage: Workshop `3646358075`, package version observed during acceptance: **2.2.2**

## Architecture accepted

The production bridge does not maintain its own virtual-inventory database. IO Storage remains authoritative for virtual counts, persistence, condition/quality, networking and mutation finalization.

The bridge observes vanilla player-team bot `AIObjectiveGetItem` demand and performs a bounded L1 prefetch:

`IO Storage virtual slot -> bot ordinary inventory -> vanilla AI continues`

A failed semantic prefetch is removed and restored to its original virtual slot. Unsupported objectives are left untouched.

## Stress fixture

- Submarine: Barsuk
- Bots: 4
- IO Storage carriers: 50 `ItemStorageBox` instances
- Seed: 1,000 virtual steel per carrier
- Logical stress inventory: **50,000 units**
- Stable representation before demand: **49,800 virtual + 200 physical = 50,000**
- Physical steel representation ratio: **200 / 50,000 = 0.4%**
- Real-item growth for the entire stress fixture: about **267–269** items, not 50,000

## Functional / conservation gates

All passed on the isolated real dedicated server:

- four simultaneous exact-item bot requests: 4/4 satisfied;
- tag request (`alloymaterial`) resolved to steel correctly;
- one bot requesting three additional units received all three;
- `ItemFilter = false`: one consume, one removal/restore, then objective rejection memory prevents thrash;
- impossible `TargetCondition`: rejected before consuming virtual stock;
- `checkInventory=false`: no prefetch and no virtual consumption;
- no negative virtual slots;
- final logical inventory remained **exactly 50,000** after every scenario;
- reflection failures: 0;
- spawn queue failures: 0;
- spawn callback failures: 0;
- virtual restore failures: 0.

The extended run performed 9 virtual consumes: 8 valid prefetches + 1 intentionally rejected filter case. The rejected item was restored exactly once, leaving 8 net units in bot inventories and the final total at 50,000.

## Performance gate and spike fix

An initial production-frequency run (`poll=100 ms`, `index=500 ms`) passed all functional/conservation gates but exposed a **136.7806 ms** maximum bot-poll spike when several misses could mutate IO Storage in the same poll.

The bridge was changed to:

- allow at most **one materialization per poll** by default;
- short-circuit unsupported/already-satisfied/rejected objectives before virtual-slot search;
- cache the real-item fallback manager scan for two seconds.

Two full production-frequency restart runs then passed:

| Run | Poll average | Max poll | Max index | Budget deferrals | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| default #1 | 0.821 ms | 74.742 ms | 38.652 ms | 6 | PASS |
| default #2 | 0.753 ms | 66.944 ms | 15.411 ms | 6 | PASS |

Both runs ended at **50,000 logical units**, all functional gates passed, and reflection failures remained 0.

The aggressive earlier run (`poll=50 ms`, `index=100 ms`) also passed with a 0.288 ms average poll and 43.739 ms max poll before the production-frequency spike fix.

## Missing-dependency gate

The isolated server was started with the bridge package enabled while IO Storage and the probe package were disabled.

Observed:

- `IoStorageDetected=false`;
- polls / bot touches / prefetches / index rebuilds: 0;
- `ReflectionFailures=0`;
- `LastError=""`;
- server startup remained normal.

Therefore missing IO Storage is a safe no-op rather than a server failure.

## Acceptance status

**LOCAL DEDICATED SERVER: PASS**

The GitHub workflow `qyz_quick_buy_all_ai_cache_server_acceptance.yml` recreates the server + Workshop dependency from scratch and repeats the stress/behavior gates so these guarantees do not depend on the developer machine.
