# QYZ IO Storage AI Cache Bridge

Server-side companion for **IO Storage** (Workshop `3646358075`).

## What it does

IO Storage remains the authoritative cold store. This bridge adds only a small AI-facing hot-cache controller.

When a player-team bot is actively running vanilla `AIObjectiveGetItem` and the requested identifier/tag exists only in an IO Storage virtual slot, the production path:

1. finds the nearest legal virtual sources on the bot's own/connected submarine;
2. temporarily raises the physical preserve floor on at most a few nearby source slots;
3. asks IO Storage to materialize those items **in the original storage boxes**;
4. refreshes the bot's existing item-search snapshot only when new entities were queued;
5. stops touching the objective as soon as vanilla AI selects a real target;
6. lets vanilla pathfinding, access checks, container interaction and pickup finish normally;
7. restores the source's original preserve bounds after the demand TTL.

There is no second virtual-inventory database and the normal production path does **not** teleport items into bot inventories.

## Why this helps

A huge logical stock can remain mostly virtual instead of becoming tens of thousands of Barotrauma `Item` entities. Bot item searches therefore scan a small real working set rather than the full logical stock.

The dedicated-server fixture stores 50,000 steel units as roughly 49,800 virtual + 200 physical at rest. Under four simultaneous bot requests the hot working set stayed in the low hundreds of physical items and returned to 200 after the cache expired.

## Production defaults

- bot demand poll: 100 ms;
- virtual-slot index refresh: 500 ms;
- demand preserve floor: 8 physical items per hot slot;
- hot sources per demand: at most 3;
- demand TTL: 30 seconds;
- IO Storage's own virtual-source index is preferred;
- a real-item fallback manager scan is cached for two seconds and depends on real entity count, not virtual quantity.

Environment overrides:

- `QYZ_QBA_AI_CACHE_POLL_SECONDS`
- `QYZ_QBA_AI_CACHE_INDEX_SECONDS`
- `QYZ_QBA_AI_CACHE_TTL_SECONDS`
- `QYZ_QBA_AI_CACHE_PRESERVE_MIN`
- `QYZ_QBA_AI_CACHE_HOT_SOURCES`
- `QYZ_QBA_AI_CACHE_METRICS_SECONDS`

An old direct-to-bot prefetch path is retained only as an explicit diagnostic fallback via `QYZ_QBA_AI_CACHE_DIRECT_PREFETCH=1`. It is **disabled by default** because it changes vanilla acquisition semantics and is not part of the production acceptance gate.

## Safety behavior

The bridge fails closed:

- no IO Storage assembly -> safe no-op;
- no matching virtual source -> no mutation;
- sources outside the requesting bot's own/connected submarine -> rejected;
- hostile/illegitimate sources remain subject to vanilla team/stealing rules;
- once a real target exists, the bridge stops resetting or mutating the objective;
- all virtual counts, persistence, condition/quality and network synchronization remain owned by IO Storage;
- source preserve settings are restored after the demand TTL.

See `AI_CACHE_SERVER_ACCEPTANCE_2026-12-14.md` and `.github/workflows/qyz_quick_buy_all_ai_cache_server_acceptance.yml` for the real dedicated-server gates.
