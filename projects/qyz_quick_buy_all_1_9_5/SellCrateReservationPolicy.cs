using System;
using System.Collections.Generic;
using System.Linq;

namespace QYZ.QuickBuyAll.V17
{
    internal sealed class SellCrateReservationEntry
    {
        public string ItemId { get; set; } = "";
        public int Quantity { get; set; }
        public int MaxSellable { get; set; }
        public int UnitValue { get; set; }
        public bool Eligible { get; set; } = true;
    }

    internal sealed class SellCrateReservations
    {
        public Dictionary<string, int> ByItemId { get; } =
            new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
        public int TotalQuantity { get; set; }
        public int ReservedMerchantBalance { get; set; }

        public int GetItemQuantity(string itemId)
        {
            string key = Normalize(itemId);
            return ByItemId.TryGetValue(key, out int value)
                ? Math.Max(0, value)
                : 0;
        }

        public bool ContainsItem(string itemId)
            => GetItemQuantity(itemId) > 0;

        private static string Normalize(string value)
            => (value ?? "").Trim().ToLowerInvariant();
    }

    internal static class SellCrateReservationPolicy
    {
        public static SellCrateReservations Build(
            IEnumerable<SellCrateReservationEntry> entries)
        {
            var result = new SellCrateReservations();
            if (entries == null) { return result; }

            long totalQuantity = 0;
            long reservedMerchantBalance = 0;

            foreach (SellCrateReservationEntry entry in entries.Where(e => e != null))
            {
                if (!entry.Eligible ||
                    string.IsNullOrWhiteSpace(entry.ItemId) ||
                    entry.Quantity <= 0 ||
                    entry.UnitValue < 0)
                {
                    continue;
                }

                int quantity = Math.Min(
                    Math.Max(0, entry.Quantity),
                    Math.Max(0, entry.MaxSellable));
                if (quantity <= 0) { continue; }

                string key = entry.ItemId.Trim().ToLowerInvariant();
                result.ByItemId.TryGetValue(key, out int old);
                long combined = (long)Math.Max(0, old) + quantity;
                result.ByItemId[key] = (int)Math.Min(int.MaxValue, combined);

                totalQuantity += quantity;
                reservedMerchantBalance += (long)quantity * entry.UnitValue;
            }

            result.TotalQuantity = (int)Math.Min(int.MaxValue, totalQuantity);
            result.ReservedMerchantBalance =
                (int)Math.Min(int.MaxValue, Math.Max(0L, reservedMerchantBalance));
            return result;
        }

        public static int AvailableMerchantBalance(
            int merchantBalance,
            SellCrateReservations reservations)
        {
            long available =
                (long)Math.Max(0, merchantBalance) -
                Math.Max(0, reservations?.ReservedMerchantBalance ?? 0);
            return (int)Math.Max(0L, Math.Min(int.MaxValue, available));
        }
    }
}
