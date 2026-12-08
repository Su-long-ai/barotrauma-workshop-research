# QYZ Missing Entity Guard CN Compat

Client-only localization companion for Workshop **3716489248 — Missing No i dont think so!**.

- Targets the current 1.0.3 client plugin type `MissingEntityGuard.Client.Plugin`, method `ShowWarning`.
- Replaces nine hard-coded warning-modal string literals with Simplified Chinese.
- Keeps the original warning dialog, buttons, diagnostics, throttling and all network/error-handling behavior unchanged.
- Uses a fail-closed transpiler: if the expected nine literals do not all match, it leaves the original method unchanged rather than partially translating an upstream-drifted UI.
- No server assembly, XML content definitions, Override wrappers, or save-data changes.

Load this package **after** Missing No. It is only included in the isolated `QYZ_TEST_MISSING_NO_QOL_V1.xml` profile; it is not part of recommended default staging.

Local compile evidence: Barotrauma 1.15.34.1 client assemblies + current LuaCs client API, .NET 8, Release build PASS (0 errors).
