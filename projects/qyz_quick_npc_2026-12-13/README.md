# QYZ Quick NPC 0.2.2

Fast outpost NPC access for Barotrauma 1.15.38.1.

## 0.2.2 UI polish

- Interaction type labels are now Chinese instead of raw enum names:
  - Store -> 商店
  - MedicalClinic -> 医疗
  - Upgrade -> 潜艇升级
  - Cargo -> 货运
  - PurchaseSub -> 购买潜艇
  - Map -> 航线地图
  - Crew -> 招募船员
  - Talk -> 对话
  - Examine -> 查看
- F6 picker no longer nests a custom list inside GUIMessageBox.
- The picker is now a dedicated centered panel with title, hint, one full-height scroll list, and one close button.
- NPC rows use the full list width; the duplicate outer scroll area is removed.

## Hot-reload

Permanent Loader + collectible Runtime architecture remains unchanged.
0.2.2 also retains the 0.2.1 Runtime unload cleanup that detaches all Runtime-owned GUI OnClicked delegates before unload.

Commands:
- qnpchotreload / qnpcreload
- qnpchotstatus

Controls:
- F6: NPC picker
- F7: return to previous position

Interaction still uses physical repositioning + vanilla Character.CanInteractWith + the NPC's native callback. No remote-forced shop/dialog UI.
