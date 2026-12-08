# LuaCs policy CN support runtime — 2026-12-08

Target: `QYZ LuaCs Policy Options CN 1.0.122`.

GitHub Actions run **48113095618** tested the canonical support package with the current Workshop root **LuaCsForBarotrauma 2559634234** on Barotrauma **1.15.34.1 Windows Dedicated Server**.

Result:

- current LuaCs Workshop root downloaded successfully;
- canonical support package materialized from `docs/preplay/localization/support/QYZ_LuaCs_Policy_Options_CN_1.0.122`;
- LuaCs content package loaded: **yes**;
- QYZ LuaCs Policy Options CN support loaded: **yes**;
- real `Round started.` count: **1**;
- severe content/Lua errors: **0**;
- runtime result: **PASS**.

Artifact:

- name: `luacs-policy-cn-runtime-v1`
- artifact ID: **16192610092**
- archive SHA-256: `a7cab4346b9e599f2515947b16f7411aad0bb133e3691fd9432627d83dbf8bca`

Gate interpretation:

- G0 package: PASS_EXACT (existing canonical static evidence);
- G1 load: PASS_PROFILE;
- G2 real round: PASS_PROFILE;
- client graphical/settings visibility: **LOCAL_GATE / PENDING**;
- G8 exact final composition: **PENDING**.

This test does not claim that the three option labels are visibly rendered in Simplified Chinese on the graphical client. It only closes server-side package/dependency/load/round compatibility for the canonical Text support.
