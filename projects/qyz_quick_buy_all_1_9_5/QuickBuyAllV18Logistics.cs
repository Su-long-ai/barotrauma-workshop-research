using System;
using System.Collections.Generic;
using System.Linq;

namespace QYZ.QuickBuyAll.V18
{
    public enum LogisticsClass
    {
        Ready,
        Reserve,
        Bulk,
        Excess
    }

    public enum PlannedActionKind
    {
        Buy,
        Craft,
        Sell,
        Deconstruct,
        Compress,
        Hold
    }

    public enum EntityPressureBand
    {
        Normal,
        Soft,
        Warning,
        Hard
    }

    /// <summary>
    /// Adapter-neutral inventory row. Ready/Equipped/Carried are physical instances
    /// already present on the player submarine. Protected/Locked are subsets of those
    /// physical instances and therefore reduce usable stock without adding entity burden.
    /// Pending and virtual/deep stock count toward demand coverage but are not current
    /// player-sub physical entities.
    /// </summary>
    public sealed class LogisticsLedgerItem
    {
        public string Id { get; set; } = "";
        public int Ready { get; set; }
        public int Equipped { get; set; }
        public int Carried { get; set; }
        public int Pending { get; set; }
        public int Protected { get; set; }
        public int Locked { get; set; }
        public int Virtual { get; set; }
        public int Deep { get; set; }

        public bool IsBulk { get; set; }
        public LogisticsClass? AdapterClass { get; set; }
        public bool Uncertain { get; set; }

        public int PhysicalOnboard =>
            Math.Max(0, Ready) +
            Math.Max(0, Equipped) +
            Math.Max(0, Carried);

        public int UnusablePhysical =>
            Math.Min(
                PhysicalOnboard,
                Math.Max(0, Protected) + Math.Max(0, Locked));

        public int UsablePhysical => Math.Max(0, PhysicalOnboard - UnusablePhysical);

        public int UsableTotal =>
            UsablePhysical +
            Math.Max(0, Pending) +
            Math.Max(0, Virtual) +
            Math.Max(0, Deep);

        public int KnownTotal =>
            PhysicalOnboard +
            Math.Max(0, Pending) +
            Math.Max(0, Virtual) +
            Math.Max(0, Deep);

        public int PhysicalEntityBurden => PhysicalOnboard;

        public LogisticsClass Class { get; internal set; }
    }

    public sealed class LogisticsLedger
    {
        public IReadOnlyList<LogisticsLedgerItem> Items { get; }
        public int PhysicalEntityBurden => Items.Sum(x => x.PhysicalEntityBurden);

        public LogisticsLedger(IEnumerable<LogisticsLedgerItem> items)
        {
            Items = (items ?? Enumerable.Empty<LogisticsLedgerItem>())
                .Where(x => x != null)
                .ToList();

            foreach (LogisticsLedgerItem item in Items)
            {
                item.Class = Classify(item);
            }
        }

        public static LogisticsLedger Build(IEnumerable<LogisticsLedgerItem> items)
            => new LogisticsLedger(items);

        public static LogisticsClass Classify(LogisticsLedgerItem item)
        {
            if (item == null) { return LogisticsClass.Reserve; }
            if (item.AdapterClass.HasValue) { return item.AdapterClass.Value; }
            if (item.IsBulk) { return LogisticsClass.Bulk; }
            if (item.Protected > 0 || item.Locked > 0 || item.Pending > 0)
            {
                return LogisticsClass.Reserve;
            }
            return LogisticsClass.Ready;
        }
    }

    public sealed class BandInput
    {
        public int BaseTarget { get; set; }
        public int ExistingTarget { get; set; }
        public int ManualTarget { get; set; } = -1;
        public double EmaUse { get; set; }
        public double PeakUse { get; set; }
        public int DurableCoverage { get; set; }
        public int DurableSpare { get; set; }
        public double DurableLossEma { get; set; }
        public bool Durable { get; set; }
    }

    public sealed class InventoryBands
    {
        public int Min { get; set; }
        public int Target { get; set; }
        public int Max { get; set; }
        public bool AutoBuyDisabled { get; set; }

        public static InventoryBands Compute(BandInput input)
        {
            if (input == null)
            {
                return new InventoryBands { AutoBuyDisabled = true };
            }

            // Existing QuickBuyAll semantics: manual target 0 means "do not auto-buy".
            // It is deliberately NOT interpreted as a desired zero stock level.
            if (input.ManualTarget == 0)
            {
                return new InventoryBands
                {
                    Min = 0,
                    Target = 0,
                    Max = int.MaxValue,
                    AutoBuyDisabled = true
                };
            }

            int target;
            if (input.ManualTarget > 0)
            {
                target = input.ManualTarget;
            }
            else if (input.Durable)
            {
                int lossReserve = (int)Math.Ceiling(Math.Max(0.0, input.DurableLossEma) * 2.0);
                target = Math.Max(
                    Math.Max(0, input.ExistingTarget),
                    Math.Max(0, input.DurableCoverage) +
                    Math.Max(0, input.DurableSpare) +
                    Math.Max(0, lossReserve));
            }
            else
            {
                // Do not inherit v1.5's historical 1200 learned-target guardrail as a
                // logistics demand ceiling. Sustained real usage may legitimately imply
                // a larger target; entity-budget policy handles the physical consequence.
                int demandFromEma = (int)Math.Ceiling(Math.Max(0.0, input.EmaUse) * 3.0);
                int demandFromPeak = (int)Math.Ceiling(Math.Max(0.0, input.PeakUse) * 1.75);
                target = Math.Max(
                    Math.Max(Math.Max(0, input.BaseTarget), Math.Max(0, input.ExistingTarget)),
                    Math.Max(demandFromEma, demandFromPeak));
            }

            target = Math.Max(0, target);
            if (target == 0)
            {
                return new InventoryBands { Min = 0, Target = 0, Max = 0 };
            }

            double minRatio = input.Durable ? 0.75 : 0.55;
            double maxRatio = input.Durable ? 1.25 : 1.40;

            int min = Math.Max(1, (int)Math.Floor(target * minRatio));
            int max = Math.Max(
                target,
                (int)Math.Ceiling(
                    target * maxRatio +
                    (input.Durable ? 0.0 : Math.Max(0.0, input.PeakUse) * 0.20)));

            return new InventoryBands
            {
                Min = min,
                Target = target,
                Max = max,
                AutoBuyDisabled = false
            };
        }
    }

    public sealed class PlannerInput
    {
        public string Id { get; set; } = "";
        public LogisticsLedgerItem Ledger { get; set; }
        public InventoryBands Bands { get; set; }

        public bool Emergency { get; set; }
        public bool CanBuy { get; set; } = true;
        public bool CanCraft { get; set; }
        public bool PreferCraft { get; set; }
        public bool CanSell { get; set; }
        public bool ExactInstanceNativePrefixSafe { get; set; }
        public bool SupportsDeconstruction { get; set; }
        public bool SupportsCompression { get; set; }
        public bool RecentlySold { get; set; }
        public bool Uncertain { get; set; }
    }

    public sealed class PlannerOptions
    {
        public int EntityCount { get; set; }
        public int SoftBudget { get; set; } = 4500;
        public int WarningBudget { get; set; } = 5500;
        public int HardBudget { get; set; } = 6500;
        public bool PreviewOnly { get; set; }
    }

    public sealed class PlannedAction
    {
        public string Id { get; set; } = "";
        public PlannedActionKind Kind { get; set; }
        public LogisticsClass StockClass { get; set; }
        public int Quantity { get; set; }
        public bool Executable { get; set; }
        public string Reason { get; set; } = "";
        public InventoryBands Bands { get; set; }
        public int UsableBefore { get; set; }
    }

    public sealed class ShipCapacityMetrics
    {
        public int PhysicalEntities { get; set; }
        public int StructuralBaseline { get; set; }
        public int FixedStorageSlots { get; set; }
        public int FixedStorageContainers { get; set; }
        public int LoosePortableRootItems { get; set; }
    }

    public sealed class EntityBudgetProfile
    {
        public int Soft { get; set; }
        public int Warning { get; set; }
        public int Hard { get; set; }
        public int StructuralBaseline { get; set; }
        public int FixedStorageSlots { get; set; }
        public int FixedStorageContainers { get; set; }
        public int StorageDerivedHard { get; set; }
        public int PerformanceDerivedHard { get; set; }
        public bool Dynamic { get; set; }

        public PlannerOptions ToPlannerOptions(int entityCount, bool previewOnly = false)
        {
            return new PlannerOptions
            {
                EntityCount = Math.Max(0, entityCount),
                SoftBudget = Soft,
                WarningBudget = Warning,
                HardBudget = Hard,
                PreviewOnly = previewOnly
            };
        }
    }

    public static class DynamicEntityBudgetPolicy
    {
        // These are not ship-size thresholds. They are safety rails around the
        // capacity-derived result. The actual thresholds scale with fixed storage
        // capacity and the unavoidable structural entity baseline.
        public const int MinimumHardBudget = 3500;
        public const int BasePerformanceHardBudget = 6500;
        public const int MaximumPerformanceHardBudget = 9000;
        public const int MinimumCargoEntityAllowance = 1500;
        public const int EntitiesPerFixedStorageSlot = 8;

        public static EntityBudgetProfile Compute(ShipCapacityMetrics metrics)
        {
            metrics ??= new ShipCapacityMetrics();

            int structural = Math.Max(0, metrics.StructuralBaseline);
            int slots = Math.Max(0, metrics.FixedStorageSlots);
            int containers = Math.Max(0, metrics.FixedStorageContainers);

            long slotAllowanceLong = Math.Max(
                MinimumCargoEntityAllowance,
                (long)slots * EntitiesPerFixedStorageSlot);
            int slotAllowance = (int)Math.Min(int.MaxValue, slotAllowanceLong);

            long storageDerivedLong = (long)structural + slotAllowance;
            int storageDerivedHard = (int)Math.Min(int.MaxValue, storageDerivedLong);

            int performanceDerivedHard = Math.Clamp(
                BasePerformanceHardBudget + structural / 2,
                BasePerformanceHardBudget,
                MaximumPerformanceHardBudget);

            // A giant submarine can itself legitimately contain more structural items
            // than a generic global cap. Never place HARD below the unavoidable hull
            // baseline; still keep only bounded extra cargo headroom.
            performanceDerivedHard = Math.Max(
                performanceDerivedHard,
                structural + 750);

            int hard = Math.Min(storageDerivedHard, performanceDerivedHard);
            hard = Math.Max(MinimumHardBudget, hard);
            hard = Math.Max(structural + 500, hard);

            int cargoWindow = Math.Max(500, hard - structural);
            int soft = structural + (int)Math.Round(cargoWindow * 0.65);
            int warning = structural + (int)Math.Round(cargoWindow * 0.82);

            soft = Math.Max(structural + 100, soft);
            soft = Math.Min(hard - 2, soft);
            warning = Math.Max(soft + 1, warning);
            warning = Math.Min(hard - 1, warning);

            return new EntityBudgetProfile
            {
                Soft = soft,
                Warning = warning,
                Hard = hard,
                StructuralBaseline = structural,
                FixedStorageSlots = slots,
                FixedStorageContainers = containers,
                StorageDerivedHard = storageDerivedHard,
                PerformanceDerivedHard = performanceDerivedHard,
                Dynamic = true
            };
        }

        public static EntityBudgetProfile FixedFallback(
            int soft = 4500,
            int warning = 5500,
            int hard = 6500)
        {
            return new EntityBudgetProfile
            {
                Soft = soft,
                Warning = warning,
                Hard = hard,
                StructuralBaseline = 0,
                FixedStorageSlots = 0,
                FixedStorageContainers = 0,
                StorageDerivedHard = hard,
                PerformanceDerivedHard = hard,
                Dynamic = false
            };
        }
    }

    public static class EntityBudgetPolicy
    {
        public static EntityPressureBand GetBand(PlannerOptions options)
        {
            options ??= new PlannerOptions();
            int count = Math.Max(0, options.EntityCount);
            if (count >= options.HardBudget) { return EntityPressureBand.Hard; }
            if (count >= options.WarningBudget) { return EntityPressureBand.Warning; }
            if (count >= options.SoftBudget) { return EntityPressureBand.Soft; }
            return EntityPressureBand.Normal;
        }
    }

    public static class ActionPlanner
    {
        public static IReadOnlyList<PlannedAction> Plan(
            IEnumerable<PlannerInput> source,
            PlannerOptions options = null)
        {
            options ??= new PlannerOptions();
            EntityPressureBand pressure = EntityBudgetPolicy.GetBand(options);

            var result = new List<PlannedAction>();
            foreach (PlannerInput input in (source ?? Enumerable.Empty<PlannerInput>())
                .Where(x => x != null)
                .OrderBy(x => x.Id ?? "", StringComparer.Ordinal))
            {
                result.Add(PlanOne(input, options, pressure));
            }
            return result;
        }

        private static PlannedAction PlanOne(
            PlannerInput input,
            PlannerOptions options,
            EntityPressureBand pressure)
        {
            InventoryBands bands = input.Bands ?? new InventoryBands { AutoBuyDisabled = true };
            LogisticsLedgerItem ledger = input.Ledger;

            if (ledger == null)
            {
                return Hold(input, bands, 0, LogisticsClass.Reserve, "missing ledger: fail closed");
            }

            int usable = ledger.UsableTotal;
            LogisticsClass normalClass = ledger.Class;

            if (bands.AutoBuyDisabled)
            {
                return Hold(input, bands, usable, normalClass, "manual target 0: auto-buy disabled; never auto-sell");
            }

            if (input.Uncertain || ledger.Uncertain)
            {
                return Hold(input, bands, usable, normalClass, "uncertain ownership/capability: fail closed");
            }

            // Recently sold is a station-cycle anti-oscillation lock. It prevents both
            // repurchase and another disposal decision during the cooldown window.
            if (input.RecentlySold)
            {
                return Hold(input, bands, usable, normalClass, "anti-oscillation: recently sold");
            }

            if (usable < bands.Min)
            {
                // Under warning pressure, non-emergency reserve growth only restores MIN.
                // At hard pressure, only emergency/survival shortages are allowed to buy.
                int refillTarget = bands.Target;
                if (pressure == EntityPressureBand.Warning && !input.Emergency)
                {
                    refillTarget = bands.Min;
                }
                else if (pressure == EntityPressureBand.Hard)
                {
                    if (!input.Emergency)
                    {
                        return Hold(input, bands, usable, normalClass, "hard entity pressure: defer non-emergency acquisition");
                    }
                    refillTarget = bands.Min;
                }

                int quantity = Math.Max(0, refillTarget - usable);
                if (quantity <= 0)
                {
                    return Hold(input, bands, usable, normalClass, "shortage already covered at pressure-adjusted floor");
                }

                if (input.CanCraft && input.PreferCraft)
                {
                    return new PlannedAction
                    {
                        Id = input.Id,
                        Kind = PlannedActionKind.Craft,
                        StockClass = normalClass,
                        Quantity = quantity,
                        Executable = false,
                        Reason = "below MIN: craft toward refill target (preview-only executor)",
                        Bands = bands,
                        UsableBefore = usable
                    };
                }

                if (input.CanBuy)
                {
                    return new PlannedAction
                    {
                        Id = input.Id,
                        Kind = PlannedActionKind.Buy,
                        StockClass = normalClass,
                        Quantity = quantity,
                        Executable = !options.PreviewOnly,
                        Reason = pressure == EntityPressureBand.Hard
                            ? "hard entity pressure: preserve emergency MIN"
                            : pressure == EntityPressureBand.Warning && !input.Emergency
                                ? "warning entity pressure: restore MIN only"
                                : "below MIN: buy to TARGET",
                        Bands = bands,
                        UsableBefore = usable
                    };
                }

                return Hold(input, bands, usable, normalClass, "below MIN but no safe acquisition executor");
            }

            if (usable <= bands.Max)
            {
                return Hold(input, bands, usable, normalClass, "within MIN/MAX hysteresis band");
            }

            int excess = usable - bands.Max;

            // Disposal/compression never executes automatically in v1.8. The planner may
            // recommend it, but runtime adapters must separately prove an exact executor.
            if ((pressure == EntityPressureBand.Warning || pressure == EntityPressureBand.Hard) &&
                ledger.IsBulk &&
                input.SupportsCompression)
            {
                return new PlannedAction
                {
                    Id = input.Id,
                    Kind = PlannedActionKind.Compress,
                    StockClass = LogisticsClass.Excess,
                    Quantity = excess,
                    Executable = false,
                    Reason = "entity pressure: compress BULK excess before disposal",
                    Bands = bands,
                    UsableBefore = usable
                };
            }

            if (input.SupportsDeconstruction)
            {
                return new PlannedAction
                {
                    Id = input.Id,
                    Kind = PlannedActionKind.Deconstruct,
                    StockClass = LogisticsClass.Excess,
                    Quantity = excess,
                    Executable = false,
                    Reason = "above MAX: deconstruct excess (preview-only executor)",
                    Bands = bands,
                    UsableBefore = usable
                };
            }

            if (input.CanSell)
            {
                return new PlannedAction
                {
                    Id = input.Id,
                    Kind = PlannedActionKind.Sell,
                    StockClass = LogisticsClass.Excess,
                    Quantity = excess,
                    Executable = false,
                    Reason = input.ExactInstanceNativePrefixSafe
                        ? "above MAX: exact-prefix-safe sale candidate; v1.8 keeps sale preview-only"
                        : "above MAX: sale candidate lacks exact-instance commit proof",
                    Bands = bands,
                    UsableBefore = usable
                };
            }

            return Hold(input, bands, usable, LogisticsClass.Excess, "above MAX but no safe excess handler");
        }

        private static PlannedAction Hold(
            PlannerInput input,
            InventoryBands bands,
            int usable,
            LogisticsClass stockClass,
            string reason)
        {
            return new PlannedAction
            {
                Id = input?.Id ?? "",
                Kind = PlannedActionKind.Hold,
                StockClass = stockClass,
                Quantity = 0,
                Executable = false,
                Reason = reason,
                Bands = bands,
                UsableBefore = usable
            };
        }
    }
}
