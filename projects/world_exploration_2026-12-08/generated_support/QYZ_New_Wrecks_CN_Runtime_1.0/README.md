# QYZ New Wrecks CN Runtime 1.0

Purpose: close the confirmed player-visible English literals in Workshop 2184257427 without redistributing or modifying New Wrecks .sub files.

- Submarine descriptions use Barotrauma's native `Submarine.Description.<internal name>` localization lookup.
- Static ItemLabel literals are changed at `roundStart` by exact submarine internal name + exact original text.
- Internal submarine/entity names are intentionally not translated.
- Requires New Wrecks and current Workshop-plugin LuaCs.
- This is a generated compatibility/support candidate, not a published Workshop item.

Source blocker: global compat feedback `NEW_WRECKS_VISIBLE_TEXT_V1.md`.
