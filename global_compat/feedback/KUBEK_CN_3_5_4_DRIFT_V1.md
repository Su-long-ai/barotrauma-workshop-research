# Cross-route blocker: Advanced AI / Kubek CN binding drift

Status: OPEN  
Detected by: global cross-route Workshop content audit  
Affected combinations: FULL, COMBAT

## Evidence

- Workshop root: Advanced AI - Smarter Bots, Workshop 3822006749
- Current downloaded root modversion: 3.5.4
- Current gameversion declaration: 1.15.34.1
- Global profile local support: QYZ Kubek CN Full 3.5.2
- The accepted global baseline snapshot predates the live 3.5.4 root.
- Current Windows composed FULL and COMBAT compile + Dedicated Server startup both pass, so this is not a compile/runtime-start incompatibility.
- The blocker is Chinese closure/version binding: 3.5.2 local support has not yet been revalidated against 3.5.4.

## Required closure

1. Diff 3.5.2/accepted source assumptions against current 3.5.4 player-visible XML/Lua/C# text.
2. Verify that the local full-CN overlay still targets all keys/literals without behavior changes.
3. Rebuild or rebind the local support package to 3.5.4 if needed.
4. Run localization coverage plus composed Windows/round-start regression.
5. Only then clear TRANSLATION_BINDING_UNREVALIDATED_DRIFT for FULL/COMBAT.

This blocker must not be silently downgraded merely because the server compiles.
