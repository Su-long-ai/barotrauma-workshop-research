using System;

namespace QYZ.QuickBuyAll.V192
{
    public static class SurplusCommodityPolicy
    {
        public static int ComputeHysteresisReserve(int targetReserve)
        {
            int target = Math.Max(0, targetReserve);
            int additive = target + Math.Max(2, (int)Math.Ceiling(target * 0.25));
            int proportional = (int)Math.Ceiling(target * 1.50);
            return Math.Max(additive, proportional);
        }

        public static int ComputeSafeSaleQuantity(
            int owned,
            int targetReserve,
            int nativeSellableCount,
            int unitValue,
            int remainingStoreBalance,
            bool protectedItem,
            int maxPerCycle = 128)
        {
            if (protectedItem || owned <= 0 || nativeSellableCount <= 0 ||
                unitValue <= 0 || remainingStoreBalance <= 0 || maxPerCycle <= 0)
            {
                return 0;
            }

            int reserve = ComputeHysteresisReserve(targetReserve);
            int surplus = Math.Max(0, owned - reserve);
            if (surplus <= 0) { return 0; }

            int affordable = remainingStoreBalance / unitValue;
            if (affordable <= 0) { return 0; }

            return Math.Min(
                Math.Min(surplus, nativeSellableCount),
                Math.Min(affordable, maxPerCycle));
        }
    }
}
