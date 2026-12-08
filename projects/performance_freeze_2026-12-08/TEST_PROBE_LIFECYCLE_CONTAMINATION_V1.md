# Test Probe Lifecycle Contamination V1

Scope: active local package `__V10_PROBE_SKIPGATE__` found in the user's currently running Windows client profile.

This is a test-harness finding. It does **not** attribute the user's prior complete freeze.

## Exact source behavior

Package:
- name: `__V10 Offscreen Probe SkipGate__`;
- local path: `LocalMods/__V10_PROBE_SKIPGATE__`;
- declares old gameversion `1.13.5.0`;
- contains client C# `SkipLoadingGate.cs`.

The plugin:
- subscribes `GameSettings.OnGameMainHasLoaded += OnGameLoaded`;
- starts coroutine `V10AutoCampaignProbe`;
- reflects into the main menu;
- selects New Game;
- invokes campaign setup `FinishSetup`;
- waits up to 7200 frames for an in-game GameScreen;
- writes `V10_AUTOROUND_STATE.txt`;
- has an empty `Dispose()`.

There is no corresponding event unsubscription.

## Collectible-ALC mechanism reproduction

A standalone .NET control experiment was run outside Barotrauma.

Both arms loaded a collectible plugin assembly, then called `AssemblyLoadContext.Unload()` and repeatedly forced GC.

Control:
- plugin subscribes a long-lived host/runtime static event;
- plugin unsubscribes before unload;
- result: `alc_alive=False`.

Leak-mechanism arm:
- plugin subscribes the same long-lived static event;
- plugin does not unsubscribe;
- result: `alc_alive=True`.

This reproduces the expected strong-reference mechanism: a long-lived static event publisher can keep a collectible plugin assembly/load context alive when the plugin leaves its delegate subscribed.

## Consequence for Barotrauma testing

The active V10 probe is not admissible in a clean client performance/unload profile.

Even if it causes no visible gameplay issue:
- it changes startup/navigation behavior;
- it launches campaign automation;
- it adds a coroutine;
- its static subscription can defeat clean hot unload/reload semantics.

Therefore any client Shadow Culling / Enhanced Loading / Rebound lifecycle or efficacy test must reject a profile containing this package.

## Required cleanup timing

Do not modify the user's currently running Barotrauma process/config.

When the game is no longer running, the next controlled-client preparation should:
1. remove/disable the V10 probe from the active profile;
2. restart the client to eliminate any already-rooted delegate/load context from the current process;
3. validate canonical package membership before measurement.

Removing it from config without restarting the already-running process is insufficient evidence that its previous static delegate has been released.

## Freeze attribution

The previous complete freeze remains **F0 / UNATTRIBUTED**.

This result establishes a lifecycle contamination mechanism for the test probe, not a full-freeze reproduction and not causality for the user's earlier incident.
