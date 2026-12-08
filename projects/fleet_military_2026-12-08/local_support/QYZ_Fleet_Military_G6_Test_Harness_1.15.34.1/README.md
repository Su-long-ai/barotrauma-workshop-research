# QYZ Fleet Military G6 Test Harness

Test-only local package for cloud acceptance. It is **not** a release candidate and must not be added to the user's realtime configuration or Steam collection.

It adds three dedicated-server console commands through the existing LuaCs C# plugin interface:

- `qyzg6status` — prints current/selected campaign location, official available transition, leaving submarine, start/end flags, and connected/alive client counts.
- `qyzg6selectnext` — selects a forward connected location and immediately saves the normal campaign state.
- `qyzg6transition` — calls public `CampaignMode.LoadNewLevel()`; the game itself runs `GetAvailableTransition`, `DoLevelTransition`, `Map.MoveToNextLocation`, `SaveGame`, and round shutdown/start.

No map index, location, money, inventory, reputation or vessel data is rewritten by the harness. Physical travel may be accelerated separately with the stock `teleportsub endoutpost` debug command; such acceleration must be disclosed in the receipt.
