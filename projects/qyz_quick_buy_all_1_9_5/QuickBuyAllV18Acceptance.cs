using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using QYZ.QuickBuyAll.V16;
using QYZ.QuickBuyAll.V17;
using QYZ.QuickBuyAll.V18;

namespace QuickBuyAllV18Acceptance
{
    public static class Harness
    {
        private static PlannerInput Item(
            string id,
            int ready,
            InventoryBands bands,
            bool bulk = false)
        {
            return new PlannerInput
            {
                Id = id,
                Ledger = new LogisticsLedgerItem
                {
                    Id = id,
                    Ready = ready,
                    IsBulk = bulk
                },
                Bands = bands,
                CanBuy = true,
                CanSell = true,
                ExactInstanceNativePrefixSafe = true,
                SupportsCompression = bulk
            };
        }

        private static PlannedAction Single(PlannerInput input, PlannerOptions options = null)
            => ActionPlanner.Plan(new[] { input }, options).Single();

        public static Dictionary<string, bool> Run()
        {
            var result = new Dictionary<string, bool>(StringComparer.Ordinal);

            string epoch0 = StationTradeEpochPolicy.BuildStationKey(
                "C:/Saves/Campaign.save", 103, "LocationName.Alien.14", "0");
            string epoch0Normalized = StationTradeEpochPolicy.BuildStationKey(
                " c:/saves/campaign.save ", 103, " locationname.alien.14 ", "");
            string epoch1 = StationTradeEpochPolicy.BuildStationKey(
                "C:/Saves/Campaign.save", 103, "LocationName.Alien.14", "638000000000000001");
            string otherSave = StationTradeEpochPolicy.BuildStationKey(
                "C:/Saves/Other.save", 103, "LocationName.Alien.14", "0");

            result["station_epoch_same_round_key_stable"] =
                !StationTradeEpochPolicy.IsNewTradeEpoch(epoch0, epoch0Normalized);
            result["station_epoch_round_end_reopens_same_station"] =
                StationTradeEpochPolicy.IsNewTradeEpoch(epoch0, epoch1);
            result["station_epoch_blank_normalizes_to_zero"] =
                epoch0 == epoch0Normalized;
            result["station_epoch_isolates_different_campaign_saves"] =
                StationTradeEpochPolicy.IsNewTradeEpoch(epoch0, otherSave);

            result["virtual_snapshot_absent_provider_does_not_block"] =
                !VirtualStockPlanningPolicy.ShouldDeferAutoMutation(
                    providerDetected: false,
                    snapshotComplete: false);
            result["virtual_snapshot_complete_provider_does_not_block"] =
                !VirtualStockPlanningPolicy.ShouldDeferAutoMutation(
                    providerDetected: true,
                    snapshotComplete: true);
            result["virtual_snapshot_detected_but_incomplete_fails_closed"] =
                VirtualStockPlanningPolicy.ShouldDeferAutoMutation(
                    providerDetected: true,
                    snapshotComplete: false);

            Dictionary<string, int> authoritativePending =
                PendingPurchasePolicy.BuildCounts(
                    new[]
                    {
                        new PendingPurchaseEntry
                        {
                            ItemId = "scp_mgturretfmjbox",
                            Quantity = 3,
                            Delivered = false
                        },
                        new PendingPurchaseEntry
                        {
                            ItemId = "SCP_MGTURRETFMJBOX",
                            Quantity = 2,
                            Delivered = false
                        },
                        new PendingPurchaseEntry
                        {
                            ItemId = "removed_from_current_store_stock",
                            Quantity = 4,
                            Delivered = false
                        },
                        new PendingPurchaseEntry
                        {
                            ItemId = "already_delivered",
                            Quantity = 9,
                            Delivered = true
                        },
                        new PendingPurchaseEntry
                        {
                            ItemId = "zero_quantity",
                            Quantity = 0,
                            Delivered = false
                        }
                    },
                    out int authoritativePendingTotal);

            result["pending_ledger_survives_store_sku_refresh"] =
                authoritativePending.TryGetValue(
                    "removed_from_current_store_stock",
                    out int refreshedSkuPending) &&
                refreshedSkuPending == 4;
            result["pending_ledger_merges_case_insensitive_same_item"] =
                authoritativePending.TryGetValue(
                    "scp_mgturretfmjbox",
                    out int turretAmmoPending) &&
                turretAmmoPending == 5;
            result["pending_ledger_excludes_already_delivered_items"] =
                !authoritativePending.ContainsKey("already_delivered");
            result["pending_ledger_total_counts_only_undelivered_positive_quantity"] =
                authoritativePendingTotal == 9;

            result["purchase_eligibility_allows_normal_store_item"] =
                PurchaseEligibilityPolicy.IsEligible(
                    canBeBoughtFromStore: true,
                    canCharacterBuy: true,
                    reputationMet: true,
                    requiresUnlock: false,
                    hasUnlockedStoreItem: false);
            result["purchase_eligibility_rejects_low_reputation"] =
                !PurchaseEligibilityPolicy.IsEligible(
                    canBeBoughtFromStore: true,
                    canCharacterBuy: true,
                    reputationMet: false,
                    requiresUnlock: false,
                    hasUnlockedStoreItem: false);
            result["purchase_eligibility_rejects_locked_item"] =
                !PurchaseEligibilityPolicy.IsEligible(
                    canBeBoughtFromStore: true,
                    canCharacterBuy: true,
                    reputationMet: true,
                    requiresUnlock: true,
                    hasUnlockedStoreItem: false);
            result["purchase_eligibility_allows_unlocked_item"] =
                PurchaseEligibilityPolicy.IsEligible(
                    canBeBoughtFromStore: true,
                    canCharacterBuy: true,
                    reputationMet: true,
                    requiresUnlock: true,
                    hasUnlockedStoreItem: true);
            result["purchase_eligibility_rejects_character_forbidden_item"] =
                !PurchaseEligibilityPolicy.IsEligible(
                    canBeBoughtFromStore: true,
                    canCharacterBuy: false,
                    reputationMet: true,
                    requiresUnlock: false,
                    hasUnlockedStoreItem: true);

            result["purchase_receipt_accepts_full_authoritative_delta"] =
                PurchaseReceiptPolicy.AcceptedQuantity(2, 5, 3) == 3;
            result["purchase_receipt_accepts_only_partial_authoritative_delta"] =
                PurchaseReceiptPolicy.AcceptedQuantity(2, 4, 5) == 2;
            result["purchase_receipt_rejects_zero_delta"] =
                PurchaseReceiptPolicy.AcceptedQuantity(4, 4, 3) == 0;
            result["purchase_receipt_rejects_negative_delta"] =
                PurchaseReceiptPolicy.AcceptedQuantity(5, 3, 3) == 0;
            result["purchase_receipt_caps_external_extra_delta_to_request"] =
                PurchaseReceiptPolicy.AcceptedQuantity(2, 10, 3) == 3;
            result["purchase_receipt_sp_persists_station_ledger"] =
                PurchaseReceiptPolicy.ShouldPersistStationLedger(isSingleplayer: true, acceptedQuantity: 2);
            result["purchase_receipt_mp_does_not_persist_speculative_station_ledger"] =
                !PurchaseReceiptPolicy.ShouldPersistStationLedger(isSingleplayer: false, acceptedQuantity: 2);
            result["purchase_receipt_zero_never_persists_station_ledger"] =
                !PurchaseReceiptPolicy.ShouldPersistStationLedger(isSingleplayer: true, acceptedQuantity: 0);
            result["purchase_receipt_sp_can_persist_local_expected_state"] =
                PurchaseReceiptPolicy.CanPersistLocalReceiptState(isSingleplayer: true);
            result["purchase_receipt_mp_cannot_persist_speculative_expected_state"] =
                !PurchaseReceiptPolicy.CanPersistLocalReceiptState(isSingleplayer: false);

            BuyCrateReservations cartReservations = BuyCrateReservationPolicy.Build(
                new[]
                {
                    new BuyCrateReservationEntry
                    {
                        StoreKey = "StoreA",
                        ItemId = "med",
                        Quantity = 3,
                        MaxAvailable = 5,
                        UnitPrice = 100,
                        Eligible = true
                    },
                    new BuyCrateReservationEntry
                    {
                        StoreKey = "StoreB",
                        ItemId = "MED",
                        Quantity = 2,
                        MaxAvailable = 1,
                        UnitPrice = 90,
                        Eligible = true
                    },
                    new BuyCrateReservationEntry
                    {
                        StoreKey = "StoreA",
                        ItemId = "freeammo",
                        Quantity = 4,
                        MaxAvailable = 4,
                        UnitPrice = 0,
                        Eligible = true
                    },
                    new BuyCrateReservationEntry
                    {
                        StoreKey = "StoreA",
                        ItemId = "negative",
                        Quantity = 4,
                        MaxAvailable = 4,
                        UnitPrice = -1,
                        Eligible = true
                    },
                    new BuyCrateReservationEntry
                    {
                        StoreKey = "StoreA",
                        ItemId = "locked",
                        Quantity = 4,
                        MaxAvailable = 4,
                        UnitPrice = 100,
                        Eligible = false
                    }
                });
            result["buy_cart_reservation_clamps_per_store_availability"] =
                cartReservations.GetItemQuantity("med") == 4 &&
                cartReservations.GetStoreItemQuantity("storea", "MED") == 3 &&
                cartReservations.GetStoreItemQuantity("STOREB", "med") == 1;
            result["buy_cart_reservation_preserves_zero_price_quantity"] =
                cartReservations.GetItemQuantity("freeammo") == 4;
            result["buy_cart_reservation_rejects_negative_or_ineligible_entries"] =
                cartReservations.GetItemQuantity("negative") == 0 &&
                cartReservations.GetItemQuantity("locked") == 0;
            result["buy_cart_reservation_totals_quantity_and_cost"] =
                cartReservations.TotalQuantity == 8 &&
                cartReservations.ReservedCost == 390;

            Dictionary<string, int> pendingPlusCart =
                BuyCrateReservationPolicy.MergeWithPending(
                    new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase)
                    {
                        ["MED"] = 2,
                        ["pendingonly"] = 5
                    },
                    cartReservations);
            result["buy_cart_merges_case_insensitive_with_pending"] =
                pendingPlusCart.TryGetValue("med", out int medFuture) &&
                medFuture == 6 &&
                pendingPlusCart.TryGetValue("pendingonly", out int pendingOnly) &&
                pendingOnly == 5 &&
                pendingPlusCart.TryGetValue("freeammo", out int freeAmmoFuture) &&
                freeAmmoFuture == 4;
            result["buy_cart_cash_reserve_composes_with_existing_reserve"] =
                BuyCrateReservationPolicy.CombinedCashReserve(1000, 390) == 1390 &&
                BuyCrateReservationPolicy.CombinedCashReserve(-50, -90) == 0;

            result["ammo_containment_nested_ammo_parent_suppresses_payload"] =
                AmmoContainmentPolicy.IsPortableAmmoAggregate(
                    ownerIsAmmo: true,
                    strongAmmoAggregateIdentity: false,
                    hasParentInventory: true,
                    isPickableUnattachedHoldable: false);
            result["ammo_containment_loose_pickable_ammo_parent_suppresses_payload"] =
                AmmoContainmentPolicy.IsPortableAmmoAggregate(
                    ownerIsAmmo: true,
                    strongAmmoAggregateIdentity: false,
                    hasParentInventory: false,
                    isPickableUnattachedHoldable: true);
            result["ammo_containment_fixed_ammo_storage_does_not_suppress_child_spares"] =
                !AmmoContainmentPolicy.IsPortableAmmoAggregate(
                    ownerIsAmmo: true,
                    strongAmmoAggregateIdentity: false,
                    hasParentInventory: false,
                    isPickableUnattachedHoldable: false);
            result["ammo_containment_mounted_explicit_ammobox_still_suppresses_payload"] =
                AmmoContainmentPolicy.IsPortableAmmoAggregate(
                    ownerIsAmmo: true,
                    strongAmmoAggregateIdentity: true,
                    hasParentInventory: false,
                    isPickableUnattachedHoldable: false);
            result["ammo_containment_non_ammo_parent_never_suppresses_by_this_rule"] =
                !AmmoContainmentPolicy.IsPortableAmmoAggregate(
                    ownerIsAmmo: false,
                    strongAmmoAggregateIdentity: true,
                    hasParentInventory: true,
                    isPickableUnattachedHoldable: true);

            result["native_purchase_guard_preserves_free_quantity"] =
                NativeTransactionSafetyPolicy.MaxSafePurchaseQuantity(
                    desired: 500,
                    unitPrice: 0,
                    playerBalance: 0,
                    storeBalance: int.MaxValue) == 500;
            result["native_purchase_guard_rejects_negative_price"] =
                NativeTransactionSafetyPolicy.MaxSafePurchaseQuantity(
                    desired: 500,
                    unitPrice: -1,
                    playerBalance: int.MaxValue,
                    storeBalance: 0) == 0;
            result["native_purchase_guard_caps_int_product"] =
                NativeTransactionSafetyPolicy.MaxSafePurchaseQuantity(
                    desired: 2,
                    unitPrice: int.MaxValue,
                    playerBalance: int.MaxValue,
                    storeBalance: 0) == 1;
            result["native_purchase_guard_caps_player_affordability"] =
                NativeTransactionSafetyPolicy.MaxSafePurchaseQuantity(
                    desired: 10,
                    unitPrice: 60,
                    playerBalance: 100,
                    storeBalance: 0) == 1;
            result["native_purchase_guard_caps_store_balance_headroom"] =
                NativeTransactionSafetyPolicy.MaxSafePurchaseQuantity(
                    desired: 10,
                    unitPrice: 30,
                    playerBalance: 1000,
                    storeBalance: int.MaxValue - 50) == 1;

            int modelMaxMoney = int.MaxValue / 2;
            result["native_sale_guard_accepts_exact_wallet_room"] =
                NativeTransactionSafetyPolicy.CanCommitSaleValue(
                    quotedValue: 100,
                    playerBalance: modelMaxMoney - 100L,
                    availableMerchantBalance: 100,
                    maxPlayerMoney: modelMaxMoney);
            result["native_sale_guard_rejects_wallet_overflow"] =
                !NativeTransactionSafetyPolicy.CanCommitSaleValue(
                    quotedValue: 101,
                    playerBalance: modelMaxMoney - 100L,
                    availableMerchantBalance: 1000,
                    maxPlayerMoney: modelMaxMoney);
            result["native_sale_guard_rejects_insufficient_merchant_balance"] =
                !NativeTransactionSafetyPolicy.CanCommitSaleValue(
                    quotedValue: 101,
                    playerBalance: 0,
                    availableMerchantBalance: 100,
                    maxPlayerMoney: modelMaxMoney);
            result["native_sale_guard_reports_remaining_wallet_room"] =
                NativeTransactionSafetyPolicy.RemainingPlayerMoneyRoom(
                    modelMaxMoney - 123L,
                    modelMaxMoney) == 123;

            SellCrateReservations sellCartReservations =
                SellCrateReservationPolicy.Build(
                    new[]
                    {
                        new SellCrateReservationEntry
                        {
                            ItemId = "tool",
                            Quantity = 3,
                            MaxSellable = 5,
                            UnitValue = 100,
                            Eligible = true
                        },
                        new SellCrateReservationEntry
                        {
                            ItemId = "TOOL",
                            Quantity = 2,
                            MaxSellable = 1,
                            UnitValue = 90,
                            Eligible = true
                        },
                        new SellCrateReservationEntry
                        {
                            ItemId = "free-disposal",
                            Quantity = 4,
                            MaxSellable = 4,
                            UnitValue = 0,
                            Eligible = true
                        },
                        new SellCrateReservationEntry
                        {
                            ItemId = "negative",
                            Quantity = 4,
                            MaxSellable = 4,
                            UnitValue = -1,
                            Eligible = true
                        },
                        new SellCrateReservationEntry
                        {
                            ItemId = "invalid",
                            Quantity = 4,
                            MaxSellable = 4,
                            UnitValue = 100,
                            Eligible = false
                        }
                    });
            result["sell_cart_reservation_clamps_and_merges_case_insensitive"] =
                sellCartReservations.GetItemQuantity("tool") == 4 &&
                sellCartReservations.ContainsItem("TOOL");
            result["sell_cart_reservation_preserves_zero_value_manual_sale"] =
                sellCartReservations.GetItemQuantity("free-disposal") == 4;
            result["sell_cart_reservation_rejects_negative_or_ineligible_entries"] =
                !sellCartReservations.ContainsItem("negative") &&
                !sellCartReservations.ContainsItem("invalid");
            result["sell_cart_reservation_totals_quantity_and_merchant_cash"] =
                sellCartReservations.TotalQuantity == 8 &&
                sellCartReservations.ReservedMerchantBalance == 390;
            result["sell_cart_reserves_merchant_balance_fail_closed"] =
                SellCrateReservationPolicy.AvailableMerchantBalance(
                    1000,
                    sellCartReservations) == 610 &&
                SellCrateReservationPolicy.AvailableMerchantBalance(
                    100,
                    sellCartReservations) == 0;

            string purchaseAdapterSource = File.ReadAllText("QuickBuyAllV17Adapter.cs");
            string purchaseFallbackSource = File.ReadAllText("QuickBuyAll.cs");
            string logisticsAdapterSource = File.ReadAllText("QuickBuyAllV18Adapter.cs");
            string surplusSaleSource = File.ReadAllText("QuickBuyAllV192SurplusSale.cs");
            string ammoReserveSource = File.ReadAllText("AmmoReservePolicy.cs");
            string ammoContainmentSource = File.ReadAllText("AmmoContainmentPolicy.cs");
            result["purchase_execution_uses_authoritative_before_after_receipt"] =
                purchaseAdapterSource.Contains("int before = cargo.GetPurchasedItemCount(bucket.Store, pair.Key);", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("int after = cargo.GetPurchasedItemCount(bucket.Store, pair.Key);", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("PurchaseReceiptPolicy.AcceptedQuantity(", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("safeRequest", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("PurchaseReceiptPolicy.ShouldPersistStationLedger(", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("RecordV17StationPurchase", StringComparison.Ordinal);
            result["fallback_purchase_path_uses_same_receipt_oracle"] =
                purchaseFallbackSource.Contains("int acceptedTotal = SubmitPurchaseBuckets(", StringComparison.Ordinal) &&
                purchaseFallbackSource.Contains("ref headroom);", StringComparison.Ordinal);
            result["post_purchase_sale_refreshes_authoritative_pending_assets"] =
                purchaseAdapterSource.Contains("Dictionary<string, int> postPurchasePending =", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("GetPendingCounts(location, cargo, out _)", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("postPurchasePending,", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("postSellReservations);", StringComparison.Ordinal);
            result["durable_adapter_keeps_zero_price_eligible_offers"] =
                purchaseAdapterSource.Contains("offer.UnitPrice < 0", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("SmartBuyPolicy.MaxAffordableQuantity(", StringComparison.Ordinal) &&
                !purchaseAdapterSource.Contains("plan.Lines.Count == 0 || headroom <= 0 || moneyBudget <= 0", StringComparison.Ordinal);
            result["fallback_purchase_allows_zero_cash_free_offers"] =
                purchaseFallbackSource.Contains("SmartBuyPolicy.MaxAffordableQuantity(", StringComparison.Ordinal) &&
                purchaseFallbackSource.Contains("if (desired <= 0 || capacityBudget <= 0)", StringComparison.Ordinal) &&
                !purchaseFallbackSource.Contains("if (headroom > 0 && moneyBudget > 0)", StringComparison.Ordinal);
            result["store_offer_filter_rejects_negative_adjusted_price"] =
                purchaseFallbackSource.Contains("if (adjustedPrice < 0) { continue; }", StringComparison.Ordinal);
            result["logistics_preview_allows_zero_price_buyability"] =
                logisticsAdapterSource.Contains(
                    "CanBuy = signal.Available > 0 && signal.UnitPrice >= 0",
                    StringComparison.Ordinal);
            result["manual_buy_cart_is_read_from_authoritative_cargo_manager"] =
                purchaseFallbackSource.Contains("cargo.GetBuyCrateItems(store)", StringComparison.Ordinal) &&
                purchaseFallbackSource.Contains("GetBuyCrateReservations(", StringComparison.Ordinal);
            result["manual_buy_cart_reduces_offer_availability"] =
                purchaseFallbackSource.Contains("GetStoreItemQuantity(", StringComparison.Ordinal) &&
                purchaseFallbackSource.Contains("stockItem.Quantity - alreadyPurchased - cartReserved", StringComparison.Ordinal);
            result["smart_purchase_never_consumes_manual_buy_cart"] =
                purchaseAdapterSource.Contains("removeFromCrate: false", StringComparison.Ordinal) &&
                !purchaseAdapterSource.Contains("removeFromCrate: true", StringComparison.Ordinal);
            result["native_purchase_execution_reprices_and_caps_each_sku_before_barotrauma"] =
                purchaseAdapterSource.Contains("cargo.GetBuyValuesAtCurrentLocation(", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("NativeTransactionSafetyPolicy.MaxSafePurchaseQuantity(", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("new List<PurchasedItem>", StringComparison.Ordinal);
            result["native_sale_execution_checks_wallet_room_before_sellitems"] =
                logisticsAdapterSource.Contains("NativeTransactionSafetyPolicy.CanCommitSaleValue(", StringComparison.Ordinal) &&
                logisticsAdapterSource.Contains("CampaignMode.MaxMoney", StringComparison.Ordinal) &&
                logisticsAdapterSource.IndexOf(
                    "NativeTransactionSafetyPolicy.CanCommitSaleValue(",
                    StringComparison.Ordinal) <
                logisticsAdapterSource.IndexOf(
                    "cargo.SellItems(",
                    StringComparison.Ordinal);
            result["manual_buy_cart_reserves_cash_and_durable_coverage"] =
                purchaseAdapterSource.Contains("BuyCrateReservationPolicy.CombinedCashReserve(", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("AppendBuyCrateDurableReservations(", StringComparison.Ordinal);
            result["logistics_preview_counts_cart_as_future_reserved_stock"] =
                logisticsAdapterSource.Contains("BuyCrateReservationPolicy.MergeWithPending(", StringComparison.Ordinal) &&
                logisticsAdapterSource.Contains("manual-cart=", StringComparison.Ordinal);
            result["ammo_debug_exposes_manual_cart_separately"] =
                purchaseAdapterSource.Contains("cart={cart}", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("cartReservations.TotalQuantity", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("cartReservations.ReservedCost", StringComparison.Ordinal);
            result["ammo_parent_suppression_distinguishes_fixed_storage_from_portable_aggregate"] =
                ammoReserveSource.Contains("AmmoContainmentPolicy.IsPortableAmmoAggregate(", StringComparison.Ordinal) &&
                ammoReserveSource.Contains("ownerItem.ParentInventory != null", StringComparison.Ordinal) &&
                ammoReserveSource.Contains("holdable.CanBePicked", StringComparison.Ordinal) &&
                ammoContainmentSource.Contains("if (strongAmmoAggregateIdentity) { return true; }", StringComparison.Ordinal) &&
                ammoContainmentSource.Contains("return hasParentInventory || isPickableUnattachedHoldable;", StringComparison.Ordinal) &&
                !ammoReserveSource.Contains("ownerClass.SupplyKind == SupplyKind.Ammo", StringComparison.Ordinal);

            result["ammo_compatibility_scans_all_item_containers"] =
                ammoReserveSource.Contains("item.GetComponents<ItemContainer>()", StringComparison.Ordinal) &&
                ammoReserveSource.Contains("IsAnyContainerCompatibleWithPrefab(turretItem, ammoPrefab)", StringComparison.Ordinal) &&
                ammoReserveSource.Contains("IsAnyContainerCompatibleWithPrefab(linkedItem, ammoPrefab)", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("AmmoReservePolicy.IsAnyContainerCompatibleWithPrefab(", StringComparison.Ordinal) &&
                !purchaseAdapterSource.Contains("GetComponent<ItemContainer>()", StringComparison.Ordinal);

            result["manual_sell_cart_is_read_from_authoritative_cargo_manager"] =
                purchaseAdapterSource.Contains("cargo.GetSubCrateItems(store)", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("GetManualSubSellReservations(", StringComparison.Ordinal);
            result["manual_sell_cart_instances_are_removed_from_future_owned_assets"] =
                purchaseAdapterSource.Contains("manualSellReservedInstances.Contains(item)", StringComparison.Ordinal) &&
                purchaseAdapterSource.Contains("manualSellReservations?.ContainsItem(itemId)", StringComparison.Ordinal);
            result["manual_sell_cart_reserves_merchant_cash_in_sale_plans"] =
                purchaseAdapterSource.Contains("SellCrateReservationPolicy.AvailableMerchantBalance(", StringComparison.Ordinal) &&
                logisticsAdapterSource.Contains("SellCrateReservationPolicy.AvailableMerchantBalance(", StringComparison.Ordinal);
            result["auto_sell_fails_closed_on_same_prefab_manual_sell_cart"] =
                logisticsAdapterSource.Contains("manualSellReservations.ContainsItem(plannedGroup.Key)", StringComparison.Ordinal) &&
                logisticsAdapterSource.Contains("reserved in the manual SellSub cart", StringComparison.Ordinal);
            result["surplus_sale_respects_manual_sell_cart_and_reserved_merchant_cash"] =
                surplusSaleSource.Contains("manualSellReservations?.ContainsItem(id)", StringComparison.Ordinal) &&
                surplusSaleSource.Contains("SellCrateReservationPolicy.AvailableMerchantBalance(", StringComparison.Ordinal);

            SaleReceipt fullSaleReceipt = SaleReceiptPolicy.Evaluate(
                new[] { "101", "102" },
                Array.Empty<string>(),
                new[] { "101", "102" },
                playerBalanceBefore: 1000,
                playerBalanceAfter: 1200,
                merchantBalanceBefore: 5000,
                merchantBalanceAfter: 4800,
                quotedValue: 200);
            result["sale_receipt_full_commit_matches_quantity_quote_and_balances"] =
                fullSaleReceipt.PlannedCount == 2 &&
                fullSaleReceipt.AcceptedCount == 2 &&
                fullSaleReceipt.ActualPlayerGain == 200 &&
                fullSaleReceipt.ActualMerchantDebit == 200 &&
                fullSaleReceipt.QuantityMatched &&
                fullSaleReceipt.QuoteMatched &&
                fullSaleReceipt.BalanceMatched;

            SaleReceipt partialSaleReceipt = SaleReceiptPolicy.Evaluate(
                new[] { "201", "202" },
                Array.Empty<string>(),
                new[] { "201" },
                playerBalanceBefore: 1000,
                playerBalanceAfter: 1100,
                merchantBalanceBefore: 5000,
                merchantBalanceAfter: 4900,
                quotedValue: 200);
            result["sale_receipt_partial_commit_reports_observed_transaction"] =
                partialSaleReceipt.PlannedCount == 2 &&
                partialSaleReceipt.AcceptedCount == 1 &&
                partialSaleReceipt.ActualPlayerGain == 100 &&
                partialSaleReceipt.ActualMerchantDebit == 100 &&
                !partialSaleReceipt.QuantityMatched &&
                !partialSaleReceipt.QuoteMatched &&
                partialSaleReceipt.BalanceMatched;

            SaleReceipt preexistingSaleReceipt = SaleReceiptPolicy.Evaluate(
                new[] { "301" },
                new[] { "301", "old" },
                new[] { "301", "old", "unrelated-new" },
                playerBalanceBefore: 1000,
                playerBalanceAfter: 1000,
                merchantBalanceBefore: 5000,
                merchantBalanceAfter: 5000,
                quotedValue: 100);
            result["sale_receipt_preexisting_or_unrelated_ledger_entries_do_not_fake_acceptance"] =
                preexistingSaleReceipt.AcceptedCount == 0 &&
                !preexistingSaleReceipt.QuantityMatched;

            SaleReceipt valueMismatchReceipt = SaleReceiptPolicy.Evaluate(
                new[] { "401" },
                Array.Empty<string>(),
                new[] { "401" },
                playerBalanceBefore: 1000,
                playerBalanceAfter: 1090,
                merchantBalanceBefore: 5000,
                merchantBalanceAfter: 4900,
                quotedValue: 100);
            result["sale_receipt_separates_quote_and_merchant_mismatch_from_quantity"] =
                valueMismatchReceipt.AcceptedCount == 1 &&
                valueMismatchReceipt.QuantityMatched &&
                valueMismatchReceipt.ActualPlayerGain == 90 &&
                valueMismatchReceipt.ActualMerchantDebit == 100 &&
                !valueMismatchReceipt.QuoteMatched &&
                !valueMismatchReceipt.BalanceMatched;

            string saleAdapterSource = File.ReadAllText("QuickBuyAllV18Adapter.cs");
            result["sale_execution_uses_authoritative_sold_ledger_receipt"] =
                saleAdapterSource.Contains("cargo.GetSoldItems(store)", StringComparison.Ordinal) &&
                saleAdapterSource.Contains("SaleReceiptPolicy.Evaluate(", StringComparison.Ordinal) &&
                saleAdapterSource.Contains("actualValue = receipt.ActualPlayerGain", StringComparison.Ordinal) &&
                saleAdapterSource.Contains("return receipt.AcceptedCount", StringComparison.Ordinal);
            result["sale_execution_never_reports_post_commit_mismatch_as_zero"] =
                !saleAdapterSource.Contains("if (gained != expectedValue)", StringComparison.Ordinal) &&
                !saleAdapterSource.Contains("return itemsToSell.Sum", StringComparison.Ordinal);

            InventoryBands normal = InventoryBands.Compute(new BandInput
            {
                BaseTarget = 10,
                ExistingTarget = 10
            });

            PlannedAction below = Single(Item("below", 1, normal));
            result["below_min_buy_to_target"] =
                below.Kind == PlannedActionKind.Buy &&
                below.Quantity == normal.Target - 1;

            result["within_band_hold"] =
                Single(Item("within", normal.Min + 1, normal)).Kind == PlannedActionKind.Hold;

            PlannedAction excess = Single(Item("excess", normal.Max + 5, normal));
            result["above_max_excess_action"] =
                excess.Kind == PlannedActionKind.Sell &&
                excess.Quantity == 5 &&
                !excess.Executable;

            InventoryBands manualZero = InventoryBands.Compute(new BandInput
            {
                BaseTarget = 10,
                ExistingTarget = 10,
                ManualTarget = 0
            });
            result["manual_target_zero_hold_no_sell"] =
                Single(Item("manual0", 999, manualZero)).Kind == PlannedActionKind.Hold;

            PlannerInput emergency = Item("emergency", 0, normal);
            emergency.Emergency = true;
            PlannedAction hardEmergency = Single(
                emergency,
                new PlannerOptions { EntityCount = 6500 });
            result["hard_pressure_preserves_emergency_min"] =
                hardEmergency.Kind == PlannedActionKind.Buy &&
                hardEmergency.Quantity == normal.Min;

            PlannerInput nonEmergency = Item("nonemergency", 0, normal);
            result["hard_pressure_defers_non_emergency"] =
                Single(nonEmergency, new PlannerOptions { EntityCount = 6500 }).Kind ==
                PlannedActionKind.Hold;

            var pendingLedger = new LogisticsLedgerItem
            {
                Id = "pending",
                Ready = 2,
                Pending = 4
            };
            PlannerInput pendingInput = new PlannerInput
            {
                Id = "pending",
                Ledger = pendingLedger,
                Bands = normal,
                CanBuy = true
            };
            result["pending_counts_toward_usable_not_physical"] =
                pendingLedger.UsableTotal == 6 &&
                pendingLedger.PhysicalEntityBurden == 2 &&
                Single(pendingInput).Kind == PlannedActionKind.Hold;

            InventoryBands extreme = InventoryBands.Compute(new BandInput
            {
                BaseTarget = 10,
                ExistingTarget = 1200,
                EmaUse = 600,
                PeakUse = 900
            });
            result["extreme_learned_demand_can_exceed_legacy_cap"] =
                extreme.Target > 1200;

            var downstreamSignal = new StockSignal
            {
                ItemId = "heavyammo",
                Kind = SupplyKind.Ammo,
                Behavior = StockBehavior.Consumable,
                Owned = 0,
                ExistingTarget = extreme.Target,
                Available = extreme.Target,
                UnitPrice = 1,
                RegularPrice = 1,
                LearnedAverageConsumption = 600,
                RecentPeakConsumption = 900,
                IsNovelType = false
            };
            var downstreamContext = new SmartBuyContext
            {
                Profile = SupplyProfile.Standard,
                Balance = 100000,
                CrewCount = 4,
                ShipScale = 1.0,
                ManagedOwnedTotal = 0,
                DepartureEnvironmentRisk = 0.0,
                RecentOperationalStress = 0.0,
                AllowNewNovelTypes = true
            };
            PurchasePlan downstreamPlan = SmartBuyPolicy.BuildPlan(
                downstreamContext,
                new[] { downstreamSignal });
            result["v16_purchase_core_accepts_v18_target_above_legacy_cap"] =
                downstreamPlan.Lines.Sum(x => x.Quantity) > 1200;

            PlannerInput recentlySold = Item("sold", 0, normal);
            recentlySold.RecentlySold = true;
            result["recently_sold_does_not_repurchase"] =
                Single(recentlySold).Kind == PlannedActionKind.Hold;

            PlannerInput bulk = Item("bulk", normal.Max + 20, normal, bulk: true);
            PlannedAction bulkAction = Single(
                bulk,
                new PlannerOptions { EntityCount = 5600 });
            result["bulk_pressure_compress_before_sell"] =
                bulkAction.Kind == PlannedActionKind.Compress &&
                ActionPlanner.Plan(new[] { bulk }, new PlannerOptions { EntityCount = 5600 }).Count == 1;

            PlannerInput uncertain = Item("uncertain", normal.Max + 20, normal);
            uncertain.Uncertain = true;
            result["uncertainty_chooses_hold"] =
                Single(uncertain).Kind == PlannedActionKind.Hold;

            PlannerInput craft = Item("craft", 0, normal);
            craft.CanCraft = true;
            craft.PreferCraft = true;
            result["craft_is_recommendation_only"] =
                Single(craft).Kind == PlannedActionKind.Craft &&
                !Single(craft).Executable;

            var ledger = LogisticsLedger.Build(new[]
            {
                new LogisticsLedgerItem { Id = "a", Ready = 3, Equipped = 1, Carried = 1 },
                new LogisticsLedgerItem { Id = "b", Ready = 2, Pending = 50 }
            });
            result["ledger_physical_entity_budget_excludes_pending"] =
                ledger.PhysicalEntityBurden == 7;

            EntityBudgetProfile smallShip = DynamicEntityBudgetPolicy.Compute(
                new ShipCapacityMetrics
                {
                    StructuralBaseline = 500,
                    FixedStorageSlots = 100,
                    FixedStorageContainers = 8
                });
            result["small_ship_keeps_conservative_minimum_budget"] =
                smallShip.Hard == DynamicEntityBudgetPolicy.MinimumHardBudget &&
                smallShip.Soft < smallShip.Warning &&
                smallShip.Warning < smallShip.Hard;

            EntityBudgetProfile mediumShip = DynamicEntityBudgetPolicy.Compute(
                new ShipCapacityMetrics
                {
                    StructuralBaseline = 1000,
                    FixedStorageSlots = 600,
                    FixedStorageContainers = 30
                });
            result["more_fixed_storage_raises_dynamic_budget"] =
                mediumShip.Hard > smallShip.Hard &&
                mediumShip.FixedStorageSlots == 600;

            EntityBudgetProfile largeShip = DynamicEntityBudgetPolicy.Compute(
                new ShipCapacityMetrics
                {
                    StructuralBaseline = 2000,
                    FixedStorageSlots = 900,
                    FixedStorageContainers = 50
                });
            result["large_ship_can_exceed_old_6500_hard_line"] =
                largeShip.Hard > 6500 &&
                largeShip.Hard <= DynamicEntityBudgetPolicy.MaximumPerformanceHardBudget;

            EntityBudgetProfile hugeShip = DynamicEntityBudgetPolicy.Compute(
                new ShipCapacityMetrics
                {
                    StructuralBaseline = 5000,
                    FixedStorageSlots = 1500,
                    FixedStorageContainers = 80
                });
            result["huge_ship_is_still_performance_capped"] =
                hugeShip.Hard == DynamicEntityBudgetPolicy.MaximumPerformanceHardBudget &&
                hugeShip.Soft > hugeShip.StructuralBaseline &&
                hugeShip.Warning < hugeShip.Hard;

            EntityBudgetProfile structureHeavy = DynamicEntityBudgetPolicy.Compute(
                new ShipCapacityMetrics
                {
                    StructuralBaseline = 10000,
                    FixedStorageSlots = 0,
                    FixedStorageContainers = 0
                });
            result["hard_line_never_sits_below_unavoidable_structure"] =
                structureHeavy.Hard >= 10500 &&
                structureHeavy.Soft > structureHeavy.StructuralBaseline;

            var familyContext = new SmartBuyContext
            {
                Profile = SupplyProfile.Standard,
                Balance = 100000,
                CrewCount = 21,
                ShipScale = 1.0,
                ManagedOwnedTotal = 100,
                DepartureEnvironmentRisk = 0.2,
                RecentOperationalStress = 0.0,
                AllowNewNovelTypes = false
            };

            var bloodlossA = new StockSignal
            {
                ItemId = "antibloodloss1",
                Kind = SupplyKind.Medical,
                Owned = 3,
                ExistingTarget = 30,
                Available = 24,
                UnitPrice = 10,
                RegularPrice = 10,
                DemandFamily = "medical:bloodloss",
                FamilyOwned = 6,
                FamilyTarget = 11,
                DemandPriorityBonus = 38,
                IsNovelType = false
            };
            var bloodlossB = new StockSignal
            {
                ItemId = "antibloodloss2",
                Kind = SupplyKind.Medical,
                Owned = 3,
                ExistingTarget = 24,
                Available = 7,
                UnitPrice = 12,
                RegularPrice = 12,
                DemandFamily = "medical:bloodloss",
                FamilyOwned = 6,
                FamilyTarget = 11,
                DemandPriorityBonus = 38,
                IsNovelType = false
            };
            PurchasePlan bloodlossPlan = SmartBuyPolicy.BuildPlan(
                familyContext,
                new[] { bloodlossA, bloodlossB });
            result["medical_variants_share_one_family_target"] =
                bloodlossPlan.Lines.Sum(x => x.Quantity) == 5;

            var fmj = new StockSignal
            {
                ItemId = "scp_mgturretfmjbox",
                Kind = SupplyKind.Ammo,
                Owned = 0,
                ExistingTarget = 10,
                Available = 12,
                UnitPrice = 100,
                RegularPrice = 100,
                DemandFamily = "ammo:mgturret",
                FamilyOwned = 0,
                FamilyTarget = 4,
                DemandPriorityBonus = 48,
                EquipmentCompatible = true,
                IsNovelType = true
            };
            var ap = new StockSignal
            {
                ItemId = "scp_mgturretapbox",
                Kind = SupplyKind.Ammo,
                Owned = 0,
                ExistingTarget = 8,
                Available = 10,
                UnitPrice = 100,
                RegularPrice = 100,
                DemandFamily = "ammo:mgturret",
                FamilyOwned = 0,
                FamilyTarget = 4,
                DemandPriorityBonus = 48,
                EquipmentCompatible = true,
                IsNovelType = true
            };
            var incend = new StockSignal
            {
                ItemId = "scp_mgturretincendbox",
                Kind = SupplyKind.Ammo,
                Owned = 0,
                ExistingTarget = 8,
                Available = 10,
                UnitPrice = 100,
                RegularPrice = 100,
                DemandFamily = "ammo:mgturret",
                FamilyOwned = 0,
                FamilyTarget = 4,
                DemandPriorityBonus = 48,
                EquipmentCompatible = true,
                IsNovelType = true
            };
            PurchasePlan mgPlan = SmartBuyPolicy.BuildPlan(
                familyContext,
                new[] { fmj, ap, incend });
            result["installed_weapon_ammo_bypasses_repeat_f8_novelty_lock"] =
                mgPlan.Lines.Sum(x => x.Quantity) == 4;
            result["basic_fmj_variant_is_preferred_first"] =
                mgPlan.Lines.Count == 1 &&
                mgPlan.Lines[0].ItemId == "scp_mgturretfmjbox" &&
                mgPlan.Lines[0].Quantity == 4;

            var coilAmmo = new StockSignal
            {
                ItemId = "coilgunammobox",
                Kind = SupplyKind.Ammo,
                Owned = 5,
                ExistingTarget = 16,
                Available = 30,
                UnitPrice = 100,
                RegularPrice = 100,
                DemandFamily = "ammo:coilgun",
                FamilyOwned = 5,
                FamilyTarget = 0,
                DemandPriorityBonus = -20,
                EquipmentCompatible = false,
                IsNovelType = false
            };
            result["ammo_for_uninstalled_weapon_family_is_not_bought"] =
                SmartBuyPolicy.BuildPlan(familyContext, new[] { coilAmmo }).Lines.Count == 0;

            var idleSteel = new StockSignal
            {
                ItemId = "steel",
                Kind = SupplyKind.Material,
                Owned = 0,
                ExistingTarget = 32,
                Available = 30,
                UnitPrice = 10,
                RegularPrice = 10,
                DemandFamily = "material:steel",
                FamilyOwned = 0,
                FamilyTarget = 0,
                DemandPriorityBonus = -18,
                IsNovelType = false
            };
            result["unused_material_has_no_unconditional_sku_baseline"] =
                SmartBuyPolicy.BuildPlan(familyContext, new[] { idleSteel }).Lines.Count == 0;

            var manualSteel = new StockSignal
            {
                ItemId = "steel",
                Kind = SupplyKind.Material,
                Owned = 0,
                ExistingTarget = 5,
                Available = 30,
                UnitPrice = 10,
                RegularPrice = 10,
                DemandFamily = "material:steel",
                FamilyOwned = 0,
                FamilyTarget = 0,
                DemandPriorityBonus = -18,
                IsNovelType = false,
                IsManualTarget = true
            };
            result["manual_item_target_bypasses_family_cap"] =
                SmartBuyPolicy.BuildPlan(familyContext, new[] { manualSteel })
                    .Lines.Sum(x => x.Quantity) == 5;

            result["affordability_zero_price_ignores_zero_budget"] =
                SmartBuyPolicy.MaxAffordableQuantity(0, 0, 7) == 7;
            result["affordability_positive_price_respects_zero_budget"] =
                SmartBuyPolicy.MaxAffordableQuantity(0, 1, 7) == 0;
            result["affordability_negative_price_rejected"] =
                SmartBuyPolicy.MaxAffordableQuantity(100, -1, 7) == 0;
            result["affordability_positive_price_caps_to_budget"] =
                SmartBuyPolicy.MaxAffordableQuantity(25, 10, 7) == 2;

            var zeroCashBuyContext = new SmartBuyContext
            {
                Profile = SupplyProfile.Standard,
                Balance = 0,
                CashReserveOverride = 0,
                CrewCount = 5,
                ManagedOwnedTotal = 0,
                AllowNewNovelTypes = true
            };
            var freeMedical = new StockSignal
            {
                ItemId = "free-medical",
                Kind = SupplyKind.Medical,
                Owned = 0,
                ExistingTarget = 3,
                Available = 5,
                UnitPrice = 0,
                RegularPrice = 100,
                IsNovelType = false
            };
            var paidMedical = new StockSignal
            {
                ItemId = "paid-medical",
                Kind = SupplyKind.Medical,
                Owned = 0,
                ExistingTarget = 3,
                Available = 5,
                UnitPrice = 1,
                RegularPrice = 100,
                IsNovelType = false
            };
            var invalidNegativeMedical = new StockSignal
            {
                ItemId = "negative-medical",
                Kind = SupplyKind.Medical,
                Owned = 0,
                ExistingTarget = 3,
                Available = 5,
                UnitPrice = -1,
                RegularPrice = 100,
                IsNovelType = false
            };
            PurchasePlan freeMedicalPlan = SmartBuyPolicy.BuildPlan(
                zeroCashBuyContext,
                new[] { freeMedical, paidMedical, invalidNegativeMedical });
            result["zero_price_consumable_buys_at_zero_cash"] =
                freeMedicalPlan.Lines.Count == 1 &&
                freeMedicalPlan.Lines[0].ItemId == "free-medical" &&
                freeMedicalPlan.Lines[0].Quantity > 0 &&
                freeMedicalPlan.Lines[0].UnitPrice == 0 &&
                freeMedicalPlan.TotalCost == 0 &&
                freeMedicalPlan.RemainingSpendableBudget == 0;
            result["zero_cash_rejects_paid_and_negative_consumables"] =
                !freeMedicalPlan.Lines.Any(x => x.ItemId == "paid-medical" || x.ItemId == "negative-medical");

            var zeroCashTradeContext = new SmartTradeContext
            {
                Balance = 0,
                CashReserve = 0,
                StoreBalance = 1000,
                StationIndex = 1
            };
            var freeDurableOffer = new EquipmentOffer
            {
                OfferKey = "free-durable",
                ItemId = "free-durable",
                Family = "utility:free",
                Utility = 25.0,
                UtilityConfidence = 1.0,
                UnitPrice = 0,
                Available = 1
            };
            var paidDurableOffer = new EquipmentOffer
            {
                OfferKey = "paid-durable",
                ItemId = "paid-durable",
                Family = "utility:paid",
                Utility = 25.0,
                UtilityConfidence = 1.0,
                UnitPrice = 1,
                Available = 1
            };
            var freeRequirement = new EquipmentRequirement
            {
                Family = "utility:free",
                Active = 1,
                Reserve = 0,
                MinUpgradeRatio = 0.15
            };
            var paidRequirement = new EquipmentRequirement
            {
                Family = "utility:paid",
                Active = 1,
                Reserve = 0,
                MinUpgradeRatio = 0.15
            };
            EquipmentAcquisitionPlan freeDurablePlan = SmartTradePolicy.BuildAcquisitionPlan(
                zeroCashTradeContext,
                Array.Empty<EquipmentAsset>(),
                new[] { freeDurableOffer },
                new[] { freeRequirement });
            EquipmentAcquisitionPlan paidDurablePlan = SmartTradePolicy.BuildAcquisitionPlan(
                zeroCashTradeContext,
                Array.Empty<EquipmentAsset>(),
                new[] { paidDurableOffer },
                new[] { paidRequirement });
            result["zero_price_eligible_durable_remains_buyable"] =
                freeDurablePlan.Lines.Sum(x => x.Quantity) == 1 &&
                freeDurablePlan.TotalCost == 0 &&
                freeDurablePlan.RemainingSpendableBudget == 0;
            result["positive_price_durable_still_respects_zero_budget"] =
                paidDurablePlan.Lines.Count == 0;

            var cycleContext = new SmartBuyContext
            {
                Profile = SupplyProfile.Standard,
                Balance = 100000,
                CrewCount = 5,
                ManagedOwnedTotal = 100
            };
            var cycle = new StationTradeCycle(17);
            SmartBuyContext pinned = cycle.OpenConsumablePurchase(cycleContext);
            int pinnedReserve = pinned.CashReserveAmount;
            SmartTradeContext durableContext = cycle.OpenDurablePurchase(
                refreshedBalance: 140000,
                merchantBalance: 50000);
            cycle.OpenPostPurchaseSale();
            cycle.CompleteWithoutFinalReplan();

            result["station_trade_cycle_happy_path_completes"] =
                cycle.Phase == StationTradePhase.Complete &&
                !cycle.FinalReplanUsed;
            result["station_trade_cycle_pins_cash_reserve_across_balance_change"] =
                pinnedReserve > 0 &&
                durableContext.CashReserve == pinnedReserve;

            bool invalidTransitionRejected = false;
            try
            {
                var invalidCycle = new StationTradeCycle(18);
                invalidCycle.OpenDurablePurchase(100000, 50000);
            }
            catch (InvalidOperationException)
            {
                invalidTransitionRejected = true;
            }
            result["station_trade_cycle_rejects_out_of_order_transition"] =
                invalidTransitionRejected;

            var replanCycle = new StationTradeCycle(19);
            replanCycle.OpenConsumablePurchase(cycleContext);
            replanCycle.OpenDurablePurchase(90000, 50000);
            replanCycle.OpenPostPurchaseSale();
            SmartBuyContext finalBuy = replanCycle.OpenFinalConsumableReplan(110000);
            SmartTradeContext finalDurable = replanCycle.OpenFinalDurableReplan(105000, 40000);
            replanCycle.CompleteFinalReplan();
            result["station_trade_cycle_final_replan_is_single_and_reserve_pinned"] =
                replanCycle.Phase == StationTradePhase.Complete &&
                replanCycle.FinalReplanUsed &&
                finalBuy.CashReserveAmount == pinnedReserve &&
                finalDurable.CashReserve == pinnedReserve;

            result["virtual_stock_saturates_extreme_positive_count"] =
                VirtualStockPlanningPolicy.SaturatingNonNegativeInt(
                    (double)int.MaxValue + 1000000.0) == int.MaxValue;
            result["virtual_stock_saturating_count_rejects_negative_and_nan"] =
                VirtualStockPlanningPolicy.SaturatingNonNegativeInt(-1.0) == 0 &&
                VirtualStockPlanningPolicy.SaturatingNonNegativeInt(double.NaN) == 0;

            int boundedVirtualDurables =
                VirtualStockPlanningPolicy.BoundedCoverageAssets(
                    virtualCount: 500000,
                    targetCount: 6,
                    alreadyRepresented: 0);
            result["virtual_durable_500k_is_bounded_to_requirement"] =
                boundedVirtualDurables == 6;
            result["virtual_durable_never_expands_past_remaining_coverage"] =
                VirtualStockPlanningPolicy.BoundedCoverageAssets(
                    virtualCount: 500000,
                    targetCount: 6,
                    alreadyRepresented: 5) == 1;

            var virtualOwnedAssets = Enumerable.Range(0, boundedVirtualDurables)
                .Select(i => new EquipmentAsset
                {
                    InstanceKey = "virtual:weldingtool:" + i,
                    ItemId = "weldingtool",
                    Family = "utility:repair",
                    Utility = 20.0,
                    UtilityConfidence = 1.0,
                    Condition01 = 1.0,
                    NativeSellable = false,
                    Protected = true,
                    Origin = EquipmentOrigin.Submarine
                })
                .ToList();
            var virtualCoverageRequirement = new EquipmentRequirement
            {
                Family = "utility:repair",
                Active = 4,
                Reserve = 2,
                MinUpgradeRatio = 0.18
            };
            var duplicateDurableOffer = new EquipmentOffer
            {
                OfferKey = "store:weldingtool",
                ItemId = "weldingtool",
                Family = "utility:repair",
                Utility = 20.0,
                UtilityConfidence = 1.0,
                UnitPrice = 100,
                Available = 20
            };
            EquipmentAcquisitionPlan virtualCoveragePlan =
                SmartTradePolicy.BuildAcquisitionPlan(
                    new SmartTradeContext
                    {
                        Balance = 10000,
                        CashReserve = 0,
                        StoreBalance = 10000,
                        StationIndex = 1
                    },
                    virtualOwnedAssets,
                    new[] { duplicateDurableOffer },
                    new[] { virtualCoverageRequirement });
            result["virtual_durable_coverage_suppresses_duplicate_purchase"] =
                virtualCoveragePlan.Lines.Count == 0 &&
                virtualCoveragePlan.TotalCost == 0;

            double halfAmmo =
                VirtualStockPlanningPolicy.EffectiveUnits(
                    count: 8,
                    perUnitEquivalent: 0.5);
            result["virtual_ammo_condition_counts_effective_not_raw_units"] =
                Math.Abs(halfAmmo - 4.0) < 1e-9;
            result["virtual_ammo_plus_physical_plus_reserved_can_close_family_deficit"] =
                VirtualStockPlanningPolicy.RemainingFamilyDeficit(
                    target: 8,
                    physicalEquivalent: 2.0,
                    virtualEquivalent: halfAmmo,
                    futureReserved: 2) == 0;
            result["virtual_ammo_partial_stock_preserves_real_shortage"] =
                VirtualStockPlanningPolicy.RemainingFamilyDeficit(
                    target: 8,
                    physicalEquivalent: 1.0,
                    virtualEquivalent: 2.0,
                    futureReserved: 1) == 4;

            result["virtual_ammo_fixed_public_storage_counts_as_spare"] =
                AmmoContainmentPolicy.IsPublicVirtualSpareOwner(
                    removedOrDeconstructionMarked: false,
                    portableAmmoAggregate: false,
                    weaponOrTurret: false,
                    loaderOrAmmoSource: false,
                    nestedInCharacter: false,
                    blockedAncestor: false);
            result["virtual_ammo_loader_is_not_public_spare"] =
                !AmmoContainmentPolicy.IsPublicVirtualSpareOwner(
                    false, false, false, true, false, false);
            result["virtual_ammo_turret_is_not_public_spare"] =
                !AmmoContainmentPolicy.IsPublicVirtualSpareOwner(
                    false, false, true, false, false, false);
            result["virtual_ammo_carried_storage_is_not_public_spare"] =
                !AmmoContainmentPolicy.IsPublicVirtualSpareOwner(
                    false, false, false, false, true, false);
            result["virtual_ammo_nested_under_ammo_aggregate_is_not_public_spare"] =
                !AmmoContainmentPolicy.IsPublicVirtualSpareOwner(
                    false, false, false, false, false, true);
            result["virtual_ammo_deconstruction_mark_is_not_public_spare"] =
                !AmmoContainmentPolicy.IsPublicVirtualSpareOwner(
                    true, false, false, false, false, false);

            return result;
        }

        public static int Main(string[] args)
        {
            Dictionary<string, bool> checks = Run();
            bool pass = checks.Values.All(x => x);
            Console.WriteLine(JsonSerializer.Serialize(
                new { status = pass ? "PASS" : "FAIL", checks },
                new JsonSerializerOptions { WriteIndented = true }));
            return pass ? 0 : 1;
        }
    }
}
