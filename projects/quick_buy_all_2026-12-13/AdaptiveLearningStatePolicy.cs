using System;

namespace QuickBuyAllMod
{
    internal sealed class LearningSanitizeResult
    {
        public bool Applies { get; set; }
        public bool Changed { get; set; }
        public int LearnedTarget { get; set; }
        public double EmaUse { get; set; }
        public double PeakUse { get; set; }
        public double DepletionScore { get; set; }
        public long TotalObservedUse { get; set; }
        public int Observations { get; set; }
        public int LastEffectiveCount { get; set; }
    }

    internal static class AdaptiveLearningStatePolicy
    {
        public static LearningSanitizeResult Evaluate(
            TradeItemClassification classification,
            int manualTarget,
            int maxManualTarget,
            int learnedTarget,
            double emaUse,
            double peakUse,
            double depletionScore,
            long totalObservedUse,
            int observations,
            int lastEffectiveCount)
        {
            classification ??= new TradeItemClassification
            {
                Disposition = TradeDisposition.ProtectedHold,
                BaseTarget = 0,
                Reason = "missing-classification"
            };

            bool protectedHold =
                classification.Disposition == TradeDisposition.ProtectedHold;
            bool nonLearnableUtility =
                classification.Disposition == TradeDisposition.AdaptiveConsumable &&
                !classification.AdaptiveConsumptionLearningEnabled;
            bool dominantLegacyDiscontinuity =
                ConsumptionObservationPolicy.LooksLikeLegacyDominantDiscontinuity(
                    classification,
                    peakUse,
                    totalObservedUse);

            if (!protectedHold && !nonLearnableUtility && !dominantLegacyDiscontinuity)
            {
                return new LearningSanitizeResult
                {
                    Applies = false,
                    Changed = false,
                    LearnedTarget = learnedTarget,
                    EmaUse = emaUse,
                    PeakUse = peakUse,
                    DepletionScore = depletionScore,
                    TotalObservedUse = totalObservedUse,
                    Observations = observations,
                    LastEffectiveCount = lastEffectiveCount
                };
            }

            int target = manualTarget >= 0
                ? Math.Clamp(manualTarget, 0, Math.Max(0, maxManualTarget))
                : protectedHold
                    ? 0
                    : Math.Max(0, classification.BaseTarget);

            bool changed =
                learnedTarget != target ||
                emaUse != 0 ||
                peakUse != 0 ||
                depletionScore != 0 ||
                totalObservedUse != 0 ||
                observations != 0 ||
                lastEffectiveCount != -1;

            return new LearningSanitizeResult
            {
                Applies = true,
                Changed = changed,
                LearnedTarget = target,
                EmaUse = 0,
                PeakUse = 0,
                DepletionScore = 0,
                TotalObservedUse = 0,
                Observations = 0,
                LastEffectiveCount = -1
            };
        }
    }
}
