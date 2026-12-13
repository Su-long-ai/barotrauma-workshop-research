using System;
using System.Collections.Generic;
using System.Linq;

namespace QYZ.QuickBuyAll.V17
{
    internal sealed class SaleReceipt
    {
        public int PlannedCount { get; set; }
        public int AcceptedCount { get; set; }
        public int QuotedValue { get; set; }
        public int ActualPlayerGain { get; set; }
        public int ActualMerchantDebit { get; set; }

        public bool QuantityMatched => AcceptedCount == PlannedCount;
        public bool QuoteMatched => ActualPlayerGain == QuotedValue;
        public bool BalanceMatched => ActualPlayerGain == ActualMerchantDebit;
    }

    internal static class SaleReceiptPolicy
    {
        public static SaleReceipt Evaluate(
            IEnumerable<string> plannedInstanceKeys,
            IEnumerable<string> beforeSoldInstanceKeys,
            IEnumerable<string> afterSoldInstanceKeys,
            long playerBalanceBefore,
            long playerBalanceAfter,
            int merchantBalanceBefore,
            int merchantBalanceAfter,
            int quotedValue)
        {
            var planned = new HashSet<string>(
                (plannedInstanceKeys ?? Array.Empty<string>())
                    .Where(x => !string.IsNullOrWhiteSpace(x)),
                StringComparer.Ordinal);
            var before = new HashSet<string>(
                (beforeSoldInstanceKeys ?? Array.Empty<string>())
                    .Where(x => !string.IsNullOrWhiteSpace(x)),
                StringComparer.Ordinal);
            var after = new HashSet<string>(
                (afterSoldInstanceKeys ?? Array.Empty<string>())
                    .Where(x => !string.IsNullOrWhiteSpace(x)),
                StringComparer.Ordinal);

            int accepted = planned.Count(key => !before.Contains(key) && after.Contains(key));
            long gain = playerBalanceAfter - playerBalanceBefore;
            long debit = (long)merchantBalanceBefore - merchantBalanceAfter;

            return new SaleReceipt
            {
                PlannedCount = planned.Count,
                AcceptedCount = accepted,
                QuotedValue = Math.Max(0, quotedValue),
                ActualPlayerGain = ClampNonnegativeInt(gain),
                ActualMerchantDebit = ClampNonnegativeInt(debit)
            };
        }

        private static int ClampNonnegativeInt(long value)
        {
            if (value <= 0) { return 0; }
            return (int)Math.Min(int.MaxValue, value);
        }
    }
}
