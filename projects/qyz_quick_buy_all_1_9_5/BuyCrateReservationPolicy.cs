using System;
using System.Collections.Generic;
using System.Linq;

namespace QYZ.QuickBuyAll.V17
{
    internal sealed class BuyCrateReservationEntry
    {
        public string StoreKey { get; set; } = "";
        public string ItemId { get; set; } = "";
        public int Quantity { get; set; }
        public int MaxAvailable { get; set; }
        public int UnitPrice { get; set; }
        public bool Eligible { get; set; }
    }

    internal sealed class BuyCrateReservations
    {
        public Dictionary<string, int> ByItemId { get; } =
            new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
        public Dictionary<string, int> ByStoreItem { get; } =
            new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
        public int TotalQuantity { get; set; }
        public long ReservedCost { get; set; }

        public int GetItemQuantity(string itemId)
            => Get(ByItemId, Normalize(itemId));

        public int GetStoreItemQuantity(string storeKey, string itemId)
            => Get(ByStoreItem, ComposeStoreItemKey(storeKey, itemId));

        internal static string ComposeStoreItemKey(string storeKey, string itemId)
            => Normalize(storeKey) + "|" + Normalize(itemId);

        private static int Get(Dictionary<string, int> source, string key)
            => source != null && source.TryGetValue(key ?? "", out int value)
                ? Math.Max(0, value)
                : 0;

        private static string Normalize(string value)
            => (value ?? "").Trim().ToLowerInvariant();
    }

    internal static class BuyCrateReservationPolicy
    {
        public static BuyCrateReservations Build(
            IEnumerable<BuyCrateReservationEntry> entries)
        {
            var result = new BuyCrateReservations();
            if (entries == null) { return result; }

            long totalQuantity = 0;
            long totalCost = 0;

            foreach (BuyCrateReservationEntry entry in entries.Where(e => e != null))
            {
                if (!entry.Eligible ||
                    string.IsNullOrWhiteSpace(entry.StoreKey) ||
                    string.IsNullOrWhiteSpace(entry.ItemId) ||
                    entry.Quantity <= 0 ||
                    entry.UnitPrice < 0)
                {
                    continue;
                }

                int quantity = Math.Min(
                    Math.Max(0, entry.Quantity),
                    Math.Max(0, entry.MaxAvailable));
                if (quantity <= 0) { continue; }

                Add(
                    result.ByItemId,
                    entry.ItemId,
                    quantity);
                Add(
                    result.ByStoreItem,
                    BuyCrateReservations.ComposeStoreItemKey(
                        entry.StoreKey,
                        entry.ItemId),
                    quantity);

                totalQuantity += quantity;
                totalCost += (long)quantity * entry.UnitPrice;
            }

            result.TotalQuantity = (int)Math.Min(int.MaxValue, totalQuantity);
            result.ReservedCost = Math.Max(0L, totalCost);
            return result;
        }

        public static Dictionary<string, int> MergeWithPending(
            IDictionary<string, int> pending,
            BuyCrateReservations cart)
        {
            var result = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            if (pending != null)
            {
                foreach (var pair in pending)
                {
                    Add(result, pair.Key, Math.Max(0, pair.Value));
                }
            }
            if (cart?.ByItemId != null)
            {
                foreach (var pair in cart.ByItemId)
                {
                    Add(result, pair.Key, Math.Max(0, pair.Value));
                }
            }
            return result;
        }

        public static int CombinedCashReserve(int baseReserve, long cartReservedCost)
        {
            long total = Math.Max(0, baseReserve) + Math.Max(0L, cartReservedCost);
            return (int)Math.Min(int.MaxValue, total);
        }

        private static void Add(
            Dictionary<string, int> target,
            string key,
            int quantity)
        {
            if (target == null || string.IsNullOrWhiteSpace(key) || quantity <= 0) { return; }
            string normalized = key.Trim().ToLowerInvariant();
            target.TryGetValue(normalized, out int old);
            long combined = (long)Math.Max(0, old) + quantity;
            target[normalized] = (int)Math.Min(int.MaxValue, combined);
        }
    }
}
