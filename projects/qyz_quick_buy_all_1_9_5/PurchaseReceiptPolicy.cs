using System;

namespace QYZ.QuickBuyAll.V17
{
    internal static class PurchaseReceiptPolicy
    {
        public static int AcceptedQuantity(int beforePending, int afterPending, int requested)
        {
            int safeRequested = Math.Max(0, requested);
            long delta = (long)Math.Max(0, afterPending) - Math.Max(0, beforePending);
            if (delta <= 0 || safeRequested == 0) { return 0; }
            return (int)Math.Min(safeRequested, Math.Min(int.MaxValue, delta));
        }

        public static bool CanPersistLocalReceiptState(bool isSingleplayer)
            => isSingleplayer;

        public static bool ShouldPersistStationLedger(bool isSingleplayer, int acceptedQuantity)
            => CanPersistLocalReceiptState(isSingleplayer) && acceptedQuantity > 0;
    }
}
