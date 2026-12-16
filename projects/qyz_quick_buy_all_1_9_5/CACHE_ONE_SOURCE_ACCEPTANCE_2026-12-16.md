# Native refill fan-out follow-up — 2026-12-16

Code SHA `5ad193a1735781346007a6c2182bf1c4e16f7d29` on [PR #198](https://github.com/Su-long-ai/barotrauma-workshop-research/pull/198); base `2717978966efc4fda12a594dd29b438f7eb82d0c`.

The original 500,000-item native fallback case intermittently warmed several sources for the same objective. One [failed production-path run](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/49623870770/job/152826233512) observed **2168** physical steel against the unchanged **2150** gate, despite satisfying 12 native bots and conserving stock.

The fix walks ranked sources until one really queues a refill or raises the preservation floor, records that single source's pre-refill count, then exits the loop. The remaining candidates are legitimate fallbacks, not simultaneous targets. Refill readiness, native AI acquisition, direct/adaptive prefetch, lease restore and all existing acceptance thresholds are unchanged.

| Verification on the exact code SHA | Evidence |
| --- | --- |
| 11 AI cache scenarios, two independent rounds each | [49751549959](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/49751549959) all green. In the original red case, both rounds peak **2077**; **12/12** native bots obtain steel in each; final logical count **500000**, physical **2000**, zero refill-timeout search resets. Manager bumps fell from 46 in the old failed run to 24 in each replay. [Case artifact](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/49751549959/artifacts/16977371076). |
| Fresh-process Windows campaign persistence | [49752569664](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/49752569664). A nested outpost-inventory marker of **777** virtual items survived stock save-and-quit and two independent verify processes. |
| Five-minute production pure-bump soak, 1,000,000 items/1,000 boxes/12 bots | [49752563964](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/49752563964). **12/12** bots satisfied; **1,000,000** conserved; peak and final physical steel **4112 / 4000**; no refill-timeout search resets. Final minute stayed near **621 MiB** RSS with 21–22 threads on this runner. |

Fast-forwarded the existing PR head only. Its normal [synchronize CI](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/49754110935) is separate. These are headless server results; they do not certify UI, installed graphical client behavior, general in-game FPS, or an actual Workshop release. Installed Workshop Quick Buy remains **1.9.6.2**; this follow-up did not change it or the live client's files.
