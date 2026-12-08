# G6 World MAIN V8 evidence import — 2026-12-09

## Scope

This import reuses one already successful **exact-profile** G6 server run. It does not rerun content and it does not claim candidate-specific semantics beyond station-transition compatibility.

The exact profile is `QYZ_WORLD_MAIN_V8`, game version `1.15.34.1`.

## Immutable evidence

- Workflow run: `48142632141`
- Job: `147748139825`
- Source commit: `648fc18a44f819d9fb47d36499328cd5dc6ea5ec`
- Result SHA-256: `828692a3c3ad3e5488ae8e005c7adeaf9a7b27a5761e301428425da7d6e31678`
- Identity SHA-256: `2a20f121abe7579a8786c5b3850e7ae0aaf98a3fb642f00883e57bae83dbb609`
- Exact profile SHA-256: `0cea5e4440cd8180ebf93e88c0a2742316be53fc4ce97fbdf0d0b47f678a6d9d`
- Dedicated-server SHA-256: `a5697fc904e17647ad37a0894f187836ebd786744443b1b8ce9255ec6f13a750`
- Artifact ID: `16205468353`
- Artifact digest: `sha256:977143bdd8d3c0f09a4fd46fc5931f3049a12457f6902e8660135a7a73efcbc3`
- Artifact name: `world-main-v8-g6-648fc18a44f819d9fb47d36499328cd5dc6ea5ec-1`

The acceptance receipt reports `pass=true`, no transition-validation errors and no identity-validation errors. The observed route was A index 25 -> B index 64, clean reload at B index 64, then a real B->C travel round targeting index 36.

## Registry rows imported as PASS_PROFILE

The exact identity receipt contains these Workshop package roots:

| Registry row | Package tree SHA-256 | Why PASS_PROFILE |
|---|---|---|
| `workshop:2518816103` Barotraumatic | `0f881b5ce51b1aec6cf6adb439a6c08ae4be6727cf19a9edca9a8b94a5bda7a3` | Package was enabled and identity-hashed in the passing exact profile. |
| `workshop:2764968387` Enhanced Armaments | `6f3c404ae4910d46688f29897509c3335a553bdedecd4ca31fae874946c5b2e4` | Package was enabled and identity-hashed in the passing exact profile. |
| `workshop:3621263586` Shadow Culling | `d968bcb415a666a6ef9dd49c15e052e8755afd1aa71d98d54502ac6c77569340` | Package was enabled and identity-hashed in the passing exact profile. |
| `workshop:3848036735` Rebound Guard / Performance & Anti-Rubberband | `2523fc91e3a97c112ef91f50c557968245724996c8db9e40160c9e69fc7a7c8c` | Package was enabled and identity-hashed in the passing exact profile. |

Per `SERVER_ACCEPTANCE_GATES.md`, this supports `PASS_PROFILE`, not `PASS_EXACT`: the run proves that the exact combination completed G6, but it does not independently exercise every feature semantic of each package.

## Exclusions

No other current G6-PENDING row is changed by this import. In particular, the remaining seven `world_exploration` G6-PENDING candidates are not members of World MAIN V8 and therefore cannot inherit this receipt.
