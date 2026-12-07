# NEUTRAL V4 client acceptance

**Result: PASS**

Environment: Barotrauma 1.15.34.1, Windows client, Simplified Chinese.

The full clean NEUTRAL V4 profile was validated end-to-end with 15 Workshop items and the two required QYZ Chinese support packages.

Validated flow:
- reach main menu;
- create a new single-player campaign;
- generate and enter the campaign;
- render the playable submarine/crew/HUD;
- confirm character movement;
- inspect Chinese crew/task/chat/NPC dialogue;
- create campaign autosave;
- exit gracefully;
- restart the full V4 profile;
- list and load the created save;
- return to the playable submarine/outpost scene;
- confirm movement again after reload.

The latest complete V4 client run produced no Package Error, C# compilation failure, unhandled exception, fatal error, or crash marker. The post-smoke collector reported `materialErrorCount=0` and `pass=true`.

Enhanced Loading 2.2 remains enabled. Its completed loading screen proceeded normally when the synthetic mouse press was held across multiple frames; prior instant synthetic presses were too short for Barotrauma's input sampling and were not evidence of a mod deadlock.

Movable and Sellable Wrecks updated from 1.6.9 to 1.7 during local acceptance. Version 1.7 passed the complete new-campaign/save/reload flow, so its current behavior/XML/C# fingerprint is accepted in `ACTIVE_WORKSHOP_SNAPSHOT_WINDOWS_V2.json`. Its text fingerprint did not change.

Rebound Guard 0.4.16 loads successfully. It conservatively skips three changed/unaudited LuaCs optimization hooks on the current client build; these are safe fallback diagnostics and did not produce a material runtime failure.

Remaining acceptance is for optional/client-oriented profiles, Home & Harbor behavior, and deeper subjective performance judgment.
