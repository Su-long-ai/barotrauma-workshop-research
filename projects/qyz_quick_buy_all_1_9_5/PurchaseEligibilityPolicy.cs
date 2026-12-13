namespace QYZ.QuickBuyAll.V17
{
    internal static class PurchaseEligibilityPolicy
    {
        public static bool IsEligible(
            bool canBeBoughtFromStore,
            bool canCharacterBuy,
            bool reputationMet,
            bool requiresUnlock,
            bool hasUnlockedStoreItem)
        {
            if (!canBeBoughtFromStore) { return false; }
            if (!canCharacterBuy) { return false; }
            if (!reputationMet) { return false; }
            if (requiresUnlock && !hasUnlockedStoreItem) { return false; }
            return true;
        }
    }
}
