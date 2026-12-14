namespace QYZ.QuickBuyAll.V17
{
    internal static class AmmoContainmentPolicy
    {
        public static bool IsPortableAmmoAggregate(
            bool ownerIsAmmo,
            bool hasParentInventory,
            bool isPickableUnattachedHoldable)
        {
            if (!ownerIsAmmo) { return false; }
            return hasParentInventory || isPickableUnattachedHoldable;
        }
    }
}
