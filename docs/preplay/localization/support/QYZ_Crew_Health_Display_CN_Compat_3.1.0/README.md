# QYZ Crew Health Display CN Compat 3.1.0

Client-only Simplified-Chinese compatibility layer for Workshop **3715230190 — Crew Health Display / 船员血量显示**, current root **3.1.0**.

## Scope

The support layer does not replace the original HUD logic. It only translates the exact current Windows-client `ldstr` UI surface after a fail-closed preflight. Installation is idempotently attempted at `PreInitPatching`, `Initialize`, and `OnLoadCompleted`; if the root assembly is not present at an early phase, the shim waits for a later lifecycle phase instead of treating package order as a permanent failure.

- expected visible literals: **38/38**
- target namespace: `CrewHealthDisplayMod.*`
- translation mechanism: Harmony transpiler on only methods/constructors that contain an expected visible literal
- if any expected literal is absent, **no patch is installed**
- if the root assembly is not yet loaded, later lifecycle phases retry; an already-installed Harmony ID is never installed twice
- no changes to Alt+U handling, crew-state tracking, draw/update behavior, settings persistence, Character.Remove, StartRound, save data, or server behavior

The 38 strings cover the settings window, HUD titles, empty-list messages, health-state labels and the settings button. Internal diagnostics/config keys are intentionally not treated as player-facing localization blockers.

## Evidence boundary

Cloud capture on 2026-12-09 re-downloaded Workshop 3715230190 and confirmed:
- root version 3.1.0 / declared game 1.15.33.2;
- exact filelist SHA-256 `e227c718cd2ff41b9b316bdcf20127bf638e70983e6427e135e7fea2bfdd2cd0`;
- current Windows DLL exact IL contains all 38 selected visible literals.

Static/root-IL closure and a fixture Harmony harness are separate from the real Windows LuaCs/UI gate. Promotion still requires the actual client to load the support, render the translated HUD/settings, exercise Alt+U, and verify overlap/performance.
