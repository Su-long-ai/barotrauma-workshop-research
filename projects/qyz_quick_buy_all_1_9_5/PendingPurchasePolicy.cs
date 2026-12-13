using System;
using System.Collections.Generic;

namespace QYZ.QuickBuyAll.V17
{
    internal sealed class PendingPurchaseEntry
    {
        public string ItemId { get; set; } = "";
        public int Quantity { get; set; }
        public bool Delivered { get; set; }
    }

    internal static class PendingPurchasePolicy
    {
        public static Dictionary<string, int> BuildCounts(
            IEnumerable<PendingPurchaseEntry> source,
            out int totalPending)
        {
            var result = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            totalPending = 0;

            if (source == null) { return result; }

            foreach (PendingPurchaseEntry entry in source)
            {
                if (entry == null || entry.Delivered || entry.Quantity <= 0) { continue; }
                string id = (entry.ItemId ?? "").Trim().ToLowerInvariant();
                if (string.IsNullOrWhiteSpace(id)) { continue; }

                if (result.TryGetValue(id, out int old))
                    result[id] = old + entry.Quantity;
                else
                    result[id] = entry.Quantity;

                totalPending += entry.Quantity;
            }

            return result;
        }
    }
}
