# OASIS Mod Megapack — fleet scope decision V1

Source: Workshop 3707098164, exact declared game version 1.15.34.1.

## Package facts

- 42 declared submarine files; 29 classified as Player candidates.
- 1,209 visible text literals across the package.
- 27 linked-submarine references; 26 resolve inside the Workshop root.
- One unresolved reference remains: `Security Tram` from `[PESD] Hyperius Asperius V3`.
- The package declares three optional dependencies without Workshop IDs: NeuroMinus / Neurolite II, OasisSubModule, and Abnormalities. No mandatory filelist dependency IDs were found.
- Most candidates are city, station, or base-like hulls with very low or zero mobility. This is an ecosystem expansion, not a clean mobile fleet pack.
- The package uses the EK Remastered environment and must be isolated with the already researched EK stack before any runtime acceptance.

## Top candidate comparison against the accepted fleet

| Candidate | Role | Score | Current role floor | Performance | Load proxy | Items / structures / logic | Turrets / large | Mobility | Visible literals |
|---|---|---:|---:|---|---:|---|---|---:|---:|
| [PESD] Belphegor II-EX | Battleship | 1925.56 | 2960.82 | EXTREME | 8036.00 | 4327 / 2080 / 699 | 47 / 3 | 4.884 | 66 |
| [PESD] Beelzebub | Support | 1887.17 | 1548.98 | HIGH | 6041.45 | 3580 / 1601 / 435 | 17 / 9 | 4.088 | 63 |
| [PESD] FETTCORP Saints Slumber | Support/base | 1748.73 | 1548.98 | MODERATE | 2977.85 | 1829 / 1413 / 123 | 18 / 4 | 0.000 | 29 |
| Hub Station | Support/base | 1744.23 | 1548.98 | HIGH | 6371.25 | 3539 / 2405 / 488 | 17 / 1 | 5.538 | 77 |
| [PESD] Prometheus Station | Support/base | 1685.47 | 1548.98 | HIGH | 6289.95 | 3590 / 1711 / 498 | 17 / 2 | 4.622 | 100 |
| Kapteyn Scrapworks | Battleship/support | 1624.53 | 2960.82 | HIGH | 5511.85 | 2736 / 1873 / 517 | 29 / 5 | 26.789 | 7 |

## Decision

- Do not promote any OASIS vessel into the accepted MAIN fleet.
- Beelzebub's +338.19 support-score margin does not offset its HIGH load, low mobility, 63 visible literals, two linked craft, and EK mega-root coupling.
- FETTCORP Saints Slumber is the cleanest stationary-base candidate, but its zero mobility means it belongs in a separate base/outpost profile, not a mobile submarine fleet.
- Belphegor II-EX is below the accepted battleship floor and has EXTREME load; reject as a battleship upgrade.
- Kapteyn Scrapworks is a more mobile utility hull, but remains far below the battleship floor and HIGH load; retain as an optional ecosystem vessel only if the user wants the OASIS world/base pack.
- Preserve the OASIS package as `OPTIONAL_EK_WORLD_BASE_PROFILE` for the world/mission route. Do not spend effort translating the entire 1,209-literal root for a single fleet hull.
- If the world route later adopts the root, resolve Security Tram and define a scoped localization plan for the actual content enabled by that profile.

This is a scope decision from actual source parsing, not a runtime compatibility pass.
