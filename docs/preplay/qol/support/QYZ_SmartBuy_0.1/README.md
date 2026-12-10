# QYZ SmartBuy 0.1

Experimental intelligent resupply layer for the current B1/r20 client.

## Product behavior

- Adds three compact buttons beside the vanilla store purchase controls: `急需`, `标准`, `战备`.
- Reuses the vanilla store/cargo transaction path instead of bypassing campaign permissions or price/stock validation.
- Scans the vanilla store-owned inventory view, which already includes player-sub inventory, crew inventory, and previously purchased undelivered items.
- Computes deficits from crew size, approximate submarine size, per-item category, recent consumption pressure, current price and current shopping-cart contents.
- Keeps a cash reserve: 60% / 30% / 10% for Quick / Standard / Combat.
- Applies per-item hard caps so a broken classifier cannot buy unbounded quantities.
- Limits novel ammo/material types so large mod packs do not cause “buy one of everything” behavior.
- Favors item types already present on the submarine.
- Does not auto-confirm the purchase in 0.1: it fills the vanilla buy crate, leaving the final vanilla confirmation/delivery choice visible.

## Safety / compatibility boundary

The mod intentionally calls the existing private `Store.ModifyBuyQuantity` through reflection. That method still performs vanilla permission, availability and max-quantity checks and sends the normal campaign state.

The implementation fails closed on Store API drift: if the expected fields/methods are missing it exposes `Plugin.LastStatus = "api-drift"` and does not patch.

## Current integration state

Repository prototype only. Windows client compile/load/UI acceptance is pending because the user's Local Operator tunnel was offline during this implementation pass. It is not part of r20 until that client gate passes.
