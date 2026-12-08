# QOL Wave10 stability/network audit V1

Scope: targeted stability/network successor pass inside the existing 1,488-candidate universe. No live client configuration was changed.

GitHub Actions evidence:
- current-package audit: **47984680030 — PASS**, 4/4 roots downloaded and parsed;
- exact small-source capture: **47985075648 — PASS**;
- source artifact: `qol-rolling-wave10`, ID **16132764866**, SHA-256 `6361b5941da98607e3380e6132474a1a37b6fe90168475d327bdb9334d73ebdf`.

All four current packages have zero Barotrauma content definitions/Overrides.

## 2807566753 — Dont Open Debug Console On Errors

Current package:
- 1.0.6 / game 1.15.33.2
- five files
- no DLLs
- one client Lua patch surface
- three registered dummy item XML files are empty

Exact code patches only `Barotrauma.DebugConsole.ThrowError`, Before and After, for the signature:
`String, Exception, ContentPackage, Assembly, Boolean, Boolean`.

Semantics:
1. server exits immediately;
2. if `createMessageBox` is true, the patch does nothing;
3. otherwise it records whether the debug console was already open;
4. after the vanilla error routine, it closes the console only when it had been closed before the error;
5. if the user had the console open already, it remains open.

The mod does **not** suppress the error, change exception handling, rewrite the error text, or swallow the message-box path. It only prevents the debug console from being forced open as a side effect of an error.

Chinese surface:
- no user-facing custom prose;
- no localization package required.

Decision: **OPTIONAL_TEST_NEAR_MAIN_CLIENT_ONLY**.

Remaining gate:
- Windows client error-trigger smoke: verify the error still logs, message-box behavior is unchanged, and a previously-closed console remains closed.
- Keep out of recommended staging until that client behavior is observed once.

## 3462357985 — Don't Crash

Current package:
- 1.1.0 / game 1.15.33.2
- 37 files / six platform DLLs
- shipped full C# source
- zero content definitions/Overrides

This is not equivalent to Missing No.

Exact broad patch model:
- client Harmony finalizers on `GameMain.Update` and `GameMain.Draw`;
- server Harmony finalizer on `GameServer.Update`;
- client also patches `GUI.Update` and `DebugConsole.IsCommandPermitted`;
- adds diagnostic commands and a custom error overlay.

Finalizer behavior:
- when Update/Draw throws, the client calls simplified replacement Update/Draw paths;
- `ReportMethodState` records the exception and returns a health-state flag;
- until the state becomes `Dead`, finalizers return `null`, suppressing the original exception;
- health is tracked over a 100-slot exception queue, with alarming/critical thresholds at 50%/80%;
- only a fully saturated error queue enters `Dead`/quarantine; the server then unpatches protection.

This can deliberately keep a partially-failed lifecycle running after arbitrary Update/Draw/Server.Update exceptions. That is a much broader failure model than Missing No's two explicit network/entity-event error values.

Decision: **HOLD_DEFAULT_BROAD_EXCEPTION_SUPPRESSION**.

Reason: broad exception swallowing can mask corrupted game state and makes attribution of freezes/desyncs harder. Retain only as an emergency/diagnostic experiment, never in the default QOL or anti-freeze stack.

## 3329396988 — NetworkTweaks

Current package:
- 1.3 / game 1.5.9.2
- two files
- one server Lua file, no hooks, no content definitions/Overrides

Exact source globally assigns:
- `NetConfig.MaxHealthUpdateInterval = 0`
- `LowPrioCharacterPositionUpdateInterval = 0`
- `MaxEventPacketsPerUpdate = 8`
- `RoundStartSyncDuration = 60`
- `EventRemovalTime = 20`
- `OldReceivedEventKickTime = 30`
- `OldEventKickTime = 50`
- `SparseHullUpdateInterval = 0.5`
- `HullUpdateInterval = 0.1`

It also makes `ServerSettings.MinimumMidRoundSyncTimeout` accessible and changes it from 10 to 100 when still at the vanilla value.

Decision: **HOLD_DEFAULT_GLOBAL_NETWORK_POLICY**.

Reason: this is a global network-tuning policy, not a narrow QOL patch. It overlaps the performance/network ownership already held by the ReboundGuard route and is declared against a very old game version. Any future use belongs an isolated network A/B profile with metrics, not the default QOL stack.

## 2658872348 — Disconnect Kill And Stun Remover

Current package:
- 1.0.1 / game 1.0.13.2
- two files
- exact Lua logic: `Game.DisableDisconnectCharacter(true)`

Decision: **OPTIONAL_MP_SEMANTICS_LEGACY**.

The code surface is tiny, but it intentionally changes multiplayer disconnect character semantics and is declared against an old game version. Keep as an explicit multiplayer behavior option, not default single-player/campaign QOL.

## Comparison with Missing No

The stability candidates now have a clear risk ordering:

1. **Dont Open Debug Console On Errors** — presentation-only side-effect suppression; strongest low-interference candidate.
2. **Missing No** — narrow fail-soft for two explicit missing-entity/event error values; high stability upside but client warning localization/reproduction remains.
3. **Disconnect Kill And Stun Remover** — tiny code, but changes gameplay/disconnect semantics.
4. **NetworkTweaks** — global network timing/policy replacement.
5. **Don't Crash** — broad lifecycle exception swallowing; default HOLD.

This ordering is based on actual current package/source behavior, not titles or Workshop descriptions.
