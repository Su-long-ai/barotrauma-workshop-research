using System;

namespace QYZ.QuickBuyAll.V17
{
    internal static class NativeTransactionSafetyPolicy
    {
        public static int MaxSafePurchaseQuantity(
            int desired,
            int unitPrice,
            long playerBalance,
            int storeBalance)
        {
            int safeDesired = Math.Max(0, desired);
            if (safeDesired == 0 || unitPrice < 0) { return 0; }
            if (unitPrice == 0) { return safeDesired; }

            long safePlayerBalance = Math.Max(0L, playerBalance);
            long storeHeadroom = (long)int.MaxValue - storeBalance;
            if (storeHeadroom <= 0) { return 0; }

            long byProduct = int.MaxValue / (long)unitPrice;
            long byPlayer = safePlayerBalance / unitPrice;
            long byStore = storeHeadroom / unitPrice;
            long safe = Math.Min(
                safeDesired,
                Math.Min(byProduct, Math.Min(byPlayer, byStore)));

            return (int)Math.Max(0L, Math.Min(int.MaxValue, safe));
        }

        public static bool CanCommitSaleValue(
            int quotedValue,
            long playerBalance,
            int availableMerchantBalance,
            int maxPlayerMoney)
        {
            if (quotedValue < 0 || availableMerchantBalance < 0 || maxPlayerMoney < 0)
            {
                return false;
            }

            long safeBalance = Math.Max(0L, playerBalance);
            long playerRoom = (long)maxPlayerMoney - safeBalance;
            if (playerRoom < 0) { return false; }

            return quotedValue <= availableMerchantBalance &&
                   quotedValue <= playerRoom;
        }

        public static int RemainingPlayerMoneyRoom(
            long playerBalance,
            int maxPlayerMoney)
        {
            long room = (long)Math.Max(0, maxPlayerMoney) - Math.Max(0L, playerBalance);
            return (int)Math.Max(0L, Math.Min(int.MaxValue, room));
        }
    }
}
