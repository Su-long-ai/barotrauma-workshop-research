# Content Package Load Emergency Hotfix Audit V1

Workshop ID: 3846835191  
Package: 内容包加载应急修复 1.0.0  
Declared target: Barotrauma 1.15.33.2  
Observed DLL SHA-256: `0DEC3ACA5F122EEA37D5370774EE7E17E57822A56525F2E67CE7ABD5506887FD`  
Client-only built-in plugin: `BaroMod.PackageLoadHotfixClient`.

This package was discovered as an extra package in the user's noncanonical live client profile.

## Exact implementation

The client DLL was decompiled from the exact local Workshop package.

It obtains the built-in `IHarmonyProvider` and patches the constructor of `DebugConsole.ErrorCatcher` with a Harmony finalizer/transpiler.

The transpiler finds the single registration call:

`NamedEvent<ColoredText>.Register(...)`

and substitutes `PackageLoadHotfix.RegisterCatcher`.

The wrapper first inspects the registration stack. It only installs the filtered listener when that ErrorCatcher was created from:
- a `ContentPackage` constructor;
- `ContentFile.CreateFromXElement`; or
- the `ContentPackage.LoadContentEnumerable` iterator.

For other ErrorCatchers it delegates to the vanilla registration unchanged.

## Exact filtered condition

Only one message is excluded from the **package loader's temporary ErrorCatcher**:

`Failed to wait for finalizers to finish after 5 seconds. Terminating the thread.`

and only when:
- the message is an error;
- the emitting thread is exactly `PluginUnloadVerifier.verifyThread`.

Every other message is forwarded to the original ErrorCatcher callback.

## Why this matters

Official 1.15.34.1 behavior:

1. `PluginUnloadVerifier` tries to force GC/finalizers while checking collectible plugin unload.
2. If `GC.WaitForPendingFinalizers()` does not finish within 5 seconds, the verifier emits the exact error above and interrupts its helper wait thread.
3. Separately, `ContentPackage` construction creates a temporary global DebugConsole ErrorCatcher.
4. Every error observed during that construction window is later appended to that package's `FatalLoadErrors`.

Therefore an asynchronous unload-verifier timeout from an unrelated plugin can race with a new package load and be captured as a fatal error of the package currently being constructed.

The hotfix prevents this specific cross-thread/cross-package error contamination.

## Important diagnostic qualification

The hotfix does **not** suppress the verifier error globally.

`DebugConsole.ThrowError` still emits the error to the console/message system. The wrapper only declines to feed that one message into a package-load ErrorCatcher.

So this is not a generic diagnostic silencer.

It also does not repair the plugin/finalizer that caused the verifier timeout. The underlying unload problem can remain.

## Performance characteristics

No frame/update/network hot path is patched.

The extra work is concentrated in ErrorCatcher registration:
- a stack trace is inspected when relevant catchers are constructed;
- normal per-frame simulation is untouched.

Expected steady-state performance impact is negligible.

## Version/risk surface

The plugin reflects/internal-couples to:
- `DebugConsole.ErrorCatcher`;
- `ContentPackage.LoadContentEnumerable` iterator state machine;
- private/internal `PluginUnloadVerifier.verifyThread`;
- an exact error string.

This is version-fragile by design.

However:
- current 1.15.34.1 official source still has the same verifier message and ErrorCatcher/FatalLoadError mechanism;
- the plugin's Init wraps patch installation in try/catch and calls Dispose/unpatch before rethrowing on setup failure;
- Dispose explicitly calls `Harmony.UnpatchSelf()`.

## Runtime evidence

Historical local ConsoleLogs searched so far contain:
- no occurrence of the exact 5-second finalizer timeout;
- no occurrence of the plugin's Chinese enabled message;
- no saved evidence that the current collection actually requires this hotfix.

The current canonical FULL already passes repeated plugin/content lifecycle gates without it.

## Disposition

**SCOPED COMPATIBILITY — not default performance stack.**

Use only when all are true:
1. an unload-verifier timeout is actually observed;
2. the timeout is shown to contaminate a concurrent/new package load;
3. the underlying plugin unload issue cannot be fixed first.

Do not count it as a performance optimizer.

Do not use it to dismiss or hide the underlying unload warning.

Prior complete freeze remains **F0 / UNATTRIBUTED**.
