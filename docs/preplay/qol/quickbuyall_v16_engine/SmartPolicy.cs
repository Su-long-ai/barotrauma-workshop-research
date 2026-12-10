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

    public sealed class SmartBuyContext
    {
        public SupplyProfile Profile { get; set; }
        public int Balance { get; set; }
        public int CrewCount { get; set; } = 1;
        public double ShipScale { get; set; } = 1.0;
        public double EnvironmentRisk { get; set; }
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
        public double EnvironmentRisk { get; set; }
        public List<PurchasePlanLine> Lines { get; } = new List<PurchasePlanLine>();
    }

    public static class SmartBuyPolicy
    {
        /// <summary>
        /// Compute a bounded preparedness signal before any route is selected.
        /// The caller should pass all currently reachable outgoing connection
        /// difficulties from the current campaign location (normally 0..100).
        /// Historical consumption remains authoritative through ExistingTarget;
        /// this signal is only a secondary preparedness modifier.
        /// </summary>
        public static double ComputeEnvironmentRisk(IEnumerable<double> outgoingDifficulties)
        {
            if (outgoingDifficulties == null) { return 0.0; }

            double[] values = outgoingDifficulties
                .Where(x => !double.IsNaN(x) && !double.IsInfinity(x))
                .Select(x => Math.Max(0.0, Math.Min(100.0, x)))
                .ToArray();

            if (values.Length == 0) { return 0.0; }

            double average = values.Average();
            double maximum = values.Max();

            // Average difficulty represents the normal neighborhood;
            // maximum difficulty keeps one dangerous available route visible
            // without pretending that route has already been selected.
            return Clamp01((average * 0.70 + maximum * 0.30) / 100.0);
        }

        public static PurchasePlan BuildPlan(SmartBuyContext context, IEnumerable<StockSignal> source)
        {
            if (context == null) { throw new ArgumentNullException(nameof(context)); }
            if (source == null) { throw new ArgumentNullException(nameof(source)); }

            var input = source
                .Where(x => x != null && !string.IsNullOrWhiteSpace(x.ItemId))
                .Select(CloneAndNormalize)
                .ToList();

            double environmentRisk = Clamp01(context.EnvironmentRisk);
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
                int target = ComputeTarget(signal, environmentRisk, inventoryPressure);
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

                double score = ComputeScore(signal, target, deficit, environmentRisk, inventoryPressure, context.Profile);
                candidates.Add(new Candidate(signal, target, deficit, score));
            }

            candidates = ApplyNoveltyCaps(candidates, novelAmmoLimit, novelMaterialLimit, compatibleNovelAmmoExists);

            var result = new PurchasePlan
            {
                InitialSpendableBudget = spendable,
                RemainingSpendableBudget = spendable,
                InventoryPressure = inventoryPressure,
                EnvironmentRisk = environmentRisk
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
                    Reason = BuildReason(candidate.Signal, candidate.Target, candidate.Deficit, environmentRisk, inventoryPressure)
                });
                result.TotalCost += cost;
                result.RemainingSpendableBudget -= cost;
            }

            return result;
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

        private static int ComputeTarget(StockSignal x, double environmentRisk, double inventoryPressure)
        {
            double environmentMultiplier = 1.0;
            switch (x.Kind)
            {
                case SupplyKind.Medical:
                    environmentMultiplier += environmentRisk * 0.30;
                    break;
                case SupplyKind.Ammo:
                    environmentMultiplier += environmentRisk * 0.40;
                    break;
                case SupplyKind.Critical:
                    environmentMultiplier += environmentRisk * 0.15;
                    break;
            }

            double bloatMultiplier = 1.0;
            if (x.Kind != SupplyKind.Critical && x.Kind != SupplyKind.Medical)
            {
                bloatMultiplier = Math.Max(0.35, 1.0 - inventoryPressure);
                if (x.Kind == SupplyKind.Ammo && environmentRisk > 0)
                {
                    bloatMultiplier = Math.Max(bloatMultiplier, 0.55 + environmentRisk * 0.15);
                }
            }

            // Manual targets remain authoritative: environment/bloat heuristics must not silently rewrite them.
            if (x.IsManualTarget)
            {
                return x.ExistingTarget;
            }

            double target = x.ExistingTarget * environmentMultiplier * bloatMultiplier;
            return Math.Max(0, (int)Math.Ceiling(target));
        }

        private static double ComputeScore(
            StockSignal x,
            int target,
            int deficit,
            double environmentRisk,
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

            if (x.Kind == SupplyKind.Ammo) { score += environmentRisk * 18.0; }
            if (x.Kind == SupplyKind.Medical) { score += environmentRisk * 14.0; }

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
            double environmentRisk,
            double inventoryPressure)
        {
            var reasons = new List<string>
            {
                "deficit=" + deficit,
                "target=" + target
            };
            if (x.EquipmentCompatible) { reasons.Add("equipment-match"); }
            if (environmentRisk > 0 && (x.Kind == SupplyKind.Ammo || x.Kind == SupplyKind.Medical || x.Kind == SupplyKind.Critical))
            {
                reasons.Add("environment-risk=" + environmentRisk.ToString("0.00"));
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
