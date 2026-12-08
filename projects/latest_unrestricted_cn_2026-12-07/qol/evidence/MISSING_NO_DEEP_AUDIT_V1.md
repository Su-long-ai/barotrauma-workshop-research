# Missing No / Missing Entity Guard deep audit V1

Workshop: **3716489248 — Missing No i dont think so!**

Current payload recovered from the Windows SteamCMD `downloads/` area even though SteamCMD returned the generic `Download item ... failed (Failure)` status.

## Actual current package

- contentpackage: `Missing No i dont think so!`
- modversion: **1.0.3**
- declared gameversion: **1.12.7.0**
- 7 files plus Bin directory entries
- no Barotrauma content definitions or XML Overrides
- `ModConfig.xml` loads two prebuilt assemblies:
  - `MissingEntityGuard.Client.v7.dll` — 13,312 bytes
  - `MissingEntityGuard.Server.v7.dll` — 5,632 bytes

The two DLLs were decompiled locally with ILSpyCmd 11.2.0.10050.

## Client patch scope

Harmony ID: `local.missingentityguard.client`.

Exact targets:
1. Prefix on `GameClient.ReportError(ClientNetError, ushort, ushort, ushort)`.
2. Transpiler on `ClientEntityEventManager.Read(ServerNetSegment, IReadMessage, float)`.

The code does **not** classify all network errors as missing-entity errors. `IsMissingEntityEventError` accepts only enum numeric values **0 or 1**.

For those two errors it:
- records/advances `ClientEntityEventManager.lastReceivedID`;
- queues one warning;
- changes the specific `ReportError -> return false` path in the entity-event reader so the reader continues after the broken event instead of immediately returning.

Other ClientNetError values are not selected by this helper.

## Server patch scope

Harmony ID: `local.missingentityguard.server`.

Exact target:
- Prefix on `GameServer.HandleClientError(IReadMessage, Client)`.

Behavior:
- reads the first error byte;
- if the value is neither 0 nor 1, restores the original bit position and returns **true**, allowing vanilla `HandleClientError` to run;
- only values 0/1 are drained and suppressed;
- draining is bounded to the expected fields and at most five strings for error 1;
- parse failure inside the selected 0/1 path moves to the end of the current message and still suppresses that selected error.

This is therefore a narrow fail-soft network/entity-event intervention, not a blanket catch-all replacement for server error handling.

## Localization / UX blocker

The client warning UI is hard-coded English in the DLL. It includes:
- title `Missing Entity Guard`;
- explanatory network/entity text;
- button `open console`;
- button text containing profanity.

No TextManager localization surface is used for those strings.

A normal XML text support package cannot close this without code-level replacement/forking.

## Current route decision

**OPTIONAL_TEST_STABILITY_CN_BLOCKED**.

Reasons to keep:
- potentially high collection-wide stability value;
- narrow exact patch/error scope;
- zero content-definition/Override collision surface.

Promotion blockers:
1. Barotrauma 1.15.34.1 Dedicated Server load + true round-start.
2. Windows client load and actual missing-entity-event reproduction/fail-soft verification.
3. Decide whether to accept the hard-coded English/profane warning or replace/fork it before Chinese-first default promotion.
4. Multiplayer regression: confirm non-0/1 client errors still reach vanilla handling.

The isolated profile is `QYZ_TEST_MISSING_NO_QOL_V1.xml`.

## Dedicated runtime closure

GitHub Actions **47984162711 — PASS** on tested commit `90ab1dd202fc75e64bec1f9aeb5972fe2ea079e2`.

`QYZ_TEST_MISSING_NO_QOL_V1.xml` on Barotrauma 1.15.34.1:
- server started: **PASS**
- true `Round started`: **PASS**
- compile/package errors: **0**
- start rejections: **0**
- probe error: none

The same run revalidated both recommended staging and recommended staging + Kubek 3.5.4 as PASS.

Artifact:
- `qol-staging-runtime`
- ID **16133934347**
- SHA-256 `5c357f3c4288b64bf3ceb0bc35a90fcc6e61a81a1e14a9b5fed7401dd90bdc44`

This closes package/dependency/server-start/round-start compatibility. It does not exercise the client-side missing-entity warning or prove fail-soft behavior under an actually injected missing entity/event.

Remaining promotion blockers:
1. Windows client load and deliberate missing-entity/event reproduction.
2. Verify non-0/1 errors remain on vanilla handling in a live multiplayer path.
3. Replace or explicitly accept the hard-coded English/profane warning UI before Chinese-first MAIN.
