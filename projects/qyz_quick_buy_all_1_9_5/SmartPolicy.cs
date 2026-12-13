using System;
using System.Collections.Generic;
using System.Linq;

namespace QYZ.QuickBuyAll.V16
{
    public enum SupplyProfile
    {
        Quick,
        Standard,
        Combat
    }

    public enum SupplyKind
    {
        Critical,
        Medical,
        Ammo,
        Tool,
        Material,
        Utility,
        Other
    }

    public enum StockBehavior
    {
        Consumable,
        Durable
    }

    public sealed class DepartureEnvironmentInput
    {
        /// <summary>
        /// Difficulties (0..100) of currently reachable/unlocked outgoing connections.
        /// These are available while docked, before the player chooses a departure route.
        /// </summary>
        public List<double> ReachableConnectionDifficulties { get; } = new List<double>();

        /// <summary>
        /// Number of reachable outgoing connections known to be Hunting Grounds.
        /// Used only as an aggregate local-environment pressure, never as a selected-route assumption.
        /// </summary>
        public int ReachableHuntingGroundConnections { get; set; }

        /// <summary>Current/fallback local level difficulty on the game's 0..100 scale.</summary>
        public double? CurrentLevelDifficulty { get; set; }
    }

    public sealed class SmartBuyContext
    {
        public SupplyProfile Profile { get; set; }
        public int Balance { get; set; }
        public int CrewCount { get; set; } = 1;
        public double ShipScale { get; set; } = 1.0;
        /// <summary>
        /// 0..1 dock-time environment baseline derived without choosing a route:
        /// reachable outgoing difficulty distribution plus current local difficulty.
        /// </summary>
        public double DepartureEnvironmentRisk { get; set; }

        /// <summary>
        /// 0..1 recent operational stress learned from actual prior-round outcomes
        /// (consumption, near-empty events, repairs/medical pressure when available).
        /// </summary>
        public double RecentOperationalStress { get; set; }

        public int ManagedOwnedTotal { get; set; }

        /// <summary>
        /// v1.7 integration switch. When true, v1.6 still owns durable quantity
        /// policy but emits no durable purchase lines; SmartTradePolicy becomes
        /// the sole concrete durable buy/upgrade/sell executor.
        /// </summary>
        public bool DelegateDurableExecutionToTradePolicy { get; set; }

        /// <summary>
        /// New discretionary item types may be introduced only during the first
        /// successful restock of a station visit. Repeated F8 / save-reload at
        /// the same station may top up already chosen types but cannot expand
        /// the portfolio indefinitely.
        /// </summary>
        public bool AllowNewNovelTypes { get; set; } = true;

        public double InventoryPressure
        {
            get
            {
                if (ManagedOwnedTotal <= 700) { return 0.0; }
                return Math.Min(0.60, (ManagedOwnedTotal - 700) / 1800.0);
            }
        }

        public double ReserveFraction
        {
            get
            {
                switch (Profile)
                {
                    case SupplyProfile.Quick: return 0.60;
                    case SupplyProfile.Standard: return 0.30;
                    case SupplyProfile.Combat: return 0.10;
                    default: return 0.30;
                }
            }
        }

        /// <summary>
        /// Negative means derive the reserve from Balance and the profile.
        /// Once a station purchase cycle starts, v1.7 may pin this to one
        /// absolute reserve so later sale proceeds/replans cannot silently
        /// move the safety line.
        /// </summary>
        public int CashReserveOverride { get; set; } = -1;

        public int CashReserveAmount
        {
            get
            {
                if (CashReserveOverride >= 0)
                {
                    return Math.Max(0, CashReserveOverride);
                }
                return Math.Max(0, (int)Math.Ceiling(Balance * ReserveFraction));
            }
        }

        public int SpendableBudget
        {
            get
            {
                return Math.Max(0, Balance - CashReserveAmount);
            }
        }
    }

    /// <summary>
    /// One item type as seen by the existing QuickBuyAll v1.5 pipeline.
    /// ExistingTarget is deliberately supplied by v1.5 so v1.6 preserves its
    /// manual targets, EMA/peak learning, near-empty logic, anomaly handling and caps.
    /// </summary>
    public sealed class StockSignal
    {
        public string ItemId { get; set; } = "";
        public SupplyKind Kind { get; set; }
        public StockBehavior Behavior { get; set; } = StockBehavior.Consumable;
        public int Owned { get; set; }

        /// <summary>
        /// Condition-weighted usable count for durable goods. Example: one healthy wrench
        /// plus one half-broken wrench can be reported as 1.5 effective units. Negative
        /// means "not supplied", in which case raw Owned is used.
        /// Charge/fill level should not reduce this value for rechargeable/refillable gear.
        /// </summary>
        public double EffectiveOwned { get; set; } = -1.0;

        /// <summary>
        /// Required working coverage for durable goods, before spares. The local adapter
        /// derives this from crew/roles/ship needs rather than historical consumption.
        /// </summary>
        public int CoverageTarget { get; set; }

        /// <summary>Fixed durable spare count after required coverage.</summary>
        public int FixedSpareTarget { get; set; }

        /// <summary>
        /// Slow EMA of confirmed whole-ship durable losses per departure cycle.
        /// This is a loss signal, not movement between containers or charge depletion.
        /// </summary>
        public double DurableLossEma { get; set; }
        public int InCart { get; set; }
        public int ExistingTarget { get; set; }
        public int Available { get; set; }
        public int UnitPrice { get; set; }
        public int RegularPrice { get; set; }
        public double LearnedAverageConsumption { get; set; }
        public double RecentPeakConsumption { get; set; }
        public double NearEmptyRate { get; set; }
        public bool EquipmentCompatible { get; set; }

        /// <summary>
        /// Consumables that satisfy the same operational capability share one family
        /// budget. Example: two blood-loss medicines share "medical:bloodloss";
        /// pulse-laser ammo variants share "ammo:pulselaser".
        /// Empty means legacy per-item targeting.
        /// </summary>
        public string DemandFamily { get; set; } = "";
        public int FamilyOwned { get; set; }
        public int FamilyTarget { get; set; } = -1;
        public double DemandPriorityBonus { get; set; }

        public bool IsNovelType { get; set; }
        public bool IsManualTarget { get; set; }
    }

    public sealed class PurchasePlanLine
    {
        public string ItemId { get; set; } = "";
        public int Quantity { get; set; }
        public int Target { get; set; }
        public int UnitPrice { get; set; }
        public int TotalCost { get; set; }
        public double Score { get; set; }
        public string Reason { get; set; } = "";
    }

    public sealed class PurchasePlan
    {
        public int InitialSpendableBudget { get; set; }
        public int TotalCost { get; set; }
        public int RemainingSpendableBudget { get; set; }
        public double InventoryPressure { get; set; }
        public double DepartureEnvironmentRisk { get; set; }
        public double RecentOperationalStress { get; set; }
        public double ForecastRisk { get; set; }
        public List<PurchasePlanLine> Lines { get; } = new List<PurchasePlanLine>();
    }

    public static class SmartBuyPolicy
    {
        /// <summary>
        /// Estimate dock-time departure-environment risk without assuming the player has
        /// selected a route. Use the 75th percentile of reachable outgoing connections,
        /// blended with current local difficulty. Hunting Grounds contributes only as
        /// an aggregate fraction of reachable exits.
        /// </summary>
        public static double EstimateDepartureEnvironmentRisk(DepartureEnvironmentInput input)
        {
            if (input == null) { return 0.0; }

            double reachableRisk = 0.0;
            if (input.ReachableConnectionDifficulties.Count > 0)
            {
                double[] sorted = input.ReachableConnectionDifficulties
                    .Select(x => Math.Max(0.0, Math.Min(100.0, x)))
                    .OrderBy(x => x)
                    .ToArray();

                int index = Math.Max(0, (int)Math.Ceiling(sorted.Length * 0.75) - 1);
                reachableRisk = sorted[index] / 100.0;
            }

            double currentRisk = Math.Max(0.0, Math.Min(1.0, (input.CurrentLevelDifficulty ?? 0.0) / 100.0));

            double environment;
            if (input.ReachableConnectionDifficulties.Count > 0)
            {
                environment = reachableRisk * 0.75 + currentRisk * 0.25;
                double huntingFraction = Math.Max(0.0, Math.Min(1.0,
                    input.ReachableHuntingGroundConnections / (double)input.ReachableConnectionDifficulties.Count));
                environment += huntingFraction * 0.10;
            }
            else
            {
                environment = currentRisk;
            }

            return Math.Max(0.0, Math.Min(1.0, environment));
        }

        /// <summary>
        /// Shared durable quantity policy used by both the v1.6 demand layer and
        /// the v1.7 equipment portfolio. This is intentionally public so the
        /// production adapter has one source of truth for active+reserve count.
        /// </summary>
        public static int ComputeDurableTarget(
            int coverageTarget,
            int fixedSpareTarget,
            double durableLossEma,
            double inventoryPressure)
        {
            int coverage = Math.Max(0, coverageTarget);
            if (coverage <= 0) { return 0; }

            int fixedSpare = Math.Max(0, fixedSpareTarget);
            double pressure = Math.Max(0.0, Math.Min(0.60, inventoryPressure));

            if (pressure >= 0.50) { fixedSpare = Math.Min(fixedSpare, 1); }
            if (pressure >= 0.60) { fixedSpare = 0; }

            int lossReserve = Math.Min(3, (int)Math.Ceiling(Math.Max(0.0, durableLossEma) * 2.0));
            return coverage + fixedSpare + lossReserve;
        }

        public static PurchasePlan BuildPlan(SmartBuyContext context, IEnumerable<StockSignal> source)
        {
            if (context == null) { throw new ArgumentNullException(nameof(context)); }
            if (source == null) { throw new ArgumentNullException(nameof(source)); }

            var input = source
                .Where(x => x != null &&
                            !string.IsNullOrWhiteSpace(x.ItemId) &&
                            x.UnitPrice >= 0)
                .Select(CloneAndNormalize)
                .ToList();

            double environmentRisk = Clamp01(context.DepartureEnvironmentRisk);
            double learnedStress = EstimateOperationalStress(input);
            double recentStress = Math.Max(Clamp01(context.RecentOperationalStress), learnedStress);
            double forecastRisk = ComposeForecastRisk(environmentRisk, recentStress);
            double inventoryPressure = context.InventoryPressure;
            int spendable = context.SpendableBudget;

            bool compatibleNovelAmmoExists = input.Any(x =>
                x.Kind == SupplyKind.Ammo &&
                x.IsNovelType &&
                x.EquipmentCompatible &&
                x.Available > 0);

            int novelAmmoLimit = context.Profile == SupplyProfile.Quick ? 0 :
                                 context.Profile == SupplyProfile.Standard ? 3 : 6;
            int novelMaterialLimit = context.Profile == SupplyProfile.Quick ? 0 :
                                     context.Profile == SupplyProfile.Standard ? 4 : 6;

            if (!compatibleNovelAmmoExists)
            {
                novelAmmoLimit = Math.Min(novelAmmoLimit, 1);
            }

            if (inventoryPressure >= 0.25)
            {
                novelAmmoLimit = Math.Min(novelAmmoLimit, 1);
                novelMaterialLimit = 0;
            }

            if (!context.AllowNewNovelTypes)
            {
                novelAmmoLimit = 0;
                novelMaterialLimit = 0;
            }

            // Novelty limits are portfolio limits, not per-button-press limits.
            // An unproven novel type that is already onboard/pending continues to
            // occupy one slot until real observed use graduates it from novelty.
            int stockedNovelAmmoTypes = input.Count(x =>
                x.IsNovelType &&
                x.Kind == SupplyKind.Ammo &&
                (x.Owned + x.InCart) > 0);
            int stockedNovelMaterialTypes = input.Count(x =>
                x.IsNovelType &&
                x.Kind == SupplyKind.Material &&
                (x.Owned + x.InCart) > 0);

            novelAmmoLimit = Math.Max(0, novelAmmoLimit - stockedNovelAmmoTypes);
            novelMaterialLimit = Math.Max(0, novelMaterialLimit - stockedNovelMaterialTypes);

            var candidates = new List<Candidate>();
            foreach (StockSignal signal in input)
            {
                if (context.DelegateDurableExecutionToTradePolicy &&
                    signal.Behavior == StockBehavior.Durable)
                {
                    continue;
                }

                int target = ComputeTarget(signal, forecastRisk, inventoryPressure);
                double effectiveOwned = EffectiveOwnedForPlanning(signal);
                int deficit = Math.Max(0, (int)Math.Ceiling(target - effectiveOwned - signal.InCart));
                deficit = Math.Min(deficit, signal.Available);
                if (deficit <= 0) { continue; }

                // Never spray-buy every new ammo type in a large mod pack.
                if (signal.Kind == SupplyKind.Ammo && signal.IsNovelType && compatibleNovelAmmoExists && !signal.EquipmentCompatible)
                {
                    continue;
                }

                // Quick mode is intentionally conservative for entirely new non-survival stock.
                if (context.Profile == SupplyProfile.Quick &&
                    signal.IsNovelType &&
                    signal.Kind != SupplyKind.Critical &&
                    signal.Kind != SupplyKind.Medical &&
                    signal.Kind != SupplyKind.Tool &&
                    !(signal.Behavior == StockBehavior.Durable && signal.CoverageTarget > 0))
                {
                    continue;
                }

                double score = ComputeScore(signal, target, deficit, forecastRisk, inventoryPressure, context.Profile);
                candidates.Add(new Candidate(signal, target, deficit, score));
            }

            candidates = ApplyNoveltyCaps(candidates, novelAmmoLimit, novelMaterialLimit, compatibleNovelAmmoExists);
            candidates = ApplyDemandFamilyBudgets(candidates);

            var result = new PurchasePlan
            {
                InitialSpendableBudget = spendable,
                RemainingSpendableBudget = spendable,
                InventoryPressure = inventoryPressure,
                DepartureEnvironmentRisk = environmentRisk,
                RecentOperationalStress = recentStress,
                ForecastRisk = forecastRisk
            };

            foreach (Candidate candidate in candidates
                .OrderByDescending(x => x.Score)
                .ThenBy(x => x.Signal.UnitPrice)
                .ThenBy(x => x.Signal.ItemId, StringComparer.Ordinal))
            {
                int quantity = MaxAffordableQuantity(
                    result.RemainingSpendableBudget,
                    candidate.Signal.UnitPrice,
                    candidate.Deficit);
                if (quantity <= 0) { continue; }

                int cost = quantity * candidate.Signal.UnitPrice;
                result.Lines.Add(new PurchasePlanLine
                {
                    ItemId = candidate.Signal.ItemId,
                    Quantity = quantity,
                    Target = candidate.Target,
                    UnitPrice = candidate.Signal.UnitPrice,
                    TotalCost = cost,
                    Score = candidate.Score,
                    Reason = BuildReason(candidate.Signal, candidate.Target, candidate.Deficit, environmentRisk, recentStress, forecastRisk, inventoryPressure)
                });
                result.TotalCost += cost;
                result.RemainingSpendableBudget -= cost;
            }

            return result;
        }

        public static int MaxAffordableQuantity(long budget, int unitPrice, int desired)
        {
            int safeDesired = Math.Max(0, desired);
            if (safeDesired == 0 || unitPrice < 0) { return 0; }
            if (unitPrice == 0) { return safeDesired; }
            if (budget <= 0) { return 0; }

            long affordable = budget / unitPrice;
            return (int)Math.Min(safeDesired, Math.Min(int.MaxValue, affordable));
        }

        /// <summary>
        /// Compose the dock-time forecast using only information available before
        /// route/mission selection. Recent real usage is primary; the current station's
        /// surrounding environment is a conservative secondary baseline.
        /// </summary>
        private static double ComposeForecastRisk(double environmentRisk, double recentStress)
        {
            return Clamp01(
                Clamp01(recentStress) * 0.60 +
                Clamp01(environmentRisk) * 0.40);
        }

        /// <summary>
        /// Fallback recent-stress estimator built entirely from signals v1.5 already owns.
        /// It deliberately emphasizes critical/medical/ammo use and uses a top-pressure
        /// average so one unused commodity does not dilute a genuinely hard recent round.
        /// </summary>
        private static double EstimateOperationalStress(List<StockSignal> input)
        {
            var pressures = new List<double>();
            foreach (StockSignal x in input)
            {
                if (x.Behavior == StockBehavior.Durable) { continue; }
                if (x.ExistingTarget <= 0) { continue; }

                double history = Math.Max(x.LearnedAverageConsumption, x.RecentPeakConsumption * 0.70);
                double consumptionRatio = Math.Min(1.0, history / Math.Max(1.0, x.ExistingTarget));
                double pressure = consumptionRatio * 0.65 + x.NearEmptyRate * 0.35;

                double kindWeight;
                switch (x.Kind)
                {
                    case SupplyKind.Critical: kindWeight = 1.00; break;
                    case SupplyKind.Medical: kindWeight = 1.00; break;
                    case SupplyKind.Ammo: kindWeight = 0.95; break;
                    case SupplyKind.Tool: kindWeight = 0.55; break;
                    default: kindWeight = 0.25; break;
                }

                pressures.Add(Clamp01(pressure * kindWeight));
            }

            if (pressures.Count == 0) { return 0.0; }

            double[] top = pressures
                .OrderByDescending(x => x)
                .Take(Math.Min(5, pressures.Count))
                .ToArray();

            return Clamp01(top.Average());
        }

        private static StockSignal CloneAndNormalize(StockSignal x)
        {
            return new StockSignal
            {
                ItemId = x.ItemId.Trim(),
                Kind = x.Kind,
                Behavior = x.Behavior,
                Owned = Math.Max(0, x.Owned),
                EffectiveOwned = x.EffectiveOwned < 0 ? -1.0 : Math.Max(0.0, x.EffectiveOwned),
                CoverageTarget = Math.Max(0, x.CoverageTarget),
                FixedSpareTarget = Math.Max(0, x.FixedSpareTarget),
                DurableLossEma = Math.Max(0.0, x.DurableLossEma),
                InCart = Math.Max(0, x.InCart),
                ExistingTarget = Math.Max(0, x.ExistingTarget),
                Available = Math.Max(0, x.Available),
                UnitPrice = Math.Max(0, x.UnitPrice),
                RegularPrice = Math.Max(0, x.RegularPrice),
                LearnedAverageConsumption = Math.Max(0.0, x.LearnedAverageConsumption),
                RecentPeakConsumption = Math.Max(0.0, x.RecentPeakConsumption),
                NearEmptyRate = Clamp01(x.NearEmptyRate),
                EquipmentCompatible = x.EquipmentCompatible,
                DemandFamily = x.DemandFamily ?? "",
                FamilyOwned = Math.Max(0, x.FamilyOwned),
                FamilyTarget = x.FamilyTarget,
                DemandPriorityBonus = x.DemandPriorityBonus,
                IsNovelType = x.IsNovelType,
                IsManualTarget = x.IsManualTarget
            };
        }

        private static int ComputeTarget(StockSignal x, double forecastRisk, double inventoryPressure)
        {
            if (x.IsManualTarget)
            {
                return x.ExistingTarget;
            }

            if (x.Behavior == StockBehavior.Durable)
            {
                return ComputeDurableTarget(
                    x.CoverageTarget,
                    x.FixedSpareTarget,
                    x.DurableLossEma,
                    inventoryPressure);
            }

            double riskMultiplier = 1.0;
            switch (x.Kind)
            {
                case SupplyKind.Medical:
                    riskMultiplier += forecastRisk * 0.55;
                    break;
                case SupplyKind.Ammo:
                    riskMultiplier += forecastRisk * 0.75;
                    break;
                case SupplyKind.Critical:
                    riskMultiplier += forecastRisk * 0.20;
                    break;
            }

            double bloatMultiplier = 1.0;
            if (x.Kind != SupplyKind.Critical && x.Kind != SupplyKind.Medical)
            {
                bloatMultiplier = Math.Max(0.35, 1.0 - inventoryPressure);
                if (x.Kind == SupplyKind.Ammo && forecastRisk > 0)
                {
                    bloatMultiplier = Math.Max(bloatMultiplier, 0.60 + forecastRisk * 0.20);
                }
            }

            int baseTarget = x.ExistingTarget;
            if (x.Kind == SupplyKind.Ammo &&
                x.FamilyTarget >= 0 &&
                !string.IsNullOrWhiteSpace(x.DemandFamily))
            {
                // Family target represents the required PUBLIC spare reserve. It must
                // be able to create a candidate even when the same ammo type is already
                // abundant inside personal inventories / loaded weapons.
                baseTarget = Math.Max(baseTarget, x.FamilyTarget);
            }

            double target = baseTarget * riskMultiplier * bloatMultiplier;
            return Math.Max(0, (int)Math.Ceiling(target));
        }

        private static double EffectiveOwnedForPlanning(StockSignal x)
        {
            if (x.Behavior != StockBehavior.Durable)
            {
                if (x.Kind == SupplyKind.Ammo &&
                    x.FamilyTarget >= 0 &&
                    !string.IsNullOrWhiteSpace(x.DemandFamily))
                {
                    return Math.Max(0, x.FamilyOwned);
                }
                return x.Owned;
            }
            return x.EffectiveOwned >= 0 ? x.EffectiveOwned : x.Owned;
        }

        private static double ComputeScore(
            StockSignal x,
            int target,
            int deficit,
            double forecastRisk,
            double inventoryPressure,
            SupplyProfile profile)
        {
            double score;
            switch (x.Kind)
            {
                case SupplyKind.Critical: score = 120; break;
                case SupplyKind.Medical: score = 100; break;
                case SupplyKind.Tool: score = 86; break;
                case SupplyKind.Ammo: score = 82; break;
                case SupplyKind.Utility: score = 70; break;
                case SupplyKind.Material: score = 55; break;
                default: score = 15; break;
            }

            double shortageRatio = target <= 0 ? 0.0 : Math.Min(1.0, deficit / (double)Math.Max(1, target));
            score += shortageRatio * 50.0;

            if (x.Behavior == StockBehavior.Consumable)
            {
                double history = Math.Max(x.LearnedAverageConsumption, x.RecentPeakConsumption);
                score += Math.Min(30.0, history * 4.0);
                score += x.NearEmptyRate * 20.0;
            }
            else
            {
                score += Math.Min(18.0, x.DurableLossEma * 12.0);
            }

            if (x.EquipmentCompatible) { score += 34.0; }
            score += x.DemandPriorityBonus;

            if (x.Kind == SupplyKind.Ammo) { score += forecastRisk * 30.0; }
            if (x.Kind == SupplyKind.Medical) { score += forecastRisk * 24.0; }

            if (x.RegularPrice > x.UnitPrice && x.RegularPrice > 0)
            {
                double discount = (x.RegularPrice - x.UnitPrice) / (double)x.RegularPrice;
                score += Math.Min(18.0, discount * 18.0);
            }

            if (x.IsNovelType) { score -= 18.0; }
            if (x.Kind == SupplyKind.Material || x.Kind == SupplyKind.Utility || x.Kind == SupplyKind.Other)
            {
                score -= inventoryPressure * 60.0;
            }

            if (profile == SupplyProfile.Quick &&
                (x.Kind == SupplyKind.Ammo || x.Kind == SupplyKind.Material || x.Kind == SupplyKind.Other))
            {
                score -= 80.0;
            }

            if (profile == SupplyProfile.Combat &&
                (x.Kind == SupplyKind.Ammo || x.Kind == SupplyKind.Medical))
            {
                score += 35.0;
            }

            return score;
        }

        private static List<Candidate> ApplyNoveltyCaps(
            List<Candidate> candidates,
            int novelAmmoLimit,
            int novelMaterialLimit,
            bool compatibleNovelAmmoExists)
        {
            var keep = new HashSet<Candidate>();

            foreach (Candidate c in candidates.Where(c =>
                !c.Signal.IsNovelType ||
                (c.Signal.Owned + c.Signal.InCart) > 0 ||
                c.Signal.Kind == SupplyKind.Critical ||
                c.Signal.Kind == SupplyKind.Medical ||
                c.Signal.Kind == SupplyKind.Tool ||
                (c.Signal.Behavior == StockBehavior.Durable && c.Signal.CoverageTarget > 0) ||
                (c.Signal.EquipmentCompatible &&
                 c.Signal.FamilyTarget >= 0 &&
                 c.Signal.FamilyOwned < c.Signal.FamilyTarget)))
            {
                keep.Add(c);
            }

            IEnumerable<Candidate> novelAmmo = candidates
                .Where(c =>
                    c.Signal.IsNovelType &&
                    c.Signal.Kind == SupplyKind.Ammo &&
                    (c.Signal.Owned + c.Signal.InCart) <= 0);

            if (compatibleNovelAmmoExists)
            {
                novelAmmo = novelAmmo.Where(c => c.Signal.EquipmentCompatible);
            }

            foreach (Candidate c in novelAmmo
                .OrderByDescending(c => c.Score)
                .ThenBy(c => c.Signal.UnitPrice)
                .Take(novelAmmoLimit))
            {
                keep.Add(c);
            }

            foreach (Candidate c in candidates
                .Where(c =>
                    c.Signal.IsNovelType &&
                    c.Signal.Kind == SupplyKind.Material &&
                    (c.Signal.Owned + c.Signal.InCart) <= 0)
                .OrderByDescending(c => c.Score)
                .ThenBy(c => c.Signal.UnitPrice)
                .Take(novelMaterialLimit))
            {
                keep.Add(c);
            }

            // For all other novel utility/other types, v1.6 only buys them if they were already
            // part of v1.5's learned/manual universe (represented here as non-novel).
            return candidates.Where(keep.Contains).ToList();
        }

        private static List<Candidate> ApplyDemandFamilyBudgets(List<Candidate> candidates)
        {
            if (candidates == null || candidates.Count == 0)
            {
                return candidates ?? new List<Candidate>();
            }

            var result = candidates
                .Where(c =>
                    c.Signal.IsManualTarget ||
                    string.IsNullOrWhiteSpace(c.Signal.DemandFamily) ||
                    c.Signal.FamilyTarget < 0)
                .ToList();

            foreach (IGrouping<string, Candidate> group in candidates
                .Where(c =>
                    !c.Signal.IsManualTarget &&
                    !string.IsNullOrWhiteSpace(c.Signal.DemandFamily) &&
                    c.Signal.FamilyTarget >= 0)
                .GroupBy(c => c.Signal.DemandFamily, StringComparer.OrdinalIgnoreCase))
            {
                int familyTarget = group.Max(c => Math.Max(0, c.Signal.FamilyTarget));
                int familyOwned = group.Max(c => Math.Max(0, c.Signal.FamilyOwned));
                int remaining = Math.Max(0, familyTarget - familyOwned);
                if (remaining <= 0) { continue; }

                foreach (Candidate candidate in group
                    .OrderByDescending(c => c.Signal.EquipmentCompatible)
                    .ThenByDescending(c => GetVariantPreference(c.Signal))
                    .ThenByDescending(c => Math.Max(
                        c.Signal.LearnedAverageConsumption,
                        c.Signal.RecentPeakConsumption))
                    .ThenByDescending(c => c.Score)
                    .ThenBy(c => c.Signal.UnitPrice)
                    .ThenBy(c => c.Signal.ItemId, StringComparer.Ordinal))
                {
                    if (remaining <= 0) { break; }
                    int alloc = Math.Min(remaining, Math.Max(0, candidate.Signal.Available));
                    if (alloc <= 0) { continue; }

                    result.Add(new Candidate(
                        candidate.Signal,
                        familyTarget,
                        alloc,
                        candidate.Score));
                    remaining -= alloc;
                }
            }

            return result;
        }

        private static double GetVariantPreference(StockSignal signal)
        {
            string id = signal?.ItemId ?? "";
            double score = 0.0;
            if (id.IndexOf("fmj", StringComparison.OrdinalIgnoreCase) >= 0 ||
                id.IndexOf("standard", StringComparison.OrdinalIgnoreCase) >= 0 ||
                id.IndexOf("basic", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                score += 12.0;
            }
            if (id.IndexOf("ap", StringComparison.OrdinalIgnoreCase) >= 0 ||
                id.IndexOf("armor", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                score += 4.0;
            }
            if (id.IndexOf("incend", StringComparison.OrdinalIgnoreCase) >= 0 ||
                id.IndexOf("explosive", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                score -= 2.0;
            }
            return score;
        }

        private static string BuildReason(
            StockSignal x,
            int target,
            int deficit,
            double environmentRisk,
            double recentStress,
            double forecastRisk,
            double inventoryPressure)
        {
            var reasons = new List<string>
            {
                "deficit=" + deficit,
                "target=" + target
            };
            if (x.EquipmentCompatible) { reasons.Add("equipment-match"); }
            if (!string.IsNullOrWhiteSpace(x.DemandFamily) && x.FamilyTarget >= 0)
            {
                reasons.Add(
                    "family=" + x.DemandFamily +
                    ":" + x.FamilyOwned + "/" + x.FamilyTarget);
            }
            if (forecastRisk > 0 && (x.Kind == SupplyKind.Ammo || x.Kind == SupplyKind.Medical || x.Kind == SupplyKind.Critical))
            {
                reasons.Add("forecast-risk=" + forecastRisk.ToString("0.00"));
                if (environmentRisk > 0) { reasons.Add("departure-environment=" + environmentRisk.ToString("0.00")); }
                if (recentStress > 0) { reasons.Add("recent-stress=" + recentStress.ToString("0.00")); }
            }
            if (inventoryPressure > 0) { reasons.Add("inventory-pressure=" + inventoryPressure.ToString("0.00")); }
            if (x.Behavior == StockBehavior.Durable)
            {
                reasons.Add("durable-coverage=" + x.CoverageTarget);
                reasons.Add("effective-owned=" + EffectiveOwnedForPlanning(x).ToString("0.00"));
                if (x.DurableLossEma > 0) { reasons.Add("durable-loss-ema=" + x.DurableLossEma.ToString("0.00")); }
            }
            else if (x.NearEmptyRate > 0)
            {
                reasons.Add("near-empty=" + x.NearEmptyRate.ToString("0.00"));
            }
            return string.Join(";", reasons);
        }

        private static double Clamp01(double value)
        {
            return Math.Max(0.0, Math.Min(1.0, value));
        }

        private sealed class Candidate
        {
            public StockSignal Signal { get; }
            public int Target { get; }
            public int Deficit { get; }
            public double Score { get; }

            public Candidate(StockSignal signal, int target, int deficit, double score)
            {
                Signal = signal;
                Target = target;
                Deficit = deficit;
                Score = score;
            }
        }
    }
}
