# Tier decisions after semantic cloud audit V2

Cloud run: 47874594044. All 22 target packages downloaded successfully and were parsed from actual Workshop files.

## MAIN

- **T.S.M MISSIONS** — baseline, exact filelist game version 1.15.34.1.
- **Barotraumatic** — baseline, exact filelist game version 1.15.34.1.
- **Artifacts and Ruins Enhanced** — retained baseline; stale filelist header is not treated as runtime failure by itself.
- **Astrobiology** — promoted to MAIN. Exact 1.15.34.1 package header; no top-level identifier collision with T.S.M / Barotraumatic / ARE; no player-facing text package detected by the static filelist scan.
- **ADV Beacon Stations** — retained MAIN world variety. Current public update/DLC support and zero semantic top-level collisions in V2.
- **Movable and Sellable Wrecks** — retained MAIN support.

## MAIN candidate pending targeted collision semantics / runtime smoke

- **New Wrecks** — V2 found no top-level collision with T.S.M, ARE, Barotraumatic, Astrobiology, or either active beacon pack. The only MAIN-adjacent shared definitions are the intentional dockingportwrecked / dockinghatchwrecked pair with Movable and Sellable Wrecks. Promote to MAIN after targeted definition-order probe confirms the support relationship and a disposable runtime smoke shows wreck generation/Thalamus remains healthy.

## OPTIONAL high priority

- **More Content for Europa** — moved out of OPTIONAL after current Home & Harbor evidence. V2 is structurally clean (619 files / 52.67 MiB, 219 top-level definitions, 0 Override roots, 1206 English vs 1204 Simplified-Chinese keys, no semantic top-level collision with the four world baselines), but the author opened a Dec 5 Home & Harbor issues thread and current users report DLC-specific missing portraits/outpost-module problems. Treat as EXPERIMENTAL until an upstream DLC-fix update lands and passes campaign smoke.
- **Beacons Extended** — no semantic collision found; old package header/update lowers priority versus ADV, but it can remain an additive optional until runtime cost/duplication is measured.
- **Even More Beacon Stations** — additive candidate; no semantic collision in V2.

## EXPERIMENTAL

- **More Content for Europa** — broad high-value bundle, but currently gated by confirmed Home & Harbor issue tracking despite clean static IDs.
- **DynamicEuropa** — unchanged: DLC incompatibility warning + fresh-campaign requirement + unsafe removal is a hard blocker for MAIN. V2 also confirms it is structurally invasive: 159 Override roots and broad map/outpost/event content.
- **Frith's Biomes** — V2 has 107 Override roots and one real piezocrystal collision with DE. Only test with the dedicated compatibility patch and isolated fresh campaign.
- **Derelicts** — real thalamusbrain1 overlap with New Wrecks; use the documented Derelicts-above-New-Wrecks order in a disposable wreck lab.
- **Even More Wrecks** — no V2 identifier collision, but retained EXPERIMENTAL because public reports mention severe lag/corruption history; runtime behavior, not XML identity, is the gate.
- **Baroverhaul - DE SFB Patch** — bridge-only; V2 confirms its shared DE definitions are override-mediated as expected.

## HOLD

- **More Outposts / More Wrecks / More Beacons for Europa** — superseded by More Content for Europa. V2 directly sees More Outposts share Templars/op_Templars/exosuit_husk with the new bundle; do not stack old and new families.
- **Shipwrecks Extended** — no static collision, but legacy age and stronger current wreck alternatives make it redundant.
- **More Level Content [Swan Song]** — discontinued for the DLC; do not rescue it into the current profile.

## Profile status

- QYZ_WORLD_MAIN_SAFE_V1.xml: current V4 world stack + Astrobiology. Safe static candidate; does not modify live config.
- QYZ_WORLD_RICH_EXPERIMENTAL_V1.xml: MAIN_SAFE + More Content for Europa; disposable DLC test profile only.
- QYZ_WORLD_WRECK_LAB_V1.xml: isolated New Wrecks + Movable/Sellable + LuaCs.
- QYZ_WORLD_WRECK_LAB_DERELICTS_V1.xml: Derelicts above New Wrecks for the documented thalamus override case.
- QYZ_DE_DLC_RISK_MINIMAL_V1.xml: DE + current Simplified-Chinese patch only. Fresh disposable campaign only.
