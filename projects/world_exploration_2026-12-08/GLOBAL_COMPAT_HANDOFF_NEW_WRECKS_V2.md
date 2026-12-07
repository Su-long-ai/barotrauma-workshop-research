# Global compatibility handoff — New Wrecks V2

Root: 2184257427 New Wrecks.  
World profile: `QYZ_WORLD_MAIN_READY_V5.xml`.

The old visible-text blocker is now **support-closed**, but the original .sub bytes intentionally remain unchanged.

## Why raw .sub scanning alone is no longer sufficient

The world lane uses two game-native/runtime mechanisms:
- wreck descriptions: native `Submarine.Description.<internal name>` localization keys;
- ItemLabel literals: exact LuaCs replacement scoped by submarine internal name + exact original label string.

This avoids redistributing or rewriting New Wrecks .sub files and avoids touching internal entity identifiers.

Therefore a scanner that only checks whether English still exists inside the source .sub will continue to report false unresolved blockers even when the selected profile is Chinese at runtime.

## Current evidence

Run 47894890045:
- 10/10 unique wreck description keys;
- 26/26 confirmed high-value ItemLabel mappings;
- exact submarine-name scope;
- roundStart + item.created hooks;
- Dedicated Server 1.15.34.1;
- Workshop LuaCs loaded;
- support script loaded;
- New Wrecks loaded;
- M&S C# assembly compiled;
- zero severe errors.

Run 47894775539:
- fresh campaign created;
- initial campaign round started and ended;
- support roundStart hook executed;
- campaign remained active;
- qyz-world-ci.save created, 82,522 bytes;
- SHA-256 D5ECA2D4C05D3AE3969D8E348AD94A4AF3561E31775D2EA1A43D5C469F1A786C.

The initial campaign round did not instantiate a mapped New Wrecks target, so `patched ItemLabel count=0` is not a translation failure. A deterministic multi-seed real-wreck generation matrix is running separately.

## Requested global-matrix treatment

When `QYZ New Wrecks CN Runtime 1.0` is enabled:
1. resolve the listed description blockers through native text keys;
2. resolve the listed ItemLabel blockers through the exact runtime mapping;
3. do not require removal of raw English from source .sub files;
4. retain a narrower runtime evidence gate until a mapped New Wrecks target is observed with a positive label hit;
5. do not mark internal entity names as user-visible translation failures.

Machine-readable resolver data:
`NEW_WRECKS_VISIBLE_TEXT_CLOSURE_V1.json`.
