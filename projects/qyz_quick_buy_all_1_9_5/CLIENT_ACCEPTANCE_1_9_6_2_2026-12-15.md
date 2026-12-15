# QYZ Quick Buy All 1.9.6.2 — Windows Client Acceptance

Date: 2026-12-15
Game: Barotrauma 1.15.38.1
Workshop item: existing private item `3854340017`
Acceptance save: disposable copy `QYZ_B1_CLIENT_ACCEPTANCE.save` derived from the latest real campaign save. The source save was never modified.

## Result

**PASS**

The final production Runtime/Loader built against the installed Windows Barotrauma client assemblies with 0 warnings and 0 errors. The disposable graphical-client acceptance then completed:

1. production-equivalent purchase planning;
2. first real `buyallstation`;
3. immediate repeat;
4. native save/reload;
5. repeat after first reload;
6. second native save/reload;
7. repeat after second reload.

The final run preserved purchased inventory across both reloads and proved same-station trade idempotency.

## Final client evidence

- expected consumable: `sgt_spearincendium`
- actual first purchase: `sgt_spearincendium`
- first native auto-sale entity IDs: `525,944,945,946`
- immediate-repeat new sale IDs: none
- first-reload new sale IDs: none
- second-reload new sale IDs: none
- preview mutation: none
- immediate duplicate purchase/sale: none
- same trade repeated after reload: none
- purchased inventory preserved across both reloads: yes
- first balance: 99,978,121 Mk
- after first purchase + legitimate auto-sale: 99,978,206 Mk
- after immediate repeat: 99,978,206 Mk
- after first reload and repeat: 99,978,206 Mk
- after second reload and repeat: 99,978,206 Mk

Local raw evidence:
`D:\qyz_qba_release_20261215\client_acceptance_evidence_pass3\acceptance_v18_client_result.json`

## Bugs caught by real Windows acceptance

The server-only gates could not compile the actual Windows Runtime. The first Windows build exposed two stale call sites after virtual-stock integration:

- `QuickBuyAllV18Adapter.ShowV18LogisticsPreview` did not pass future-reserved + virtual stock into capability demand.
- `QuickBuyAllV18Adapter.ExecuteV17SafeAutoSellCommand` did not pass virtual stock + durable requirements into owned-asset construction.

Both were corrected and the production Runtime rebuilt successfully.

The first graphical acceptance also exposed two harness-oracle gaps and one real production bug:

- the old oracle did not mirror station-epoch preparation, consumption observation, V18 guards, cash-reserve pinning, or virtual stock;
- the old oracle incorrectly assumed balance could never increase even when a legitimate safe auto-sale occurs;
- **real production bug:** Barotrauma's native sold-item ledger does not survive native save/reload, allowing the same physical entities to be auto-sold again after reload.

The production fix adds persisted `StationAutoSellExecuted` state scoped to the exact station trade epoch. A successful auto-sale is now allowed once per save + station + round epoch; immediate repeats and native reloads cannot sell again. The flag resets only when the station trade epoch changes.

## Regression evidence

After the production fix:

- production Runtime build: PASS, 0 warnings / 0 errors
- Loader build: PASS, 0 warnings / 0 errors
- client-acceptance Runtime build: PASS, 0 warnings / 0 errors
- V18 policy acceptance: PASS
- V19 safe-sell acceptance: 11/11 PASS
- randomized fuzz acceptance: 274,203 checks, 0 failures
- legacy 1.9.5 classifier acceptance: 83/83 PASS
- LuaCs hook reflection acceptance: 5/5 PASS

## Final production DLL hashes

`QuickBuyAll_Loader.dll`

- SHA256: `7058FAA436A9A31F947EE400759DB0FB821723722503FE30A34EBDE8F5A58EF8`
- MD5: `C12FA0D0B409E2137540E7D6B8988D37`

`QuickBuyAll_Runtime.dll`

- SHA256: `57570DBB2B1493477A36D99D6ECD09102F7A6E409EF5A5E25CA640C317A35D01`
- MD5: `F78FA60AB117194219A52F51EEF5AD7B`

These hashes describe the production build, not the acceptance Runtime (which includes the test harness).

## Environment restoration

After the PASS run:

- the background test client was stopped;
- `config_player.xml` was restored to the existing private Workshop item;
- LuaCs approvals were restored;
- QBA adaptive-learning / station state was restored;
- the pre-existing disposable acceptance save was restored;
- the temporary local acceptance package was removed.

No real campaign save was modified.

## Remaining release action

Update the existing private Workshop item `3854340017` with these final production DLLs, then perform owner readback and exact-hash verification. Do not create a new Workshop item.
