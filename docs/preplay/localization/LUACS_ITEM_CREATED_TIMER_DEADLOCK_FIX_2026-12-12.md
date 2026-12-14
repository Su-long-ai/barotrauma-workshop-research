# LuaCs item.created timer deadlock fix — 2026-12-12

## Result

The local Windows client deadlock was reproduced on a campaign transition with M-65 and eliminated after removing Timer.Wait(..., 1) from the affected QYZ item.created callbacks. The same save then entered the in-game round successfully.

## Root cause

Runtime sampling placed the blocked StartRound path at Item.Load -> LuaCs Item_Ctor_Post -> item.created -> LuaCsTimer.AddTimer. Inspection of the installed LuaCs assembly showed two independent locks:

- LuaScriptManagementService.CallFunctionSafe serializes Lua with lock (_script).
- LuaCsTimer.AddTimer and LuaCsTimer.OnUpdate serialize the timer list with lock (timedActions).

An item.created Lua callback that calls Timer.Wait can therefore take _script -> timedActions on an asynchronous StartRound worker, while the main thread can take timedActions -> _script when executing an expired Lua timer. This is an AB-BA lock-order inversion.

## Fix

The active ADV Beacon, DTV-N and More Content for Europa Chinese runtime supports now scope and patch the created item directly instead of entering LuaCsTimer from item.created. The same unsafe pattern was also removed from the unreleased ADV 1.4 source and the Beacons Extended runtime source.

Three existing owner/private Workshop support items were updated in place. Steam returned OK for all submissions and the items remained Private. No collection membership or live game configuration was changed by publishing.

## Reproducer binding

- Game: Barotrauma 1.15.38.1.
- Saved M-65 payload: 1,836 Item entities, 503 Structures and 893 Wires.
- Before: destination transition reached the summary screen and remained indefinitely in StartRound.
- After: the same local campaign save entered the in-game M-65 round.
- Current local profile: 82 enabled packages. Exact local hashes are recorded in the adjacent JSON receipt; user-specific save identity and private Workshop IDs are intentionally omitted.

This is a client load/transition PASS for the observed local profile. It does not transfer old exact-final G8 evidence to the changed bytes; exact evidence that claimed those previous support payloads must be rebound or rerun at the smallest sufficient scope.

## Permanent gate

validate_canonical_support_packages.py now fails any canonical Lua support that calls Timer.Wait or Timer.NextFrame from an item.created hook. The existing canonical-localization-support workflow runs the policy unit tests and the canonical package validator, so the unsafe pattern cannot be reintroduced silently.
