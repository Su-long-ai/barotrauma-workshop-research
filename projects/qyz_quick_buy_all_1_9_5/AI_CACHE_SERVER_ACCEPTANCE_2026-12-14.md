# QYZ IO Storage AI Cache Bridge — Dedicated-server acceptance

Date: 2026-12-14

Game server: Barotrauma Dedicated Server **1.15.38.1** (`release/dlc-hotfix-1`, revision `3e91b3ac4d`)

IO Storage: Workshop `3646358075`, package version observed during acceptance: **2.2.2**

## Accepted production architecture

The bridge does **not** maintain another virtual-inventory database. IO Storage remains authoritative for:

- virtual counts;
- persistence;
- condition and quality;
- network synchronization;
- conservation and virtual mutations.

The production bridge is an AI-facing hot-cache controller only.

When a player-team bot has a vanilla `AIObjectiveGetItem` demand that matches virtual stock, the bridge:

1. matches the objective's identifiers/tags against IO Storage virtual slots;
2. rejects sources outside the bot's own/connected submarine search domain and preserves vanilla team/stealing restrictions;
3. selects up to three nearby legal virtual sources;
4. temporarily raises those source slots' physical preserve floor;
5. asks IO Storage to materialize a small real working set **at the original storage location**;
6. resets the bot's item-search snapshot only when new physical entities were actually queued;
7. stops touching the objective as soon as vanilla AI has selected a real target;
8. lets vanilla AI perform the normal pathfinding, access checks, container interaction and pickup;
9. restores the original preserve bounds after the demand TTL.

The previous direct `virtual slot -> bot inventory` prefetch path is retained only as an explicit diagnostic fallback behind `QYZ_QBA_AI_CACHE_DIRECT_PREFETCH=1`. It is **disabled by default** and is not part of the production release gate.

## Stress fixture

- Submarine: Barsuk
- Bots: 4
- IO Storage carriers: 50 `ItemStorageBox` instances
- Virtual seed: 1,000 steel per carrier
- Logical stress inventory: **50,000 units**
- Stable representation before demand: **49,800 virtual + 200 physical = 50,000**
- At-rest physical representation ratio: **0.4%**
- Test carriers are distributed around the four bots' real working areas rather than piled around one crew member.

Before issuing the four AI demands, the probe marks all pre-existing physical steel items as ignored by those objectives. A production run therefore cannot pass merely by finding the initial 200 physical anchors: newly materialized entities must become visible to vanilla AI.

## Final production-frequency receipt

Acceptance frequency matched production defaults for the hot path:

- poll interval: **100 ms**
- virtual index interval: **500 ms**
- physical preserve floor: **8**
- hot sources per demand: **3**
- direct prefetch: **disabled**
- test-only TTL: **2 s** so lease restoration can be observed quickly (production default remains 30 s)

Final isolated dedicated-server result: **PASS**

| Gate | Result |
| --- | ---: |
| Logical stock before demand | 50,000 |
| Virtual stock before demand | 49,800 |
| Physical steel before demand | 200 |
| Real-item growth for full stress fixture | 269 |
| Maximum physical steel observed | 244 |
| Bots satisfied | 4 / 4 |
| Logical stock after bot pickup | 50,000 |
| Final virtual steel | 49,796 |
| Final physical steel | 200 |
| Bot-held steel from stress fixture | 4 |
| Final logical stock | **50,000** |
| Negative virtual slots | 0 |
| Direct-prefetch successes | 0 |
| Direct virtual consumes | 0 |
| Source preserve bumps | 13 |
| Immediate refill calls / queued | 24 / 24 |
| AI search-snapshot resets | 8 |
| Preserve-bound restores | 13 |
| Reflection failures | 0 |
| Poll average | **0.648 ms** |
| Maximum poll | **49.991 ms** |
| Maximum index rebuild | **21.660 ms** |

The live metrics file after the terminal result reported a 0.634 ms poll average; the acceptance receipt records the slightly more conservative value captured at the PASS transition.

## Functional gates

All production gates passed on the real isolated dedicated server:

- four simultaneous `AIObjectiveGetItem` requests: **4/4 satisfied**;
- newly materialized items became visible after search-snapshot refresh;
- once a real target was chosen, the bridge stopped resetting the objective and vanilla pathing/pickup completed;
- no item was teleported directly into bot inventories;
- no virtual stock was directly consumed by the bridge in production mode;
- source preserve bounds returned to their original value after the demand TTL;
- no negative virtual counts;
- final logical inventory remained **exactly 50,000**;
- reflection failures: 0;
- spawn/queue/callback failures: 0;
- virtual restore failures: 0.

## Source-scope safety gate

A separate virtual source was spawned deliberately outside the player's submarine search domain.

Observed:

- source item: `physicorium`;
- virtual count before demand: **98**;
- virtual count after demand: **98**;
- virtual consume delta: **0**;
- scope rejection was recorded;
- bot did not receive the remote virtual item.

This verifies that the bridge cannot turn an unrelated/off-submarine virtual store into a remote inventory source.

## Repeatability

The final production architecture passed multiple independent real-round runs with different generated levels / round seeds.

Representative independent passes before the final production-frequency receipt:

| Run | Bots | Logical conservation | Physical peak | Poll avg | Max poll | Max index |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| production repeat A | 4/4 | 50,000 | 248 | 0.324 ms | 46.864 ms | 51.249 ms |
| production repeat B | 4/4 | 50,000 | 248 | 0.379 ms | 55.498 ms | 32.034 ms |
| final production-frequency | 4/4 | 50,000 | 244 | 0.648 ms | 49.991 ms | 21.660 ms |

All three used source-side materialization with direct prefetch disabled.

## Diagnostic direct-prefetch fallback

The explicit diagnostic fallback was also exercised after the production-path split.

Its semantic checks continued to work:

- exact item requests;
- tag request;
- multi-item request;
- `ItemFilter` rejection with consume/remove/restore rollback;
- impossible-condition rejection;
- unsupported objective rejection;
- off-submarine source rejection;
- exact logical conservation.

However, isolated diagnostic runs showed a rare maximum poll just above the strict 100 ms diagnostic line (about 101–110 ms). The gate was **not** relaxed. This mode remains disabled by default and is not used by the accepted production path.

## Missing-dependency behavior

The acceptance workflow also starts the bridge without IO Storage enabled.

Expected/accepted behavior:

- `IoStorageDetected=false`;
- no bot polling or cache mutations;
- no index rebuilds;
- no reflection failures;
- normal dedicated-server startup.

Missing IO Storage therefore degrades to a safe no-op rather than a server failure.

## Acceptance status

**LOCAL REAL DEDICATED SERVER: PASS**

The GitHub workflow `.github/workflows/qyz_quick_buy_all_ai_cache_server_acceptance.yml` recreates a fresh dedicated server and IO Storage installation, runs two production-mode real-round stress passes, checks restart repeatability, verifies source-scope isolation and conservation, and verifies the missing-dependency no-op behavior.
