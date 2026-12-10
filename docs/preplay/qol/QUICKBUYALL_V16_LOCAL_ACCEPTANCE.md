# QuickBuyAll v1.6 local acceptance

This is the remaining local-only closure after the cloud decision engine is green.

## Phase A — exact readback

1. Run `scripts/quickbuyall_v16_local_recon.ps1`.
2. Confirm the currently configured DLL and exact SHA-256.
3. Locate the v1.5 source/project/build path if it exists.
4. If source is absent, preserve the current DLL/config/state first; decompilation/reconstruction is a fallback, not the first assumption.
5. Confirm v13/v14 rollback artifacts remain present.

No game foreground switching is required for this phase.

## Phase B — merge, not parallel package

Integrate the cloud v1.6 policy into the existing QuickBuyAll source tree. Do not create another LocalMods package and do not add a Workshop/collection item.

Keep all existing commands/hotkeys and state-file compatibility.

## Phase C — compile/static gate

Must pass with zero compile errors:

- existing command registrations still present;
- existing F8 path still present;
- no direct campaign-money mutation;
- current Barotrauma store stock/unlock/price checks remain authoritative;
- old v1.5 binary remains available for rollback;
- state deserialization accepts the existing `smart_stock_state.json`.

## Phase D — behavior regression

With a disposable campaign/save copy or controlled test state:

1. no deficit -> repeated F8 buys nothing;
2. real inventory decline -> adaptive demand rises;
3. current-location outgoing-connection difficulty aggregate -> relevant medical/ammo preparedness rises modestly, with no selected mission or route required;
4. manual target remains exact;
5. high inventory pressure -> novel materials are blocked and novel ammo is sharply limited;
6. installed equipment-compatible ammo outranks unrelated modded ammo;
7. no compatible novel ammo -> at most one conservative fallback;
8. low funds -> critical stock wins;
9. duplicate store offers -> cheaper valid offer wins;
10. 6500/3500/1200/2500 protections remain intact;
11. restart -> learning state survives.

## Phase E — activation

Only after Phase C/D pass, switch the existing QuickBuyAll assembly reference from v1.5 to v1.6. Do not hot-replace a DLL already loaded by the current game process; activate on restart.

Rollback is the previous assembly reference plus the preserved v1.5 DLL/state snapshot.
