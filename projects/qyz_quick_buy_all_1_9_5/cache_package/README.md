# QYZ IO Storage AI Cache Bridge

Server-side companion for **IO Storage** (Workshop `3646358075`).

## What it does

The bridge treats IO Storage as a cold backing store and a bot's ordinary inventory as a tiny hot cache.

When a player-team bot is actively running a vanilla `AIObjectiveGetItem` objective and the request is eligible for inventory lookup, the bridge:

1. matches the objective's identifiers/tags against IO Storage virtual slots;
2. consumes exactly one matching virtual unit;
3. preserves the stored condition and quality;
4. spawns that item into the requesting bot's ordinary inventory;
5. lets vanilla `AIObjectiveGetItem.CheckInventory()` take over from there.

The bridge does **not** replace the bot objective system and does not implement a second virtual-storage database.

If the spawned item fails the objective's semantics (`ItemFilter`, ignored tags, condition, `RequireNonEmpty`, objective changed, etc.), it is removed and exactly one unit is restored to the original virtual slot.

## Performance controls

- Default bot poll interval: 100 ms.
- Default virtual-slot index interval: 500 ms.
- At most **one IO Storage materialization per poll** by default, so simultaneous cache misses are spread across short polls instead of creating one large server-frame spike.
- IO Storage's internal source index is preferred. If it cannot see a carrier, the fallback scans only the current **real** `Item.ItemList` and caches that scan for two seconds.
- Rejected objectives are remembered so a permanently failing `ItemFilter` does not cause spawn/rollback thrash.

Environment overrides:

- `QYZ_QBA_AI_CACHE_POLL_SECONDS`
- `QYZ_QBA_AI_CACHE_INDEX_SECONDS`
- `QYZ_QBA_AI_CACHE_METRICS_SECONDS`
- `QYZ_QBA_AI_CACHE_MAX_PREFETCH_PER_POLL`

## Safety behavior

The bridge fails closed:

- no IO Storage assembly -> safe no-op;
- `checkInventory=false` -> no injection;
- objective condition cannot be met -> no virtual consumption;
- bot inventory unavailable/full -> retry cooldown, no virtual consumption;
- validation failure after spawn -> remove spawned item, then restore the virtual unit;
- all virtual mutations are finalized through IO Storage itself.

See `AI_CACHE_SERVER_ACCEPTANCE_2026-12-14.md` for the dedicated-server evidence.
