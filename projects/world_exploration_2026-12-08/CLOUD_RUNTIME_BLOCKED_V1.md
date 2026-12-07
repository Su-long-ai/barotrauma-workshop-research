# Cloud runtime validation blocker — dedicated server install

## Status

The world lane attempted three GitHub Actions paths to install the official Barotrauma Dedicated Server before loading any candidate mods.

- Run 47876797969 — **FAILED** during SteamCMD install with `Missing configuration`.
- Run 47877189294 — hardened retry remained stuck at server install and was **CANCELLED**.
- Run 47879197278 — Ubuntu 24.04 + app-info refresh + per-attempt 180 s hard timeout + three attempts still failed to make useful progress and was **CANCELLED**.

No run reached the mod content-loading stage. Therefore **none of these failures is evidence that any Barotrauma mod is incompatible**.

## Already validated independently

The branch already has:
- 22/22 primary Workshop package downloads and semantic audit;
- 26/26 second-wave downloads;
- 19/19 third-wave downloads;
- semantic Override/identifier analysis;
- targeted collision extraction;
- shortlist cross-stack analysis;
- DynamicEuropa bridge comparison;
- Europa Ember reference-safe definition analysis;
- profile dependency/exclusion lint.

## Runtime gates that remain

For New Wrecks + Movable and Sellable Wrecks:
- LuaCs must actually initialize;
- wreck recovery/movement/sale hooks must work;
- normal wreck generation and Thalamus behavior must remain healthy;
- campaign transition and save/reload must work.

For DynamicEuropa / More Content / Europa Ember:
- use disposable campaigns because map/outpost/story generation and save-state semantics cannot be proven statically.

## Policy

Do not start a fourth identical GitHub-hosted SteamCMD server-install attempt. Resume runtime validation only through a materially different path: an already-installed runner/container/cache, an existing game installation, or user-controlled local testing. Static and semantic research continues independently.


## Preloaded Docker detour — invalid as compatibility evidence

Run 47882140919 successfully exercised the Docker workflow itself, but the pulled `yanwk/barotrauma-server:dockerful` image is stale for this project target:
- image creation timestamp: 2025-02-14;
- actual server banner: **Barotrauma Dedicated Server 1.7.7.0**;
- current LuaCs Windows/Linux server patch targets the modern .NET 8 server runtime;
- applying the current LuaCs patch over that old image aborts before content loading with `System.Runtime, Version=8.0.0.0` assembly mismatch.

Therefore run 47882140919 is classified **INVALID_RUNTIME**, not a pass or fail for MAIN V3 / New Wrecks.

A materially different Windows runner path now targets the current Windows dedicated-server depot, which SteamDB shows was updated on 2026-12-02.
