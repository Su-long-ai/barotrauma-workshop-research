# QYZ Missing Entity Guard CN Compat

Client compatibility companion for Workshop **3716489248 — Missing No i dont think so!**.

## Why this exists

The Workshop client DLL was compiled against the old `Barotrauma.LuaCs.IAssemblyPlugin` identity inside `Barotrauma.dll`. On the current 1.15.34.1 client, that plugin interface is provided by `LuaCsForBarotraumaPluginClient.dll`, not the game assembly. The old client assembly therefore cannot be treated as client-compatible just because the original server DLL passes Dedicated Server startup.

## Current client implementation

This package is one client-only `IsScript=true` LuaCs assembly and has two mutually exclusive paths:

1. If the legacy `MissingEntityGuard.Client.Plugin` type is loadable, it leaves the original fail-soft logic in charge and applies a fail-closed 9-literal Chinese warning transpiler.
2. If the legacy type is not loadable (the current 1.15.34.1 compatibility path), it reimplements the original client behavior against the current LuaCs API:
   - prefix on `Barotrauma.Networking.GameClient.ReportError`;
   - transpiler on `Barotrauma.Networking.ClientEntityEventManager.Read`;
   - only network error enum values 0 and 1 are selected;
   - advances the missing event sequence and lets the reader continue;
   - displays the original diagnostic IDs in a Simplified-Chinese warning modal;
   - leaves all other error values on the vanilla path.

The legacy and replacement paths are mutually exclusive, so the same two network methods are not patched twice.

The companion does not replace the original server DLL, add content definitions/Overrides, or modify save data. It must load after the Workshop root and is included only in `QYZ_TEST_MISSING_NO_QOL_V1.xml`.

## Verification

- Local .NET 8 Release compile against current Barotrauma 1.15.34.1 client, 0Harmony, BarotraumaCore, XNATypes and LuaCs client API: **0 errors** (2 dependency-version warnings).
- Current-client Harmony harness: **PASS**.
  - plugin initialization: `installed`;
  - original Read IL sequence matched by transpiler: `true`;
  - `GameClient.ReportError`: 1 prefix registered;
  - `ClientEntityEventManager.Read`: 1 transpiler registered;
  - `Dispose()`: both patches removed (0/0).
- This is assembly-level compatibility verification, not yet an in-game UI/reproduction test.
