# AI routes V1 — latest / Chinese-first

## Route A — Kubek Advanced AI

- Root: 3822006749 — Advanced AI - Smarter Bots.
- Current public metadata advertises Barotrauma 1.15.34.1 and current 3.4.7+ branch.
- Requires LuaCs with C# enabled.
- Current branch has explicit integration work for Enhanced Armaments and Neurotrauma CS.
- This is the technically preferred current AI route.
- **Chinese status: unresolved.** The known Simplified Chinese patch 3831027736 targets Kubek 3.2.10 / Barotrauma 1.13.5.0 and explicitly warns it must be redone after root updates.

Disposition: **KEEP_IN_COLLECTION / WATCH_CN; do not enable in the Chinese-first default until current Chinese UI/settings coverage exists or local testing shows the remaining English is acceptably small.**

## Route B — 更像队友 AII

- Root: 3761685843.
- Chinese-first fork/rework of Smarter Bot AI - Patched2K.
- Adds/refines restocking, fuel-rod cleanup, pet logic, menus/orders, reactor handoff, equipment management and other automation.
- Requires LuaCs / Luatrauma.
- Last Workshop update: 2026-07-22.
- Current Steam page is flagged incompatible with Barotrauma.
- December comments request an update / DLC compatibility.
- September-November comments contain repeated runtime errors including replenish-inventory loops and ScriptStackOverflowException reports.

Disposition: **DO_NOT_ADD_TO_CURRENT_COLLECTION; keep only in the research/watchlist until the author updates for the current game/DLC and the error reports clear.**

## Other old Smarter Bot branches

Do not use old Smarter Bot / Patched branches merely because they have Chinese or older community familiarity. Prefer a current root with explicit 1.15.34.1 support.

## Global AI rule

Never stack two broad crew-AI overhauls in the default profile. Evaluate one route at a time. Lightweight order/QOL utilities may coexist only after profile-specific testing.
