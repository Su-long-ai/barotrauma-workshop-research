using System;
using System.Collections.Generic;
using System.Linq;
using QYZ.QuickBuyAll.V16;

namespace QYZ.QuickBuyAll.V17
{
    public enum EquipmentOrigin
    {
        Character,
        Submarine
    }

    public sealed class EquipmentAsset
    {
        public string InstanceKey { get; set; } = "";
        public string ItemId { get; set; } = "";
        public string Family { get; set; } = "";
        public double Utility { get; set; }
        public double UtilityConfidence { get; set; } = 1.0;
        public double Condition01 { get; set; } = 1.0;
        public int SellValue { get; set; }
        public string AmmoFamily { get; set; } = "";
        public HashSet<string> CapabilityTags { get; set; } = new HashSet<string>(StringComparer.Ordinal);
        public bool UsedRecently { get; set; }
        public bool NativeSellable { get; set; } = true;
        public int NativeSaleOrdinal { get; set; } = int.MaxValue;
        public bool Protected { get; set; }
        public int AcquiredStation { get; set; } = -999;
        public EquipmentOrigin Origin { get; set; }
    }

    public sealed class EquipmentOffer
    {
        public string OfferKey { get; set; } = "";
        public string ItemId { get; set; } = "";
        public string Family { get; set; } = "";
        public double Utility { get; set; }
        public double UtilityConfidence { get; set; } = 1.0;
        public int UnitPrice { get; set; }
        public int Available { get; set; }
        public string AmmoFamily { get; set; } = "";
        public HashSet<string> CapabilityTags { get; set; } = new HashSet<string>(StringComparer.Ordinal);
        public double SwitchPenalty { get; set; }
    }

    public sealed class EquipmentRequirement
    {
        public string Family { get; set; } = "";
        public int Active { get; set; }
        public int Reserve { get; set; }
        public double MinUpgradeRatio { get; set; } = 0.15;
    }

    public sealed class SmartTradeContext
    {
        public int Balance { get; set; }
        public int CashReserve { get; set; }
        public int StoreBalance { get; set; }
        public int StationIndex { get; set; }
        public int SellCooldownStations { get; set; } = 2;
        public int RepurchaseCooldownStations { get; set; } = 2;
        public double MinAutoUpgradeConfidence { get; set; } = 0.70;
        public double MinAutoSellConfidence { get; set; } = 0.60;
        public IDictionary<string, int> LastSoldStation { get; set; } =
            new Dictionary<string, int>(StringComparer.Ordinal);

        public int SpendableBudget
        {
            get { return Math.Max(0, Balance - Math.Max(0, CashReserve)); }
        }
    }

    public sealed class EquipmentBuyLine
    {
        public string OfferKey { get; set; } = "";
        public string ItemId { get; set; } = "";
        public string Family { get; set; } = "";
        public int Quantity { get; set; }
        public int UnitPrice { get; set; }
        public int TotalCost { get; set; }
        public string Reason { get; set; } = "";
        public string ReplacesInstanceKey { get; set; } = "";
        public double GainRatio { get; set; }
    }

    public sealed class EquipmentSaleLine
    {
        public string InstanceKey { get; set; } = "";
        public string ItemId { get; set; } = "";
        public string Family { get; set; } = "";
        public EquipmentOrigin Origin { get; set; }
        public int Value { get; set; }
        public string Reason { get; set; } = "";
    }

    public sealed class TradeDiagnosticLine
    {
        public string Code { get; set; } = "";
        public string Family { get; set; } = "";
        public string InstanceKey { get; set; } = "";
        public string OfferKey { get; set; } = "";
        public string Reason { get; set; } = "";
        public double Score { get; set; }
        public double GainRatio { get; set; }
    }

    public sealed class EquipmentAcquisitionPlan
    {
        public int InitialSpendableBudget { get; set; }
        public int TotalCost { get; set; }
        public int RemainingSpendableBudget { get; set; }
        public List<EquipmentBuyLine> Lines { get; } = new List<EquipmentBuyLine>();
        public List<TradeDiagnosticLine> Diagnostics { get; } = new List<TradeDiagnosticLine>();
    }

    public sealed class EquipmentSalePlan
    {
        public int InitialStoreBalance { get; set; }
        public int TotalValue { get; set; }
        public int RemainingStoreBalance { get; set; }
        public List<EquipmentSaleLine> Lines { get; } = new List<EquipmentSaleLine>();
        public List<TradeDiagnosticLine> Diagnostics { get; } = new List<TradeDiagnosticLine>();
    }

    public static class SmartTradePolicy
    {
        /// <summary>
        /// Barotrauma single-player SellItems sells the first N native-sellable
        /// instances for a prefab. A planned group is exact-instance safe only
        /// when its instance set is exactly that native prefix.
        /// </summary>
        public static bool IsExactNativeSalePrefix(
            IEnumerable<string> nativeInstanceKeys,
            IEnumerable<string> plannedInstanceKeys)
        {
            if (nativeInstanceKeys == null || plannedInstanceKeys == null) { return false; }

            string[] native = nativeInstanceKeys
                .Where(x => !string.IsNullOrWhiteSpace(x))
                .ToArray();
            string[] planned = plannedInstanceKeys
                .Where(x => !string.IsNullOrWhiteSpace(x))
                .ToArray();

            if (planned.Length == 0 || native.Length < planned.Length) { return false; }
            if (planned.Distinct(StringComparer.Ordinal).Count() != planned.Length) { return false; }

            var prefix = new HashSet<string>(
                native.Take(planned.Length),
                StringComparer.Ordinal);
            var expected = new HashSet<string>(
                planned,
                StringComparer.Ordinal);

            return prefix.Count == planned.Length && prefix.SetEquals(expected);
        }

        /// <summary>
        /// Create the v1.7 trade budget from the same absolute cash reserve used
        /// by the v1.6 profile. Call this with a v1.6 context created after the
        /// pre-shopping sale window. Later stages pass the refreshed live balance,
        /// so v1.6 consumables and v1.7 durable purchases cannot each spend the
        /// full profile envelope independently.
        /// </summary>
        public static SmartTradeContext ContextFromSharedBudget(
            SmartBuyContext buyContext,
            int currentBalance,
            int storeBalance,
            int stationIndex)
        {
            if (buyContext == null) { throw new ArgumentNullException(nameof(buyContext)); }

            int fixedCashReserve = Math.Max(0, buyContext.CashReserveAmount);
            return new SmartTradeContext
            {
                Balance = Math.Max(0, currentBalance),
                CashReserve = fixedCashReserve,
                StoreBalance = Math.Max(0, storeBalance),
                StationIndex = stationIndex
            };
        }

        /// <summary>
        /// Rebuild a v1.6 context at a refreshed live balance while pinning the
        /// same absolute cash reserve. Use this for the single optional final
        /// consumable replan after sales.
        /// </summary>
        public static SmartBuyContext BuyContextFromSharedBudget(
            SmartBuyContext buyContext,
            int currentBalance)
        {
            if (buyContext == null) { throw new ArgumentNullException(nameof(buyContext)); }

            return new SmartBuyContext
            {
                Profile = buyContext.Profile,
                Balance = Math.Max(0, currentBalance),
                CrewCount = buyContext.CrewCount,
                ShipScale = buyContext.ShipScale,
                DepartureEnvironmentRisk = buyContext.DepartureEnvironmentRisk,
                RecentOperationalStress = buyContext.RecentOperationalStress,
                ManagedOwnedTotal = buyContext.ManagedOwnedTotal,
                DelegateDurableExecutionToTradePolicy = true,
                AllowNewNovelTypes = buyContext.AllowNewNovelTypes,
                CashReserveOverride = buyContext.CashReserveAmount
            };
        }

        /// <summary>
        /// Bridge the mature v1.6 durable coverage model into the v1.7 portfolio.
        /// In production, durable families must be executed by v1.7 only: v1.6
        /// supplies quantity policy, while v1.7 chooses which concrete item to
        /// buy/upgrade/keep/sell. This prevents duplicate durable purchases.
        /// </summary>
        public static EquipmentRequirement RequirementFromDurableSignal(
            string family,
            StockSignal signal,
            double inventoryPressure,
            double minUpgradeRatio = 0.15)
        {
            if (signal == null) { throw new ArgumentNullException(nameof(signal)); }
            if (signal.Behavior != StockBehavior.Durable)
            {
                throw new ArgumentException("signal must use StockBehavior.Durable", nameof(signal));
            }

            string normalizedFamily = (family ?? "").Trim();
            if (normalizedFamily.Length == 0)
            {
                throw new ArgumentException("family is required", nameof(family));
            }

            int totalTarget = signal.IsManualTarget
                ? Math.Max(0, signal.ExistingTarget)
                : SmartBuyPolicy.ComputeDurableTarget(
                    signal.CoverageTarget,
                    signal.FixedSpareTarget,
                    signal.DurableLossEma,
                    inventoryPressure);

            int active = Math.Min(Math.Max(0, signal.CoverageTarget), totalTarget);
            int reserve = Math.Max(0, totalTarget - active);

            return new EquipmentRequirement
            {
                Family = normalizedFamily,
                Active = active,
                Reserve = reserve,
                MinUpgradeRatio = Math.Max(0.0, minUpgradeRatio)
            };
        }

        public static EquipmentAcquisitionPlan BuildAcquisitionPlan(
            SmartTradeContext context,
            IEnumerable<EquipmentAsset> ownedSource,
            IEnumerable<EquipmentOffer> offerSource,
            IEnumerable<EquipmentRequirement> requirementSource)
        {
            if (context == null) { throw new ArgumentNullException(nameof(context)); }
            if (ownedSource == null) { throw new ArgumentNullException(nameof(ownedSource)); }
            if (offerSource == null) { throw new ArgumentNullException(nameof(offerSource)); }
            if (requirementSource == null) { throw new ArgumentNullException(nameof(requirementSource)); }

            var owned = ownedSource
                .Where(x => x != null && !string.IsNullOrWhiteSpace(x.InstanceKey))
                .Select(CloneAsset)
                .ToList();

            var offers = offerSource
                .Where(x => x != null &&
                            !string.IsNullOrWhiteSpace(x.OfferKey) &&
                            !string.IsNullOrWhiteSpace(x.Family) &&
                            x.UnitPrice >= 0 &&
                            x.Available > 0)
                .Select(x => new OfferState(CloneOffer(x)))
                .ToList();

            var requirements = NormalizeRequirements(requirementSource);
            var currentAmmoFamilies = new HashSet<string>(
                owned.Where(x => !string.IsNullOrWhiteSpace(x.AmmoFamily)).Select(x => x.AmmoFamily),
                StringComparer.Ordinal);

            var result = new EquipmentAcquisitionPlan
            {
                InitialSpendableBudget = context.SpendableBudget,
                RemainingSpendableBudget = context.SpendableBudget
            };

            var virtualByFamily = owned
                .GroupBy(x => x.Family ?? "", StringComparer.Ordinal)
                .ToDictionary(
                    g => g.Key,
                    g => g.Select(VirtualAsset.FromOwned).ToList(),
                    StringComparer.Ordinal);

            var offerFamilies = offers.Select(x => x.Offer.Family);
            var allFamilies = new HashSet<string>(
                requirements.Keys.Concat(virtualByFamily.Keys).Concat(offerFamilies),
                StringComparer.Ordinal);

            foreach (string family in allFamilies.OrderBy(x => x, StringComparer.Ordinal))
            {
                EquipmentRequirement requirement = GetRequirement(requirements, family);
                int targetCount = Math.Max(0, requirement.Active + requirement.Reserve);
                if (!virtualByFamily.TryGetValue(family, out List<VirtualAsset> familyOwned))
                {
                    familyOwned = new List<VirtualAsset>();
                    virtualByFamily[family] = familyOwned;
                }

                List<OfferState> familyOffers = offers
                    .Where(x => string.Equals(x.Offer.Family, family, StringComparison.Ordinal))
                    .OrderByDescending(x => ScoreOffer(x.Offer, currentAmmoFamilies))
                    .ThenBy(x => x.Offer.UnitPrice)
                    .ThenBy(x => x.Offer.ItemId, StringComparer.Ordinal)
                    .ThenBy(x => x.Offer.OfferKey, StringComparer.Ordinal)
                    .ToList();

                int shortage = Math.Max(0, targetCount - familyOwned.Count);
                while (shortage > 0)
                {
                    OfferState best = familyOffers.FirstOrDefault(x =>
                        x.Remaining > 0 &&
                        x.Offer.UnitPrice <= result.RemainingSpendableBudget);
                    if (best == null) { break; }

                    int affordable = best.Offer.UnitPrice == 0
                        ? int.MaxValue
                        : result.RemainingSpendableBudget / best.Offer.UnitPrice;
                    int quantity = Math.Min(shortage, Math.Min(best.Remaining, affordable));
                    if (quantity <= 0)
                    {
                        best.Remaining = 0;
                        continue;
                    }

                    AddOrMergeBuyLine(result, best.Offer, quantity, "coverage-shortage", "", 0.0);
                    result.Diagnostics.Add(new TradeDiagnosticLine
                    {
                        Code = "BUY_COVERAGE",
                        Family = family,
                        OfferKey = best.Offer.OfferKey,
                        Reason = "active-or-reserve-coverage-shortage",
                        Score = ScoreOffer(best.Offer, currentAmmoFamilies)
                    });
                    result.TotalCost += quantity * best.Offer.UnitPrice;
                    result.RemainingSpendableBudget -= quantity * best.Offer.UnitPrice;
                    best.Remaining -= quantity;

                    for (int i = 0; i < quantity; i++)
                    {
                        familyOwned.Add(VirtualAsset.FromOffer(best.Offer, "planned-shortage:" + best.Offer.OfferKey + ":" + i));
                    }
                    if (!string.IsNullOrWhiteSpace(best.Offer.AmmoFamily))
                    {
                        currentAmmoFamilies.Add(best.Offer.AmmoFamily);
                    }
                    shortage -= quantity;
                }

                if (requirement.Active <= 0 || familyOwned.Count == 0) { continue; }

                int upgradeBudgetGuard = Math.Max(0, requirement.Active);
                for (int upgradeNo = 0; upgradeNo < upgradeBudgetGuard; upgradeNo++)
                {
                    List<VirtualAsset> activePool = familyOwned
                        .OrderByDescending(x => ScoreVirtual(x, currentAmmoFamilies))
                        .ThenBy(x => x.SourceKey, StringComparer.Ordinal)
                        .Take(requirement.Active)
                        .ToList();

                    if (activePool.Count == 0) { break; }

                    OfferState candidateState = familyOffers
                        .Where(x => x.Remaining > 0 &&
                                    x.Offer.UnitPrice <= result.RemainingSpendableBudget)
                        .OrderByDescending(x => ScoreOffer(x.Offer, currentAmmoFamilies))
                        .ThenBy(x => x.Offer.UnitPrice)
                        .ThenBy(x => x.Offer.ItemId, StringComparer.Ordinal)
                        .ThenBy(x => x.Offer.OfferKey, StringComparer.Ordinal)
                        .FirstOrDefault();

                    if (candidateState == null) { break; }

                    VirtualAsset weakest = activePool
                        .Where(x =>
                            !x.Protected &&
                            CanReplaceWithoutCapabilityLoss(x, familyOwned, candidateState.Offer))
                        .OrderBy(x => ScoreVirtual(x, currentAmmoFamilies))
                        .ThenBy(x => x.SourceKey, StringComparer.Ordinal)
                        .FirstOrDefault();

                    if (weakest == null)
                    {
                        result.Diagnostics.Add(new TradeDiagnosticLine
                        {
                            Code = activePool.All(x => x.Protected) ? "HOLD_PROTECTED" : "HOLD_SPECIALTY",
                            Family = family,
                            OfferKey = candidateState.Offer.OfferKey,
                            Reason = activePool.All(x => x.Protected)
                                ? "all-active-assets-protected-or-pending"
                                : "upgrade-would-remove-unique-capability",
                            Score = ScoreOffer(candidateState.Offer, currentAmmoFamilies)
                        });
                        break;
                    }

                    double incumbentScore = ScoreVirtual(weakest, currentAmmoFamilies);
                    double candidateScore = ScoreOffer(candidateState.Offer, currentAmmoFamilies);
                    double comparisonConfidence = Math.Min(weakest.UtilityConfidence, candidateState.Offer.UtilityConfidence);
                    if (comparisonConfidence < Clamp01(context.MinAutoUpgradeConfidence))
                    {
                        result.Diagnostics.Add(new TradeDiagnosticLine
                        {
                            Code = "HOLD_UNCERTAIN",
                            Family = family,
                            InstanceKey = weakest.IsOwned ? weakest.SourceKey : "",
                            OfferKey = candidateState.Offer.OfferKey,
                            Reason = "upgrade-comparison-confidence-too-low",
                            Score = candidateScore,
                            GainRatio = 0.0
                        });
                        break;
                    }

                    double gainRatio = (candidateScore - incumbentScore) / Math.Max(1.0, incumbentScore);
                    double baseThreshold = Math.Max(0.0, requirement.MinUpgradeRatio);
                    double cooldownPenalty = RecentSalePenalty(context, family);
                    double threshold = baseThreshold + cooldownPenalty;

                    if (gainRatio < threshold)
                    {
                        bool heldByCooldown = cooldownPenalty > 0.0 && gainRatio >= baseThreshold;
                        result.Diagnostics.Add(new TradeDiagnosticLine
                        {
                            Code = heldByCooldown ? "HOLD_COOLDOWN" : "HOLD_SIDEGRADE",
                            Family = family,
                            InstanceKey = weakest.IsOwned ? weakest.SourceKey : "",
                            OfferKey = candidateState.Offer.OfferKey,
                            Reason = heldByCooldown
                                ? "recent-sale-repurchase-hysteresis"
                                : "upgrade-gain-below-threshold",
                            Score = candidateScore,
                            GainRatio = gainRatio
                        });
                        break;
                    }

                    AddOrMergeBuyLine(
                        result,
                        candidateState.Offer,
                        1,
                        "upgrade",
                        weakest.IsOwned ? weakest.SourceKey : "",
                        gainRatio);
                    result.Diagnostics.Add(new TradeDiagnosticLine
                    {
                        Code = "BUY_UPGRADE",
                        Family = family,
                        InstanceKey = weakest.IsOwned ? weakest.SourceKey : "",
                        OfferKey = candidateState.Offer.OfferKey,
                        Reason = "candidate-clears-upgrade-threshold",
                        Score = candidateScore,
                        GainRatio = gainRatio
                    });

                    result.TotalCost += candidateState.Offer.UnitPrice;
                    result.RemainingSpendableBudget -= candidateState.Offer.UnitPrice;
                    candidateState.Remaining--;

                    familyOwned.Add(VirtualAsset.FromOffer(
                        candidateState.Offer,
                        "planned-upgrade:" + candidateState.Offer.OfferKey + ":" + upgradeNo));

                    if (!string.IsNullOrWhiteSpace(candidateState.Offer.AmmoFamily))
                    {
                        currentAmmoFamilies.Add(candidateState.Offer.AmmoFamily);
                    }
                }
            }

            return result;
        }

        /// <summary>
        /// Sale planning is intentionally separate from acquisition planning.
        /// The production adapter must call this only after the game confirms purchases
        /// and a fresh inventory snapshot has been taken.
        /// </summary>
        public static EquipmentSalePlan BuildSalePlan(
            SmartTradeContext context,
            IEnumerable<EquipmentAsset> ownedSource,
            IEnumerable<EquipmentRequirement> requirementSource)
        {
            if (context == null) { throw new ArgumentNullException(nameof(context)); }
            if (ownedSource == null) { throw new ArgumentNullException(nameof(ownedSource)); }
            if (requirementSource == null) { throw new ArgumentNullException(nameof(requirementSource)); }

            var owned = ownedSource
                .Where(x => x != null && !string.IsNullOrWhiteSpace(x.InstanceKey))
                .Select(CloneAsset)
                .ToList();

            var requirements = NormalizeRequirements(requirementSource);
            var currentAmmoFamilies = new HashSet<string>(
                owned.Where(x => !string.IsNullOrWhiteSpace(x.AmmoFamily)).Select(x => x.AmmoFamily),
                StringComparer.Ordinal);

            int remainingStoreBalance = Math.Max(0, context.StoreBalance);
            var result = new EquipmentSalePlan
            {
                InitialStoreBalance = remainingStoreBalance,
                RemainingStoreBalance = remainingStoreBalance
            };

            foreach (IGrouping<string, EquipmentAsset> group in owned
                .GroupBy(x => x.Family ?? "", StringComparer.Ordinal)
                .OrderBy(g => g.Key, StringComparer.Ordinal))
            {
                string family = group.Key;
                EquipmentRequirement requirement = GetRequirement(requirements, family);
                int activeCount = Math.Max(0, requirement.Active);
                int reserveCount = Math.Max(0, requirement.Reserve);

                List<EquipmentAsset> forcedKeep = group
                    .Where(x => MustForceKeep(context, x))
                    .OrderByDescending(x => ScoreAsset(x, currentAmmoFamilies))
                    .ThenBy(x => x.InstanceKey, StringComparer.Ordinal)
                    .ToList();

                foreach (EquipmentAsset asset in forcedKeep)
                {
                    string code;
                    string reason;
                    if (asset.Protected)
                    {
                        code = "KEEP_PROTECTED";
                        reason = "explicit-protection";
                    }
                    else if (!asset.NativeSellable)
                    {
                        code = "KEEP_PROTECTED";
                        reason = "barotrauma-native-sellability-block";
                    }
                    else if (asset.UsedRecently)
                    {
                        code = "KEEP_ACTIVE";
                        reason = "recent-use-forced-keep";
                    }
                    else if (Clamp01(asset.UtilityConfidence) < Clamp01(context.MinAutoSellConfidence))
                    {
                        code = "KEEP_UNCERTAIN";
                        reason = "sale-comparison-confidence-too-low";
                    }
                    else
                    {
                        code = "HOLD_COOLDOWN";
                        reason = "recent-acquisition-sale-cooldown";
                    }

                    result.Diagnostics.Add(new TradeDiagnosticLine
                    {
                        Code = code,
                        Family = family,
                        InstanceKey = asset.InstanceKey,
                        Reason = reason,
                        Score = ScoreAsset(asset, currentAmmoFamilies)
                    });
                }

                var forcedKeys = new HashSet<string>(
                    forcedKeep.Select(x => x.InstanceKey),
                    StringComparer.Ordinal);

                List<EquipmentAsset> normal = group
                    .Where(x => !forcedKeys.Contains(x.InstanceKey))
                    .OrderByDescending(x => ScoreAsset(x, currentAmmoFamilies))
                    // Equal-quality duplicates: keep later native-sale instances so
                    // earlier native-prefix instances remain eligible for exact-safe sale.
                    .ThenByDescending(x => x.NativeSaleOrdinal)
                    .ThenBy(x => x.InstanceKey, StringComparer.Ordinal)
                    .ToList();

                var activeKeys = new HashSet<string>(
                    normal.Take(activeCount).Select(x => x.InstanceKey),
                    StringComparer.Ordinal);
                var reserveKeys = new HashSet<string>(
                    normal.Skip(activeCount).Take(reserveCount).Select(x => x.InstanceKey),
                    StringComparer.Ordinal);

                foreach (EquipmentAsset asset in normal.Where(x => activeKeys.Contains(x.InstanceKey)))
                {
                    result.Diagnostics.Add(new TradeDiagnosticLine
                    {
                        Code = "KEEP_ACTIVE",
                        Family = family,
                        InstanceKey = asset.InstanceKey,
                        Reason = "best-active-coverage",
                        Score = ScoreAsset(asset, currentAmmoFamilies)
                    });
                }

                foreach (EquipmentAsset asset in normal.Where(x => reserveKeys.Contains(x.InstanceKey)))
                {
                    result.Diagnostics.Add(new TradeDiagnosticLine
                    {
                        Code = "KEEP_RESERVE",
                        Family = family,
                        InstanceKey = asset.InstanceKey,
                        Reason = "reserve-coverage",
                        Score = ScoreAsset(asset, currentAmmoFamilies)
                    });
                }

                IEnumerable<EquipmentAsset> saleCandidates = normal
                    .Where(x => !activeKeys.Contains(x.InstanceKey) && !reserveKeys.Contains(x.InstanceKey))
                    .OrderBy(x => ScoreAsset(x, currentAmmoFamilies))
                    .ThenBy(x => x.NativeSaleOrdinal)
                    .ThenBy(x => x.SellValue)
                    .ThenBy(x => x.InstanceKey, StringComparer.Ordinal);

                var remainingAssets = group.ToList();
                foreach (EquipmentAsset asset in saleCandidates)
                {
                    if (WouldLoseCapabilityCoverage(asset, remainingAssets))
                    {
                        result.Diagnostics.Add(new TradeDiagnosticLine
                        {
                            Code = "KEEP_SPECIALTY",
                            Family = family,
                            InstanceKey = asset.InstanceKey,
                            Reason = "last-provider-of-capability",
                            Score = ScoreAsset(asset, currentAmmoFamilies)
                        });
                        continue;
                    }
                    if (asset.SellValue <= 0)
                    {
                        result.Diagnostics.Add(new TradeDiagnosticLine
                        {
                            Code = "HOLD_NO_VALUE",
                            Family = family,
                            InstanceKey = asset.InstanceKey,
                            Reason = "no-positive-sale-value",
                            Score = ScoreAsset(asset, currentAmmoFamilies)
                        });
                        continue;
                    }
                    if (asset.SellValue > remainingStoreBalance)
                    {
                        result.Diagnostics.Add(new TradeDiagnosticLine
                        {
                            Code = "HOLD_MERCHANT_BALANCE",
                            Family = family,
                            InstanceKey = asset.InstanceKey,
                            Reason = "merchant-cannot-afford-item",
                            Score = ScoreAsset(asset, currentAmmoFamilies)
                        });
                        continue;
                    }

                    result.Lines.Add(new EquipmentSaleLine
                    {
                        InstanceKey = asset.InstanceKey,
                        ItemId = asset.ItemId,
                        Family = family,
                        Origin = asset.Origin,
                        Value = asset.SellValue,
                        Reason = "redundant-after-active-and-reserve"
                    });
                    result.Diagnostics.Add(new TradeDiagnosticLine
                    {
                        Code = "SELL_REDUNDANT",
                        Family = family,
                        InstanceKey = asset.InstanceKey,
                        Reason = "outside-active-and-reserve-coverage",
                        Score = ScoreAsset(asset, currentAmmoFamilies)
                    });
                    result.TotalValue += asset.SellValue;
                    remainingStoreBalance -= asset.SellValue;
                    remainingAssets.RemoveAll(x => string.Equals(x.InstanceKey, asset.InstanceKey, StringComparison.Ordinal));
                }
            }

            result.RemainingStoreBalance = remainingStoreBalance;
            return result;
        }

        private static bool MustForceKeep(SmartTradeContext context, EquipmentAsset asset)
        {
            if (asset.Protected) { return true; }
            if (!asset.NativeSellable) { return true; }
            if (asset.UsedRecently) { return true; }
            if (Clamp01(asset.UtilityConfidence) < Clamp01(context.MinAutoSellConfidence)) { return true; }
            if (context.StationIndex - asset.AcquiredStation < Math.Max(0, context.SellCooldownStations))
            {
                return true;
            }
            return false;
        }

        private static double RecentSalePenalty(SmartTradeContext context, string family)
        {
            if (context.LastSoldStation == null) { return 0.0; }
            if (!context.LastSoldStation.TryGetValue(family, out int station)) { return 0.0; }
            int age = context.StationIndex - station;
            return age < Math.Max(0, context.RepurchaseCooldownStations) ? 0.15 : 0.0;
        }

        private static Dictionary<string, EquipmentRequirement> NormalizeRequirements(
            IEnumerable<EquipmentRequirement> source)
        {
            var result = new Dictionary<string, EquipmentRequirement>(StringComparer.Ordinal);
            foreach (EquipmentRequirement input in source.Where(x => x != null))
            {
                string family = (input.Family ?? "").Trim();
                if (family.Length == 0) { continue; }

                result[family] = new EquipmentRequirement
                {
                    Family = family,
                    Active = Math.Max(0, input.Active),
                    Reserve = Math.Max(0, input.Reserve),
                    MinUpgradeRatio = Math.Max(0.0, input.MinUpgradeRatio)
                };
            }
            return result;
        }

        private static EquipmentRequirement GetRequirement(
            IDictionary<string, EquipmentRequirement> requirements,
            string family)
        {
            if (requirements.TryGetValue(family, out EquipmentRequirement requirement))
            {
                return requirement;
            }
            return new EquipmentRequirement { Family = family };
        }

        private static EquipmentAsset CloneAsset(EquipmentAsset input)
        {
            return new EquipmentAsset
            {
                InstanceKey = (input.InstanceKey ?? "").Trim(),
                ItemId = (input.ItemId ?? "").Trim(),
                Family = (input.Family ?? "").Trim(),
                Utility = Math.Max(0.0, input.Utility),
                UtilityConfidence = Clamp01(input.UtilityConfidence),
                Condition01 = Clamp01(input.Condition01),
                SellValue = Math.Max(0, input.SellValue),
                AmmoFamily = (input.AmmoFamily ?? "").Trim(),
                CapabilityTags = NormalizeCapabilityTags(input.CapabilityTags),
                UsedRecently = input.UsedRecently,
                NativeSellable = input.NativeSellable,
                NativeSaleOrdinal = input.NativeSaleOrdinal,
                Protected = input.Protected,
                AcquiredStation = input.AcquiredStation,
                Origin = input.Origin
            };
        }

        private static EquipmentOffer CloneOffer(EquipmentOffer input)
        {
            return new EquipmentOffer
            {
                OfferKey = (input.OfferKey ?? "").Trim(),
                ItemId = (input.ItemId ?? "").Trim(),
                Family = (input.Family ?? "").Trim(),
                Utility = Math.Max(0.0, input.Utility),
                UtilityConfidence = Clamp01(input.UtilityConfidence),
                UnitPrice = Math.Max(0, input.UnitPrice),
                Available = Math.Max(0, input.Available),
                AmmoFamily = (input.AmmoFamily ?? "").Trim(),
                CapabilityTags = NormalizeCapabilityTags(input.CapabilityTags),
                SwitchPenalty = Math.Max(0.0, input.SwitchPenalty)
            };
        }

        private static HashSet<string> NormalizeCapabilityTags(IEnumerable<string> source)
        {
            return new HashSet<string>(
                (source ?? Enumerable.Empty<string>())
                    .Where(x => !string.IsNullOrWhiteSpace(x))
                    .Select(x => x.Trim()),
                StringComparer.Ordinal);
        }

        private static bool CanReplaceWithoutCapabilityLoss(
            VirtualAsset incumbent,
            IEnumerable<VirtualAsset> portfolio,
            EquipmentOffer candidate)
        {
            foreach (string capability in incumbent.CapabilityTags)
            {
                if (candidate.CapabilityTags.Contains(capability)) { continue; }
                bool coveredElsewhere = portfolio.Any(x =>
                    !ReferenceEquals(x, incumbent) &&
                    x.CapabilityTags.Contains(capability));
                if (!coveredElsewhere) { return false; }
            }
            return true;
        }

        private static bool WouldLoseCapabilityCoverage(
            EquipmentAsset candidate,
            IEnumerable<EquipmentAsset> remainingAssets)
        {
            foreach (string capability in candidate.CapabilityTags)
            {
                bool coveredElsewhere = remainingAssets.Any(x =>
                    !string.Equals(x.InstanceKey, candidate.InstanceKey, StringComparison.Ordinal) &&
                    x.CapabilityTags.Contains(capability));
                if (!coveredElsewhere) { return true; }
            }
            return false;
        }

        private static double ScoreAsset(EquipmentAsset asset, ISet<string> currentAmmoFamilies)
        {
            return ScoreCore(
                asset.Utility,
                asset.Condition01,
                asset.AmmoFamily,
                0.0,
                asset.UsedRecently,
                currentAmmoFamilies);
        }

        private static double ScoreOffer(EquipmentOffer offer, ISet<string> currentAmmoFamilies)
        {
            return ScoreCore(
                offer.Utility,
                1.0,
                offer.AmmoFamily,
                offer.SwitchPenalty,
                false,
                currentAmmoFamilies);
        }

        private static double ScoreVirtual(VirtualAsset asset, ISet<string> currentAmmoFamilies)
        {
            return ScoreCore(
                asset.Utility,
                asset.Condition01,
                asset.AmmoFamily,
                asset.SwitchPenalty,
                asset.UsedRecently,
                currentAmmoFamilies);
        }

        private static double ScoreCore(
            double utility,
            double condition01,
            string ammoFamily,
            double switchPenalty,
            bool usedRecently,
            ISet<string> currentAmmoFamilies)
        {
            double condition = Math.Max(0.25, Clamp01(condition01));
            double score = Math.Max(0.0, utility) * (0.70 + 0.30 * condition);

            if (usedRecently)
            {
                score += Math.Max(2.0, Math.Max(0.0, utility) * 0.05);
            }

            if (!string.IsNullOrWhiteSpace(ammoFamily))
            {
                if (currentAmmoFamilies.Contains(ammoFamily))
                {
                    score += Math.Max(1.0, Math.Max(0.0, utility) * 0.04);
                }
                else
                {
                    score -= Math.Max(0.0, switchPenalty);
                }
            }
            return score;
        }

        private static void AddOrMergeBuyLine(
            EquipmentAcquisitionPlan result,
            EquipmentOffer offer,
            int quantity,
            string reason,
            string replacesInstanceKey,
            double gainRatio)
        {
            EquipmentBuyLine existing = result.Lines.FirstOrDefault(x =>
                string.Equals(x.OfferKey, offer.OfferKey, StringComparison.Ordinal) &&
                string.Equals(x.Reason, reason, StringComparison.Ordinal) &&
                string.Equals(x.ReplacesInstanceKey, replacesInstanceKey, StringComparison.Ordinal));

            if (existing != null)
            {
                existing.Quantity += quantity;
                existing.TotalCost += quantity * offer.UnitPrice;
                existing.GainRatio = Math.Max(existing.GainRatio, gainRatio);
                return;
            }

            result.Lines.Add(new EquipmentBuyLine
            {
                OfferKey = offer.OfferKey,
                ItemId = offer.ItemId,
                Family = offer.Family,
                Quantity = quantity,
                UnitPrice = offer.UnitPrice,
                TotalCost = quantity * offer.UnitPrice,
                Reason = reason,
                ReplacesInstanceKey = replacesInstanceKey ?? "",
                GainRatio = gainRatio
            });
        }

        private static double Clamp01(double value)
        {
            return Math.Max(0.0, Math.Min(1.0, value));
        }

        private sealed class OfferState
        {
            public EquipmentOffer Offer { get; }
            public int Remaining { get; set; }

            public OfferState(EquipmentOffer offer)
            {
                Offer = offer;
                Remaining = offer.Available;
            }
        }

        private sealed class VirtualAsset
        {
            public string SourceKey { get; set; } = "";
            public double Utility { get; set; }
            public double UtilityConfidence { get; set; } = 1.0;
            public double Condition01 { get; set; } = 1.0;
            public string AmmoFamily { get; set; } = "";
            public HashSet<string> CapabilityTags { get; set; } = new HashSet<string>(StringComparer.Ordinal);
            public double SwitchPenalty { get; set; }
            public bool UsedRecently { get; set; }
            public bool Protected { get; set; }
            public bool IsOwned { get; set; }

            public static VirtualAsset FromOwned(EquipmentAsset asset)
            {
                return new VirtualAsset
                {
                    SourceKey = asset.InstanceKey,
                    Utility = asset.Utility,
                    UtilityConfidence = asset.UtilityConfidence,
                    Condition01 = asset.Condition01,
                    AmmoFamily = asset.AmmoFamily,
                    CapabilityTags = NormalizeCapabilityTags(asset.CapabilityTags),
                    SwitchPenalty = 0.0,
                    UsedRecently = asset.UsedRecently,
                    Protected = asset.Protected,
                    IsOwned = true
                };
            }

            public static VirtualAsset FromOffer(EquipmentOffer offer, string key)
            {
                return new VirtualAsset
                {
                    SourceKey = key,
                    Utility = offer.Utility,
                    UtilityConfidence = offer.UtilityConfidence,
                    Condition01 = 1.0,
                    AmmoFamily = offer.AmmoFamily,
                    CapabilityTags = NormalizeCapabilityTags(offer.CapabilityTags),
                    SwitchPenalty = offer.SwitchPenalty,
                    UsedRecently = false,
                    Protected = false,
                    IsOwned = false
                };
            }
        }
    }
}
