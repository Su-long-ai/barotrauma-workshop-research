# QYZ Quick Buy All 1.9.6.2 — Windows Client + Workshop Acceptance

Date: 2026-12-15
Game: Barotrauma 1.15.38.1
Validated source head: `a25a2283eedebab7d33d0932dfb0a8635da11c5b`
Workshop item: existing item `3854340017` (**Public**)
Acceptance save: disposable `QYZ_B1_CLIENT_ACCEPTANCE.save` copied from the latest real campaign save. The source save was never modified.

## Verdict

**PASS**

The exact committed 1.9.6.2 production source built against the installed Windows Barotrauma client assemblies with 0 warnings / 0 errors and passed the graphical-client purchase/reload acceptance. The same production binaries were then published to the existing Workshop item, independently read back byte-for-byte, installed into Barotrauma's normal Workshop cache, and loaded by an ordinary minimized client startup.

## Exact committed client acceptance

Sequence:

1. load the disposable campaign copy;
2. run production-equivalent read-only preview;
3. execute the first real `buyallstation`;
4. execute an immediate repeat;
5. snapshot the live submarine using the native save order and save/reload;
6. execute another restock;
7. repeat a second native save/reload;
8. execute the final restock and verify purchase/sale idempotency.

Final result generated at `2026-12-15T17:26:53.4386072+08:00`:

- status: **PASS**
- first purchase pending delta: **2**
- immediate-repeat pending delta: **0**
- first-reload new-shortage delta: **0**
- second-reload new-shortage delta: **0**
- expected purchase executed: **true**
- critical ammo purchase satisfied: **true**
- purchased inventory survived both reloads: **true**
- automatic safe-sale commit occurred once: **true**
- first purchase identifier: `sgt_spearincendium`
- balance: 99,978,121 -> 99,978,206 Mk on the first legitimate trade; every immediate/reload repeat remained 99,978,206 Mk

The earlier graphical FAIL was real and useful: Barotrauma's native sold-item ledger is not persisted across save/reload, so a safe auto-sale could repeat. Production now persists `StationAutoSellExecuted` inside the exact station trade epoch. The flag survives native reloads and resets only when the trade epoch changes.

Local exact-commit evidence:
`D:\qyz_qba_release_20261215\client_acceptance_evidence_commit_a25\acceptance_v18_client_result.json`

## Regression evidence on the exact source

- production Runtime build: **PASS**, 0 warnings / 0 errors
- Loader build: **PASS**, 0 warnings / 0 errors
- client-acceptance Runtime build: **PASS**, 0 warnings / 0 errors
- V18 policy acceptance: **PASS**
- V19 safe-sell acceptance: **11/11 PASS**
- randomized fuzz acceptance: **274,203 checks, 0 failures**
- legacy 1.9.5 classifier acceptance: **83/83 PASS**
- LuaCs hook reflection acceptance: **5/5 PASS**

## Production binaries

`QuickBuyAll_Loader.dll`

- assembly version: `1.9.6.2`
- SHA256: `B4EBB0ECA2939823B1704DD4E3ECEEE67C59A5667C76E45CD13CB82C7DF70051`
- MD5: `AC0E78FAE3314DFC2ED3D694FA49ADBE`

`QuickBuyAll_Runtime.dll`

- assembly version: `1.9.6.2`
- SHA256: `AA65E9FBAC5F895D22AD7E18EAFA5B1700F1015C2ACCF9903A7F9F6F1FB3427B`
- MD5: `0F353E34E60FEB62EE2E8608985A1466`

These are production binaries, not the acceptance Runtime that contains the test harness.

## Steam Workshop publication and double readback

The existing Workshop item `3854340017` was updated in place. No new item was created.

Steam submit result:

- `SUCCESS=True`
- `RESULT=OK`
- file id: `3854340017`
- agreement required: **false**
- title preserved: **QYZ Quick Buy All**
- visibility preserved: **Public**
- remote updated: `2026-12-15T09:31:17Z` / `17:31:17 +08:00`

Independent owner readback returned the same id/title/visibility/update time.

Independent raw Workshop download/readback:
`D:\steam\steamapps\workshop\content\602960\3854340017`

- raw `filelist.xml`: `modversion="1.9.6.2"`, `steamworkshopid="3854340017"`
- Loader SHA256: exact match to `B4EBB0EC...70051`
- Runtime SHA256: exact match to `AA65E9FB...3427B`
- both byte comparisons: **PASS**

The single maintained Steam collection `3852311895` was also read back: QBA was already a member (`ALREADY` / `PRESENT=True`), so no collection mutation was performed.

## Normal installed-client startup

Barotrauma's Installed Workshop cache was synchronized from the independently verified raw Steam payload, preserving the previous cache as a backup. LuaCs approvals were updated only for the two new production DLL hashes.

A clean ordinary minimized startup using the normal Workshop path—not the temporary acceptance package—reported:

`QuickBuyAll Runtime 1.9.6.2 discontinuity-safe + public-ammo-reserve logistics controller loaded successfully at 2026-12-15T17:37:48.4140353+08:00`

At that startup:

- installed Loader SHA256 matched the production Loader exactly;
- installed Runtime SHA256 matched the production Runtime exactly;
- config referenced Workshop `3854340017`;
- the temporary acceptance package was not enabled;
- the test client was stopped after verification.

## Environment restoration

After acceptance:

- no Barotrauma test process remained;
- QBA adaptive-learning state was restored exactly (SHA256 `18DC91F874A5E00FC32CCEC4F832ACE13AB0FF7C0C0E058B29C33E3799FD366B`);
- the real campaign save was never modified;
- temporary client-acceptance package was removed from `LocalMods`;
- the pre-update Installed Workshop cache was retained only as an external rollback backup.

## Product integration

Revision 22 of the B1 candidate adds Workshop root `3854340017` beside IO Storage + QYZ IO Storage AI Cache Bridge. Component-level QBA client/server acceptance is closed; the exact full R22 composition still requires its own dependency/runtime/SP1/G8/full-client/readback gates before B1 release.
