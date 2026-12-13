using System;

namespace QYZ.QuickBuyAll.V17
{
    internal static class StationTradeEpochPolicy
    {
        public static string BuildStationKey(
            string saveIdentity,
            int mapIndex,
            string locationIdentity,
            string roundEpoch)
        {
            return Normalize(saveIdentity) + "|" +
                   mapIndex.ToString(System.Globalization.CultureInfo.InvariantCulture) + "|" +
                   Normalize(locationIdentity) + "|" +
                   NormalizeEpoch(roundEpoch);
        }

        public static bool IsNewTradeEpoch(string previousKey, string currentKey)
            => !string.Equals(
                previousKey ?? "",
                currentKey ?? "",
                StringComparison.OrdinalIgnoreCase);

        private static string Normalize(string value)
            => (value ?? "").Trim().ToLowerInvariant();

        private static string NormalizeEpoch(string value)
        {
            string epoch = (value ?? "").Trim();
            return string.IsNullOrWhiteSpace(epoch) ? "0" : epoch;
        }
    }
}
