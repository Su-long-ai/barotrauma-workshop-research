# Global compat feedback — non-vessel MAIN false positive

Global branch: `compat/global-adversarial-2026-12-08`

The current `final_v4/FLEET_DEFAULT_MAIN_V3.csv` still places Workshop **3271058407**
(`最优功耗温控比例反应堆(支持单棒、增益补偿)(配电箱).sub`) in `FinalBucket=MAIN`
with role `GENERAL`.

This is a reactor/distribution-box construct, not a player-driveable submarine. Its own row is strongly
diagnostic: 1 hull, 45 structures, 339 items, 0 turrets, 0 docking ports, crew 1–2, and the package title is a
reactor/controller rather than a vessel. The global FLEET profile intentionally does **not** admit it.

Required route fix:
- add a hard player-vessel classifier guard before final MAIN selection;
- reject component/demo/controller .sub files even when their filelist type is `submarine`;
- regenerate final_v4 after removing 3271058407 from MAIN;
- keep player-driveable vessel evidence separate from generic .sub payload classification.

This is independent of the visible-English feedback already filed in
`GLOBAL_COMPAT_FEEDBACK_VISIBLE_TEXT_V2.md`.
