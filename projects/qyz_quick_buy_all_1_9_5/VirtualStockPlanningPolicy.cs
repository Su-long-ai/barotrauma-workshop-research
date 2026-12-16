using System;

namespace QYZ.QuickBuyAll.V18
{
    public static class VirtualStockPlanningPolicy
    {
        public static int SaturatingNonNegativeInt(double value)
        {
            if (double.IsNaN(value) || value <= 0.0) { return 0; }
            if (double.IsPositiveInfinity(value) || value >= int.MaxValue)
            {
                return int.MaxValue;
            }
            return (int)Math.Floor(value + 1e-9);
        }

        public static double EffectiveUnits(int count, double perUnitEquivalent)
        {
            if (count <= 0) { return 0.0; }
            double unit = Math.Max(0.0, Math.Min(1.0, perUnitEquivalent));
            return count * unit;
        }

        public static int BoundedCoverageAssets(
            int virtualCount,
            int targetCount,
            int alreadyRepresented)
        {
            int available = Math.Max(0, virtualCount);
            int target = Math.Max(0, targetCount);
            int represented = Math.Max(0, alreadyRepresented);
            return Math.Min(available, Math.Max(0, target - represented));
        }

        public static bool ShouldDeferAutoMutation(
            bool providerDetected,
            bool snapshotComplete)
            => providerDetected && !snapshotComplete;

        public static int RemainingFamilyDeficit(
            int target,
            double physicalEquivalent,
            double virtualEquivalent,
            int futureReserved)
        {
            double owned =
                Math.Max(0.0, physicalEquivalent) +
                Math.Max(0.0, virtualEquivalent) +
                Math.Max(0, futureReserved);
            return Math.Max(0, (int)Math.Ceiling(Math.Max(0, target) - owned));
        }
    }
}
