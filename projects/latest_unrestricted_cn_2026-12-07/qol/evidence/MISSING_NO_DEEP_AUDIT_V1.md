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

## Original localization / UX issue

The client warning UI is hard-coded English in the DLL. It includes:
- title `Missing Entity Guard`;
- explanatory network/entity text;
- button `open console`;
- button text containing profanity.

No TextManager localization surface is used for those strings.

A normal XML text support package cannot close this; the route therefore uses a narrowly scoped client-only Harmony transpiler rather than a text Override.

## Current route decision

**OPTIONAL_TEST_STABILITY_CN_PATCH_READY_CLIENT_GATE**.

Reasons to keep:
- potentially high collection-wide stability value;
- narrow exact patch/error scope;
- zero content-definition/Override collision surface.

Promotion blockers:
1. Windows client load and actual missing-entity-event reproduction/fail-soft verification.
2. Verify the QYZ client-only transpiler is loaded after Missing No and replaces all nine warning literals at runtime.
3. Multiplayer regression: confirm non-0/1 client errors still reach vanilla handling.

The isolated profile is `QYZ_TEST_MISSING_NO_QOL_V1.xml`; it now includes `QYZ Missing Entity Guard CN Compat` immediately after Workshop 3716489248.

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

## Current 1.15.34.1 runtime + Kubek 3.5.5 closure

The newest combined staging run is GitHub Actions **47986240136 — PASS** on tested commit `f68d6583065d2e2d664ce668e0a2bfc25217ab3c`.

Three profiles all reached a true `Round started` on Barotrauma **1.15.34.1**:
- `QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml`
- `QYZ_TEST_QOL_STAGING_KUBEK_V1.xml` with current Kubek **3.5.5**
- `QYZ_TEST_MISSING_NO_QOL_V1.xml`

All three had 0 compile/package errors and 0 start rejections.

Artifact:
- `qol-staging-runtime`
- ID **16134812298**
- SHA-256 `94dca7881525f573d6858cc1c9fd931d6dc88cf16235cb9a62c2f7002bd18d62`

The earlier 3.5.4 evidence is historical only. Current Kubek support is 3.5.5 with 309/309 CN keys. The 47986240136 run revalidated the Missing No server profile before the new CN support companion was added; the next runtime pass includes the companion for dependency/materialization regression, while the client-only patch still needs Windows runtime verification.

## QYZ Missing Entity Guard current-client compatibility replacement

A pure XML localization delta is impossible because the warning strings are embedded in the client DLL. The route now has a source-only client compatibility package:

\`local_support/QYZ_MissingEntityGuard_CN_Compat\`

Files:
- \`filelist.xml\`: depends on Workshop 3716489248 and is ordered below the root.
- \`ModConfig.xml\`: one \`Target="Client"\`, \`IsScript="true"\` assembly; no server assembly.
- \`CSharp/Client/Plugin.cs\`: current-client compatibility implementation with an automatic legacy fallback.

### ABI mismatch discovered

The original 1.0.3 client DLL metadata declares \`IAssemblyPlugin\` as \`[Barotrauma]Barotrauma.LuaCs.IAssemblyPlugin\`. The current 1.15.34.1 client \`Barotrauma.dll\` does not define that interface; the current interface is defined by \`LuaCsForBarotraumaPluginClient.dll\`.

An isolated type-load probe against the installed current client assemblies reproduces a \`TypeLoadException\` for the old client plugin. This explains why the previous Dedicated Server PASS was insufficient to claim client compatibility: the server-side assembly can pass while the old client-side assembly still has a stale interface identity.

### Mutually exclusive client paths

The companion checks whether the legacy \`MissingEntityGuard.Client.Plugin\` type is loadable:

1. **Legacy path:** if it is loadable, keep the original fail-soft code and apply the fail-closed 9-literal Chinese warning transpiler.
2. **Current 1.15.34.1 fallback:** if it is not loadable, reimplement the original client behavior against the current LuaCs API:
   - prefix on \`Barotrauma.Networking.GameClient.ReportError\`;
   - transpiler on \`Barotrauma.Networking.ClientEntityEventManager.Read\`;
   - only enum numeric values **0 and 1** are selected;
   - update the missing entity-event sequence and continue the reader after the broken event;
   - preserve diagnostic IDs and the five-second warning throttle;
   - show a Simplified-Chinese warning modal with Chinese buttons;
   - leave all other error values on the vanilla path.

The paths are mutually exclusive, so the original two client methods are not patched twice. The original server DLL is unchanged and remains responsible for the server-side error handling.

### Exact warning-string evidence

ILSpyCmd 11.2.0.10050 found **9/9** expected meaningful \`ldstr\` literals in the current 1.0.3 client DLL:
1. \`Missing Entity Guard\`
2. \`A network entity/event failed to load.\\n\\n\`
3. \`Error: \`
4. \`Expected id: \`
5. \`Event id: \`
6. \`Entity id: \`
7. Full fail-soft explanatory sentence
8. \`open console\`
9. Profane dismiss-button label

The legacy path maps all nine to Simplified Chinese. The current-client fallback builds the same warning directly in Chinese; no XML Override is needed.

### Build and Harmony harness

- Local .NET 8 Release build against the installed Barotrauma 1.15.34.1 client, BarotraumaCore, XNATypes, 0Harmony, FluentResults and current LuaCs client API: **0 errors** (2 dependency-version warnings).
- Current-client Harmony harness: **PASS**.
  - \`LastInitStatus=installed\`;
  - actual \`ClientEntityEventManager.Read\` IL sequence matched by the transpiler: \`LastReadTranspilePatched=true\`;
  - \`GameClient.ReportError\`: **1 prefix** registered;
  - \`ClientEntityEventManager.Read\`: **1 transpiler** registered;
  - after \`Dispose()\`: both patch counts returned to **0/0**.

This verifies source compilation and actual Harmony registration against the current client assemblies without launching or modifying the game. It is not yet an in-game UI/reproduction test. The isolated QOL profile contains the companion immediately after the Workshop root, and the route validator checks its dependency, Client-only IsScript configuration, 9/9 legacy string map, current-client reflection targets and fail-closed behavior.

## Next acceptance

1. Run static route validation and Dedicated staging with the upgraded companion to verify package materialization and dependency closure.
2. When the client is available for isolated testing, confirm LuaCs compiles and loads the script in-game.
3. Trigger a controlled missing-entity/event warning and verify the Chinese modal appears.
4. Verify a non-0/1 error still follows vanilla handling and that disposal/reload removes both patches cleanly.
