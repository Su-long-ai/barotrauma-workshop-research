# LOCAL_HANDOFF_V1 — resume when Windows tunnel reconnects

Cloud/static research is closed for the one-day scope. Do not reopen broad Workshop crawling.

## Current deliverables

- `collection/WORKSHOP_IDS_V1.txt` — exact curated Steam collection IDs.
- `collection/COLLECTION_MANIFEST_FINAL_V1.csv` — 142-item validated collection manifest with live titles.
- `collection/STEAM_COLLECTION_DRAFT_V1.md` — human-readable Steam collection draft.
- `decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V2.xml` — neutral rich-campaign smoke profile.
- `decisions/LOAD_ORDER_V2.md` — provisional smoke load order.
- `profiles/QYZ_TEST_NTCS_V1.xml` — isolated NTCS medical comparison.
- `profiles/QYZ_TEST_VWO_V1.xml` — isolated VWO weapon comparison.
- `profiles/QYZ_TEST_TOUHOU_V1.xml` — isolated Touhou theme comparison.
- `INSTALL_TEST_PLAN_V1.md` — exact smoke sequence and fail-fast rules.

## Validation status before local testing

- 142 / 142 curated Workshop IDs valid through live Steam API.
- 0 duplicate IDs.
- 0 invalid/missing IDs.
- Remaining 8 Chinese watchlist items are intentionally held, not classifier false negatives.
- Neutral default is intentionally much smaller than the 142-item subscription collection.

## First local session

Target install:
- `D:\steam\steamapps\common\Barotrauma`

When Local Operator reconnects:

1. Verify game version is 1.15.34.1 and Home & Harbor is available/enabled for the DLC profile.
2. Inspect current local `ModLists`, enabled package list, Workshop cache and plugin/C# approval state before changing anything.
3. Back up the current active mod list/config only; do not clone/download the whole Workshop cache.
4. Materialize/import `QYZ_LATEST_CN_RICH_CAMPAIGN_V2.xml` into the game's current ModLists mechanism using the format actually present on disk.
5. Ensure the 16 neutral smoke items are subscribed/installed; do not subscribe all 142 just to run the first smoke if doing so would trigger a large unnecessary download.
6. Launch the neutral profile and execute `INSTALL_TEST_PLAN_V1.md`.
7. On a concrete failure, remove/fix only the newest delta or the directly implicated language/support layer; do not globally prune unrelated candidates.
8. Once neutral passes, test profiles in this order:
   - NTCS
   - Real Sonar
   - Tactical Sonar
   - BetterHealthUI
   - Barotrauma 3D
   - Baroverhaul
   - VWO / EK Definitive / EK Remastered / COL one at a time
   - Advanced AI only if current Chinese usability is accepted/resolved
   - theme/submarine/job packs last

## Promotion rule

A mod leaves TEST and becomes ENABLE only after:
- no startup/plugin exception loop;
- no broken prefab/package dependency;
- no obvious current Simplified-Chinese blocker;
- no material conflict with the neutral spine;
- no unacceptable performance regression.

Optional routes do not need to beat the default in every dimension. They remain in the collection when they offer a strong distinct experience.

## Do not redo

- unrestricted 7,033-item discovery;
- 557/233 triage;
- old 1.13.5 / 1,488-root filtering;
- old Lua Neurotrauma path;
- stale 2024 EA Chinese patch;
- broad Tiger translation pack as a selective dependency;
- DynamicEuropa in the Home & Harbor default while its DLC incompatibility warning remains.
