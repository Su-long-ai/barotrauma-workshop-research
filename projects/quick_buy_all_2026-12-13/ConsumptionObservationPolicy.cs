using System;

namespace QuickBuyAllMod
{
    internal sealed class ConsumptionObservationDecision
    {
        public int RawDrop { get; set; }
        public int AcceptedUse { get; set; }
        public int CredibleLimit { get; set; }
        public bool Quarantined { get; set; }
        public string Reason { get; set; } = "";
    }

    internal static class ConsumptionObservationPolicy
    {
        public static ConsumptionObservationDecision Evaluate(
            TradeItemClassification classification,
            int previousCount,
            int currentCount,
            int crewCount)
        {
            previousCount = Math.Max(0, previousCount);
            currentCount = Math.Max(0, currentCount);
            crewCount = Math.Max(1, crewCount);

            int rawDrop = Math.Max(0, previousCount - currentCount);
            if (rawDrop <= 0)
            {
                return new ConsumptionObservationDecision
                {
                    RawDrop = 0,
                    AcceptedUse = 0,
                    CredibleLimit = 0,
                    Quarantined = false,
                    Reason = "no-drop"
                };
            }

            classification ??= new TradeItemClassification
            {
                Disposition = TradeDisposition.ProtectedHold,
                SupplyKind = QYZ.QuickBuyAll.V16.SupplyKind.Other,
                BaseTarget = 0,
                Reason = "missing-classification"
            };

            int baseTarget = Math.Max(1, classification.BaseTarget);
            int limit;

            switch (classification.SupplyKind)
            {
                // Medical stock is the category where a large one-off disappearance is
                // overwhelmingly more likely to be transfer/sale/save-state discontinuity
                // than genuine treatment. Scale with crew, but keep the ceiling finite.
                case QYZ.QuickBuyAll.V16.SupplyKind.Medical:
                    limit = Math.Max(24, Math.Max(baseTarget * 2, crewCount * 4));
                    break;

                // Reactor fuel / critical consumables can legitimately move in larger lots.
                case QYZ.QuickBuyAll.V16.SupplyKind.Critical:
                    limit = Math.Max(64, Math.Max(baseTarget * 4, crewCount * 10));
                    break;

                // Crafting can burn bulk materials quickly, so leave generous room.
                case QYZ.QuickBuyAll.V16.SupplyKind.Material:
                    limit = Math.Max(128, Math.Max(baseTarget * 6, crewCount * 20));
                    break;

                // Combat can consume large ammunition stacks in one route.
                case QYZ.QuickBuyAll.V16.SupplyKind.Ammo:
                    limit = Math.Max(192, Math.Max(baseTarget * 10, crewCount * 32));
                    break;

                // Utility items are normally non-learnable, but fail safely if called.
                case QYZ.QuickBuyAll.V16.SupplyKind.Utility:
                    limit = 0;
                    break;

                default:
                    limit = Math.Max(64, Math.Max(baseTarget * 4, crewCount * 12));
                    break;
            }

            // Never let a corrupted category consume the old v1.8 global 2000-item
            // ceiling. Category-aware limits are intentionally much tighter.
            limit = Math.Min(512, Math.Max(0, limit));

            bool quarantined = limit <= 0 || rawDrop > limit;
            return new ConsumptionObservationDecision
            {
                RawDrop = rawDrop,
                AcceptedUse = quarantined ? 0 : rawDrop,
                CredibleLimit = limit,
                Quarantined = quarantined,
                Reason = quarantined ? "single-item-discontinuity" : "credible-drop"
            };
        }

        public static int GetLegacyDominantDropThreshold(TradeItemClassification classification)
        {
            classification ??= new TradeItemClassification
            {
                Disposition = TradeDisposition.ProtectedHold,
                SupplyKind = QYZ.QuickBuyAll.V16.SupplyKind.Other,
                BaseTarget = 0,
                Reason = "missing-classification"
            };

            int baseTarget = Math.Max(1, classification.BaseTarget);
            return classification.SupplyKind switch
            {
                QYZ.QuickBuyAll.V16.SupplyKind.Medical => Math.Max(48, baseTarget * 2),
                QYZ.QuickBuyAll.V16.SupplyKind.Critical => Math.Max(96, baseTarget * 4),
                QYZ.QuickBuyAll.V16.SupplyKind.Material => Math.Max(160, baseTarget * 5),
                QYZ.QuickBuyAll.V16.SupplyKind.Ammo => Math.Max(256, baseTarget * 10),
                _ => Math.Max(96, baseTarget * 4)
            };
        }

        public static bool LooksLikeLegacyDominantDiscontinuity(
            TradeItemClassification classification,
            double peakUse,
            long totalObservedUse)
        {
            if (classification == null ||
                classification.Disposition != TradeDisposition.AdaptiveConsumable ||
                !classification.AdaptiveConsumptionLearningEnabled ||
                totalObservedUse <= 0)
            {
                return false;
            }

            int threshold = GetLegacyDominantDropThreshold(classification);
            return peakUse >= threshold &&
                   peakUse >= totalObservedUse * 0.75;
        }
    }
}
