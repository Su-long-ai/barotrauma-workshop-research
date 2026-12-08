# QOL + Kubek Windows client gate V1 — 2026-12-08

Target: Barotrauma 1.15.34.1 Windows client, Simplified Chinese.

This is client-only evidence for the current QOL staging route combined with Kubek Advanced AI 3.5.5. Shadow Culling was intentionally excluded from this acceptance pass so rendering variance could not contaminate QOL/UI/hotkey conclusions.

## Provenance

- QOL route source head at staging sync: `f1f17d3681de9505b427e4913e70b2bc8a0bb93d`.
- Staging script: `scripts/qol_staging_windows.ps1`.
- Staged variant: `Kubek`.
- Temporary no-Shadow profile:
  - 25 Workshop roots;
  - 7 local support packages;
  - 32 active regular packages after guarded activation;
  - profile SHA256 `1FA003A68F5D3853A96DAF109A55A39A6CE9A715301966E5FC5C0875B0F44107`.
- Active config SHA256 during the test:
  `1E7DC1C6FDAC601B259579C085E3968DD061B45F1DF16E65CB07E55FF93AA0D1`.
- Pre-staging config was preserved by the route installer/rollback state.

## LuaCs / C# validity

The active Workshop LuaCs package 2559634234 was explicitly verified before client acceptance:
- `CsRunPolicy=Enabled`
- `IsCsEnabledForSession=true`
- settings SHA256 `0310348F2A51E75E73C05B792C8B06EFD1820B88885947148E7832B4B50E5525`.

Therefore this run is valid evidence for script-style C# client mods such as ConditionBars. Earlier sessions where C# was disabled are not used as acceptance proof.

## Fresh-campaign acceptance

A fresh single-player campaign was created with `逆戟鲸级`.

Result:
- startup / LuaCs / C# initialization: PASS;
- fresh campaign generation: PASS;
- real GameScreen reached: PASS;
- player movement: PASS;
- Kubek automatic crew behavior active: PASS;
- no recent ModConfigs/Workshop log matches for ERROR / EXCEPTION / FATAL / CSxxxx / compilation failure.

Created save:
- visible name: `存档13`
- size: 86,026 bytes
- SHA256: `4058120AECA22CACBD5E1299F514318C77DFCE5C374A4450CDCC2D02B69F5A1E`.

## BetterHealthUI combined-client result

PASS.

The real health interface opened inside the 32-package combined stack and rendered its Simplified-Chinese UI correctly, including sections such as:
- `对应治疗方法`
- `增强与假肢`

No layout break, lockup or overlap failure was observed.

## QuickInventoryKeys combined-client result

PASS.

Current configuration uses `OemTilde` for the hands swap. In a real GameScreen:
- an inventory slot was selected;
- `~` was pressed;
- the selected item visibly moved into the hand slot;
- no health/UI regression occurred.

Its source also explicitly suppresses the shortcut while the health window is open, which matches the observed non-interference behavior.

## More Orders / LeftAlt

PASS_WITH_CONTEXTUAL_KEY_REUSE.

Potential overlap:
- vanilla `ShowInteractionLabels = LeftAlt`;
- More Orders `BroadcastKey = LeftAlt`.

Source inspection closes this as contextual rather than global key theft: More Orders checks the broadcast modifier only during order submission through the crew-order path. Ordinary LeftAlt interaction-label use is not globally consumed.

No default rebinding is required on this evidence.

## Press R to Reload

**OPTIONAL_REQUIRES_REBIND — do not include in the default profile with the current user keymap.**

Current user keymap:
- `Attack = R`
- `ToggleChatMode = R`

Press R to Reload:
- `ReloadKey = R`.

The mod's client source acts specifically while the held item is a weapon, so the overlap occurs in exactly the context where reload behavior matters. This is a real semantic three-way key collision, not merely a shared unused key.

Integration decision:
- preserve the user's existing combat bindings;
- demote Press R from default QOL to OPTIONAL/REQUIRES_REBIND;
- do not silently rewrite Attack/Chat controls just to retain a convenience mod.

## Runtime localization corrections

### Kubek Advanced AI 3.5.5

Static keyed-text closure is not sufficient to claim runtime visible-English closure.

Real client output contains hard-coded/mixed runtime strings such as:
- `Auto - standing by`
- `Auto - retrieving supplies`
- `Taking the ...`
- `No spare ... ammo for the ... aboard, captain.`
- `Someone else has the ...`
- `We are low on ...`

These can contain Chinese item names inside otherwise English sentences.

State:
`RUNTIME_HARDCODED_ENGLISH_GAP`.

This is not a runtime-stability blocker and Kubek remains high-value; it is a Chinese-first publication/UX gap. No Workshop package was modified or uploaded.

### QoL - Medical Icons 2.1.1

The current source contains a hard-coded pause-menu button:
`"Medical Icons"`
inside `Lua/limanchel/medical_icons/ui/pause_entry/pause_entry.lua`.

Therefore the existing 37/37 Text-key closure does not prove zero visible English.

State:
`RUNTIME_HARDCODED_ENGLISH_GAP`.

This should be closed by a narrow local/support patch or accepted as a documented exception before claiming full Chinese runtime closure.

## Graceful exit and persistence

The first client session received a normal Windows close request, not a force kill.

Observed:
- close request accepted;
- process remained alive briefly while shutting down;
- process then exited normally.

The same 32-package configuration was restarted.

Restart result:
- second startup reached the main menu: PASS;
- `存档13` appeared in the load list: PASS;
- save load entered a temporary high-memory/non-responsive generation phase, then recovered without intervention;
- loading transition reached `按任意键继续`: PASS;
- real GameScreen restored: PASS;
- Kubek Lua/C# automation reinitialized: PASS;
- D-key movement after reload: PASS;
- process remained responsive after movement.

Post-reload sample:
- working set about 3.76 GiB;
- private memory about 5.28 GiB;
- 83 threads.

This establishes:
**fresh campaign + GameScreen + movement + save + graceful exit + restart + save reload + movement = PASS**
for the current no-Shadow QOL + Kubek combined client stack.

## Promotion consequences

Accepted from this gate:
- BetterHealthUI combined client behavior;
- QuickInventoryKeys combined client behavior;
- More Orders contextual LeftAlt behavior;
- combined Kubek/QOL startup, fresh campaign, save/restart/reload and movement lifecycle.

Still gated / adjusted:
- Press R to Reload -> OPTIONAL_REQUIRES_REBIND;
- Kubek runtime English -> localization hardening;
- Medical Icons pause-entry English -> localization hardening;
- ConditionBars visual labels still benefit from a targeted interaction/fabricator UI visual check, although C# is now definitely active in this combined run;
- Crew Health Display Alt+U visual panel remains a direct client-UI check if retained in the final optional set.

Shadow Culling should be evaluated separately under its existing client A/B evidence and must not be inferred from this no-Shadow QOL pass.
