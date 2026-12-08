# G6 World MAIN V8 evidence import — 2026-12-09

This is evidence reuse, not a rerun. The successful exact-profile station-transition receipt came from World MAIN V8.

- Run: `48142632141`
- Job: `147748139825`
- Source commit: `648fc18a44f819d9fb47d36499328cd5dc6ea5ec`
- Game: `1.15.34.1`
- Profile SHA-256: `0cea5e4440cd8180ebf93e88c0a2742316be53fc4ce97fbdf0d0b47f678a6d9d`
- RESULT SHA-256: `828692a3c3ad3e5488ae8e005c7adeaf9a7b27a5761e301428425da7d6e31678`
- IDENTITY SHA-256: `2a20f121abe7579a8786c5b3850e7ae0aaf98a3fb642f00883e57bae83dbb609`
- Dedicated server SHA-256: `a5697fc904e17647ad37a0894f187836ebd786744443b1b8ce9255ec6f13a750`
- Artifact: `16205468353`
- Artifact digest: `sha256:977143bdd8d3c0f09a4fd46fc5931f3049a12457f6902e8660135a7a73efcbc3`

The receipt passed A→B arrival/save, separate-process B reload, and B→C production departure/travel with no transition or identity validation errors.

## Imported rows

Only packages whose exact trees are members of that passing profile are imported:

- `workshop:2518816103` Barotraumatic
- `workshop:2764968387` Enhanced Armaments
- `workshop:3621263586` Shadow Culling
- `workshop:3848036735` Rebound Guard

Each becomes `PASS_PROFILE`. This does **not** claim candidate-feature `PASS_EXACT`.

The seven current `world_exploration` G6-PENDING candidates are not members of World MAIN V8 and therefore do not inherit this receipt.
