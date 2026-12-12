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
3. before accepting any mission or selecting any route, a high-difficulty reachable outgoing-connection distribution/current local difficulty -> relevant medical/ammo target rises;
4. with no selected route/mission, high recent real consumption/near-empty history -> forecast still rises;
5. recent operational stress has greater forecast weight than an equivalent environment-only signal (60% vs 40%); no mission hint is required;
6. manual target remains exact;
7. high inventory pressure -> novel materials are blocked and novel ammo is sharply limited;
8. durable gear at required coverage plus spare buys nothing;
9. one missing durable unit buys exactly the missing amount;
10. damaged durable gear uses condition-weighted effective stock, but empty/rechargeable state alone does not count as loss;
11. environment/combat risk does not inflate durable target quantity;
12. confirmed durable losses add only a slow capped reserve;
13. stale v1.5 consumable targets do not cause durable purchases without explicit coverage;
14. installed equipment-compatible ammo outranks unrelated modded ammo;
15. no compatible novel ammo -> at most one conservative fallback;
16. low funds -> critical stock wins;
17. duplicate store offers -> cheaper valid offer wins;
18. 6500/3500/1200/2500 protections remain intact;
19. restart -> learning state survives.

## Phase E — activation

Only after Phase C/D pass, switch the existing QuickBuyAll assembly reference from v1.5 to v1.6. Do not hot-replace a DLL already loaded by the current game process; activate on restart.

Rollback is the previous assembly reference plus the preserved v1.5 DLL/state snapshot.
