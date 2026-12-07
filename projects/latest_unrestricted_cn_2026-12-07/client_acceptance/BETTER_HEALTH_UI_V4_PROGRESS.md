# BETTER_HEALTH_UI V4 client acceptance — in progress

Status: **IN PROGRESS**

Checkpoint: 2026-12-07 13:01 +08:00.

Confirmed so far:
- Barotrauma 1.15.34.1, Windows client, Simplified Chinese.
- Current active Workshop set exactly matches BETTER_HEALTH_UI V4: 17/17 required IDs, 0 missing, 0 extra.
- Main menu reached successfully.
- BetterHealthUI update/news modal renders and accepts a cross-frame held mouse click.
- NEUTRAL V4 baseline underneath this route is already accepted end-to-end.
- Enhanced Loading remains enabled in this route; successful main-menu entry confirms no demonstrated startup deadlock.

Evidence:
- `evidence/BETTER_HEALTH_UI_V4_MAIN_MENU.png`

Next checks:
1. dismiss remaining BetterHealthUI news/update modals;
2. load the accepted NEUTRAL campaign save under BETTER_HEALTH_UI V4;
3. confirm playable scene and movement;
4. open health UI in-game and inspect BetterHealthUI rendering/localization;
5. save/reload and collect material-error evidence;
6. promote to formal PASS/FAIL acceptance artifact.
