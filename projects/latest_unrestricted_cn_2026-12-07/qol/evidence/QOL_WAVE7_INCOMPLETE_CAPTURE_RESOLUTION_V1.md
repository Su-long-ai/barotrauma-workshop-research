# Wave7 incomplete-capture resolution V1

Four discovery candidates failed three independent SteamCMD capture attempts. Their partial directories contained no complete `filelist.xml`, so they were **not** promoted from stale local metadata. Current public Workshop state was then used only to decide whether further acceptance effort is justified.

## 2651565409 — Lootbelt

Current public description still presents it as a 56-slot universal toolbelt capable of holding crates, ammo boxes, diving suits, railgun shells and other large items, craftable for one organic fiber.

Disposition: **HOLD_DEFAULT_BALANCE_OVERSIZED_CONTAINER**.
Reason: very high capacity and low acquisition cost materially change inventory/logistics balance. It is redundant beside safer current inventory/UI QOL and does not justify more capture retries for the neutral profile.

## 3291935932 — Sellable Submarines

Current public Workshop state is actively broken after the latest Barotrauma major update:
- public comments show current compile failures including missing `SubmarineDisplayContent.background` and a string-to-Identifier API mismatch;
- on 2026-12-02 the original author explicitly told users to use Workshop 3849731807 temporarily until the original can be reworked.

Disposition: **HOLD_CURRENT_UPDATE_COMPILE_BROKEN**. Stop spending acceptance effort on the old root.

## 3849731807 — Sellable Submarines RUS (Probably Fixed)

This is the temporary successor directly linked by the original author on 2026-12-02.

Current public state also has a user report that the fixed version still crashes when using the fabricator. Therefore it is not accepted merely because it is author-endorsed.

Disposition: **EXPERIMENTAL_HOLD_FABRICATOR_CRASH_REPORT**.
Required before promotion:
1. complete current payload capture;
2. source/API diff against original;
3. isolated fabricator smoke;
4. buy/sell submarine campaign flow;
5. save/reload and multiplayer host/client check.

## 2485758502 — Pickable Diving Suits

The author's current description itself says the Barotrauma 0.14.6 base-game changes made diving suits hand-carryable, making the mod largely unnecessary.

Disposition: **HOLD_OBSOLETE_BASEGAME**. No further runtime budget.

## 2299240718 — Calic's Resource Storage Containers

Current public description: buildable specialized containers that only accept one resource class and display that resource in their inventory image, with increased capacity.

Disposition: **OPTIONAL_CONTENT_LOW_PRIORITY**. This is useful organization/content, but it does not outrank the current UI/medical/inventory automation lane. Revisit only if a complete current payload becomes easy to acquire.

## Capture policy conclusion

Repeated SteamCMD failure is not itself used as a rejection criterion. The above dispositions are based on current public product state/value. Any future current payload capture can reopen the decision without needing to revisit the historical candidate pool.
