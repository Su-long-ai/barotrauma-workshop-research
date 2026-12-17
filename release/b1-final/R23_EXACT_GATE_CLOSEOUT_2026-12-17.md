# R21 / R23 exact gate closeout — 2026-12-17

Do not infer the live composition from the original pull-request title/body. [PR #198](https://github.com/Su-long-ai/barotrauma-workshop-research/pull/198) still describes the R21 increment (IO Storage and its AI Cache Bridge), but the exact plan at source `5ad193a1735781346007a6c2182bf1c4e16f7d29` is **R23**, `1bafb8159094f9dcafa9023fce6703c156ef96b0882b05875bfb667ec75f2251`, with **27 public roots + 14 local supports (42 nodes including Vanilla)**. No changes to subscriptions, Workshop, private support permissions, PR readiness, or merge/release were made.

## What is verified, and which version

- The dedicated-server component suite on exactly `5ad193a` is green ([run](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/49754110935)): it is not the whole PR or R23 release gate.
- Historical canonical R23 on **game 1.15.38.1** has dependency closure, [runtime/SP1](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/49556508754), and [graphical client receipt](R23_WINDOWS_CLIENT_PUBLIC.json) with **Quick Buy 1.9.6.2**. That client receipt is not acceptance of QBA 1.9.6.3, nor proof of later changed support DLL bytes.
- Direct read-only check of the existing Quick Buy Workshop download again reported **1.9.6.2**. The source package on the PR is **1.9.6.3**; no publication or matching graphical acceptance was inferred.
- The current installation now has **game 1.15.40.0**. Starting the new dedicated server with the old staged LuaCs produced a stock-wrapper patch failure before Lua probes could execute; the current Workshop download identifies **LuaCs 1.0.125 / game 1.15.40.0**. This version change requires separate evidence as needed; do not relabel the old R23 runtime, SP1 or client receipts as current.

## QBA 1.9.6.3 build on the current game

Using the exact `5ad193a` source and the current **1.15.40.0** client/server assemblies, the production Runtime, HotLoader, the separate client-acceptance fixture, and the cache bridge all compiled successfully. Five named pure test suites (V18 logistics, V19 sell, fuzz, V195 legacy classifier, LuaCs invocation shape) also completed with exit code 0. DedicatedServer reference executable SHA256: `835c3c94dc9a0f0e492d464e1007105696cbbf7ba9c3c01b0ee91285b20ef484`. No graphical client or live save was opened. A clean compile does not validate Harmony behavior in a graphical process or authorize publishing.

## Narrow maintenance proved independently

The [gate repair](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/0847fe9807547b36c4315d95ebd999cf52d46d27) removes the R20-only fixed count of 26, but requires the release plan's accepted byte lock and still checks the exact revision, composition hash, count and order before downloading. Release tests now verify fail-closed missing evidence instead of assuming a listed historical blocker can never be resolved. **22 tests** passed with exact PR-head fixtures; the R23 plan remained not ready. The [Windows verifier run](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/50067741288) passed all six byte-lock unit tests, then intentionally failed closed because no exact R23 byte lock had been accepted. It did not continue to the download. This is the expected blocked result, not byte drift on the actual R23 payload.

## Still open

The release plan still requires the accepted exact public byte lock, owner/private support binding, exact G8 and independent owner double readback. The product validator also compares the open PR to R20 and expects one product revision per PR; its R21/R22/R23 composition history must be reconciled without bypassing that policy. The branch containing this note repairs tooling only and does not change release state or the original PR head.

The exact **QBA 1.9.6.3 graphical client** check is separate: validate loading the candidate, the real station purchase path (including ammo reserve and virtual inventory), and save/reload in a disposable campaign when running a graphical client is allowed. No live game or live save was used in this turn.
