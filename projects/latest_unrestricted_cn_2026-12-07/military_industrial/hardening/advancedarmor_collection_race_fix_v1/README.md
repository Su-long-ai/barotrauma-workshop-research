# AdvancedArmor wearable-resource collection race fix

A Windows client crash on Barotrauma 1.15.38.1 / AdvancedArmor 5.0.5 was bound to AdvancedArmor.AdvancedArmorPlateSystem.ServiceWearableLoadedResources.

The exception was System.InvalidOperationException: Collection was modified after the enumerator was instantiated. with LinkedList<T>.Enumerator.MoveNext -> Enumerable.Any -> ServiceWearableLoadedResources -> GameMain.Update.

The existing QYZ AdvancedArmor repair-tag bridge now installs one narrow Harmony finalizer on that method. It suppresses only that exact InvalidOperationException message; all other exceptions propagate unchanged. Existing repair-tag behavior is untouched.

The same heavy campaign/M-65 client path entered the round after the fix and no newer crash report was produced during the observed retest. The existing owner/private support Workshop item was updated in place and remained private; collection membership was not changed.

Source SHA-256: 8992e706c2c867c356b3e16df1a813832791d11c77aeb5b4083766b8fd169a74.

Old exact-final payload evidence is stale because the support bytes changed. Load/round are supported as PASS_PROFILE; historical repair-tag content/behavior evidence remains relevant because that code is unchanged.
