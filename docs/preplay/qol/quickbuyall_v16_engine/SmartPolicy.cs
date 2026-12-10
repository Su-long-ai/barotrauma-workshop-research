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

    public sealed class RouteRiskInput
    {
        /// <summary>Selected connection difficulty on the game's 0..100 scale, if already selected.</summary>
        public double? SelectedConnectionDifficulty { get; set; }

        /// <summary>
        /// Difficulties (0..100) of currently reachable/unlocked outgoing connections.
        /// The adapter filters locked/ineligible routes before passing this list.
        /// </summary>
        public List<double> ReachableConnectionDifficulties { get; } = new List<double>();

        /// <summary>Current/fallback level difficulty on the game's 0..100 scale.</summary>
        public double? CurrentLevelDifficulty { get; set; }

        /// <summary>Known high-risk environmental flag for the selected/forecast route.</summary>
        public bool HasHuntingGrounds { get; set; }
    }

    public sealed class SmartBuyContext
    {
        public SupplyProfile Profile { get; set; }
        public int Balance { get; set; }
        public int CrewCount { get; set; } = 1;
        public double ShipScale { get; set; } = 1.0;
        /// <summary>
        /// 0..1 estimate of the next route/environment before mission acceptance.
        /// Adapter priority: selected connection difficulty; otherwise a conservative
        /// percentile of currently reachable connections; then current level difficulty.
        /// </summary>
        public double RouteRisk { get; set; }

        /// <summary>
        /// 0..1 recent operational stress learned from actual prior-round outcomes
        /// (consumption, near-empty events, repairs/medical pressure when available).
        /// </summary>
        public double RecentOperationalStress { get; set; }

        /// <summary>
        /// Optional 0..1 mission signal. Purchases must remain useful when this is zero,
        /// because station shopping commonly happens before mission acceptance.
        /// </summary>
        public double MissionRisk { get; set; }

        public int ManagedOwnedTotal { get; set; }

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

        public int SpendableBudget
        {
            get
            {
                return Math.Max(0, (int)Math.Floor(Balance * (1.0 - ReserveFraction)));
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
        public int Owned { get; set; }
        public int InCart { get; set; }
        public int ExistingTarget { get; set; }
        public int Available { get; set; }
        public int UnitPrice { get; set; }
        public int RegularPrice { get; set; }
        public double LearnedAverageConsumption { get; set; }
        public double RecentPeakConsumption { get; set; }
        public double NearEmptyRate { get; set; }
        public bool EquipmentCompatible { get; set; }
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
        public double RouteRisk { get; set; }
        public double RecentOperationalStress { get; set; }
        public double MissionRisk { get; set; }
        public double ForecastRisk { get; set; }
        public List<PurchasePlanLine> Lines { get; } = new List<PurchasePlanLine>();
    }

    public static class SmartBuyPolicy
    {
        /// <summary>
        /// Estimate next-route risk before mission acceptance. Barotrauma's campaign
        /// connection/level difficulty uses a 0..100 scale. If no route is selected,
        /// use the 75th percentile of reachable connections to avoid under-supplying
        /// while still avoiding a worst-case/max-only overbuy bias.
        /// </summary>
        public static double EstimateRouteRisk(RouteRiskInput input)
        {
            if (input == null) { return 0.0; }

            double difficulty;
            if (input.SelectedConnectionDifficulty.HasValue)
            {
                difficulty = input.SelectedConnectionDifficulty.Value;
            }
            else if (input.ReachableConnectionDifficulties.Count > 0)
            {
                double[] sorted = input.ReachableConnectionDifficulties
                    .Select(x => Math.Max(0.0, Math.Min(100.0, x)))
                    .OrderBy(x => x)
                    .ToArray();

                int index = Math.Max(0, (int)Math.Ceiling(sorted.Length * 0.75) - 1);
                difficulty = sorted[index];
            }
            else
            {
                difficulty = input.CurrentLevelDifficulty ?? 0.0;
            }

            double risk = Math.Max(0.0, Math.Min(1.0, difficulty / 100.0));
            if (input.HasHuntingGrounds)
            {
                risk = Math.Min(1.0, risk + 0.15);
            }
            return risk;
        }

        public static PurchasePlan BuildPlan(SmartBuyContext context, IEnumerable<StockSignal> source)
        {
            if (context == null) { throw new ArgumentNullException(nameof(context)); }
            if (source == null) { throw new ArgumentNullException(nameof(source)); }

            var input = source
                .Where(x => x != null && !string.IsNullOrWhiteSpace(x.ItemId))
                .Select(CloneAndNormalize)
                .ToList();

            double routeRisk = Clamp01(context.RouteRisk);
            double learnedStress = EstimateOperationalStress(input);
            double recentStress = Math.Max(Clamp01(context.RecentOperationalStress), learnedStress);
            double missionRisk = Clamp01(context.MissionRisk);
            double forecastRisk = ComposeForecastRisk(routeRisk, recentStress, missionRisk);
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

            var candidates = new List<Candidate>();
            foreach (StockSignal signal in input)
            {
                int target = ComputeTarget(signal, forecastRisk, inventoryPressure);
                int deficit = Math.Max(0, target - signal.Owned - signal.InCart);
                deficit = Math.Min(deficit, signal.Available);
                if (deficit <= 0 || signal.UnitPrice <= 0) { continue; }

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
                    signal.Kind != SupplyKind.Tool)
                {
                    continue;
                }

                double score = ComputeScore(signal, target, deficit, forecastRisk, inventoryPressure, context.Profile);
                candidates.Add(new Candidate(signal, target, deficit, score));
            }

            candidates = ApplyNoveltyCaps(candidates, novelAmmoLimit, novelMaterialLimit, compatibleNovelAmmoExists);

            var result = new PurchasePlan
            {
                InitialSpendableBudget = spendable,
                RemainingSpendableBudget = spendable,
                InventoryPressure = inventoryPressure,
                RouteRisk = routeRisk,
                RecentOperationalStress = recentStress,
                MissionRisk = missionRisk,
                ForecastRisk = forecastRisk
            };

            foreach (Candidate candidate in candidates
                .OrderByDescending(x => x.Score)
                .ThenBy(x => x.Signal.UnitPrice)
                .ThenBy(x => x.Signal.ItemId, StringComparer.Ordinal))
            {
                if (result.RemainingSpendableBudget < candidate.Signal.UnitPrice) { continue; }

                int affordable = result.RemainingSpendableBudget / candidate.Signal.UnitPrice;
                int quantity = Math.Min(candidate.Deficit, affordable);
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
                    Reason = BuildReason(candidate.Signal, candidate.Target, candidate.Deficit, routeRisk, recentStress, missionRisk, forecastRisk, inventoryPressure)
                });
                result.TotalCost += cost;
                result.RemainingSpendableBudget -= cost;
            }

            return result;
        }

        /// <summary>
        /// Compose the pre-purchase forecast. Route is primary, real recent stress is
        /// secondary, and mission is only a small optional hint because missions may
        /// not have been accepted yet at shopping time.
        /// </summary>
        private static double ComposeForecastRisk(double routeRisk, double recentStress, double missionRisk)
        {
            return Clamp01(
                Clamp01(routeRisk) * 0.55 +
                Clamp01(recentStress) * 0.35 +
                Clamp01(missionRisk) * 0.10);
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
                Owned = Math.Max(0, x.Owned),
                InCart = Math.Max(0, x.InCart),
                ExistingTarget = Math.Max(0, x.ExistingTarget),
                Available = Math.Max(0, x.Available),
                UnitPrice = Math.Max(0, x.UnitPrice),
                RegularPrice = Math.Max(0, x.RegularPrice),
                LearnedAverageConsumption = Math.Max(0.0, x.LearnedAverageConsumption),
                RecentPeakConsumption = Math.Max(0.0, x.RecentPeakConsumption),
                NearEmptyRate = Clamp01(x.NearEmptyRate),
                EquipmentCompatible = x.EquipmentCompatible,
                IsNovelType = x.IsNovelType,
                IsManualTarget = x.IsManualTarget
            };
        }

        private static int ComputeTarget(StockSignal x, double forecastRisk, double inventoryPressure)
        {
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

            // Manual targets remain authoritative: mission/bloat heuristics must not silently rewrite them.
            if (x.IsManualTarget)
            {
                return x.ExistingTarget;
            }

            double target = x.ExistingTarget * riskMultiplier * bloatMultiplier;
            return Math.Max(0, (int)Math.Ceiling(target));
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

            double history = Math.Max(x.LearnedAverageConsumption, x.RecentPeakConsumption);
            score += Math.Min(30.0, history * 4.0);
            score += x.NearEmptyRate * 20.0;

            if (x.EquipmentCompatible) { score += 34.0; }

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
                c.Signal.Kind == SupplyKind.Critical ||
                c.Signal.Kind == SupplyKind.Medical ||
                c.Signal.Kind == SupplyKind.Tool))
            {
                keep.Add(c);
            }

            IEnumerable<Candidate> novelAmmo = candidates
                .Where(c => c.Signal.IsNovelType && c.Signal.Kind == SupplyKind.Ammo);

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
                .Where(c => c.Signal.IsNovelType && c.Signal.Kind == SupplyKind.Material)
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

        private static string BuildReason(
            StockSignal x,
            int target,
            int deficit,
            double routeRisk,
            double recentStress,
            double missionRisk,
            double forecastRisk,
            double inventoryPressure)
        {
            var reasons = new List<string>
            {
                "deficit=" + deficit,
                "target=" + target
            };
            if (x.EquipmentCompatible) { reasons.Add("equipment-match"); }
            if (forecastRisk > 0 && (x.Kind == SupplyKind.Ammo || x.Kind == SupplyKind.Medical || x.Kind == SupplyKind.Critical))
            {
                reasons.Add("forecast-risk=" + forecastRisk.ToString("0.00"));
                if (routeRisk > 0) { reasons.Add("route-risk=" + routeRisk.ToString("0.00")); }
                if (recentStress > 0) { reasons.Add("recent-stress=" + recentStress.ToString("0.00")); }
                if (missionRisk > 0) { reasons.Add("mission-risk(optional)=" + missionRisk.ToString("0.00")); }
            }
            if (inventoryPressure > 0) { reasons.Add("inventory-pressure=" + inventoryPressure.ToString("0.00")); }
            if (x.NearEmptyRate > 0) { reasons.Add("near-empty=" + x.NearEmptyRate.ToString("0.00")); }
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
