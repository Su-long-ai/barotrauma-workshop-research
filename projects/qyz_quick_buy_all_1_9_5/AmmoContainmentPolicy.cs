namespace QYZ.QuickBuyAll.V17
{
    internal static class AmmoContainmentPolicy
    {
        public static bool IsPublicVirtualSpareOwner(
            bool removedOrDeconstructionMarked,
            bool portableAmmoAggregate,
            bool weaponOrTurret,
            bool loaderOrAmmoSource,
            bool nestedInCharacter,
            bool blockedAncestor)
        {
            return
                !removedOrDeconstructionMarked &&
                !portableAmmoAggregate &&
                !weaponOrTurret &&
                !loaderOrAmmoSource &&
                !nestedInCharacter &&
                !blockedAncestor;
        }

        public static bool IsPortableAmmoAggregate(
            bool ownerIsAmmo,
            bool strongAmmoAggregateIdentity,
            bool hasParentInventory,
            bool isPickableUnattachedHoldable)
        {
            if (!ownerIsAmmo) { return false; }

            // Explicit ammo-box / handheld-ammo identity means the item itself is the
            // counted ammo aggregate even if a mod mounts/attaches it to the submarine.
            if (strongAmmoAggregateIdentity) { return true; }

            // Otherwise only portable/nested ammo-classified items suppress their
            // children. A fixed storage cabinet with a broad "ammo" name/tag does not.
            return hasParentInventory || isPickableUnattachedHoldable;
        }
    }
}
