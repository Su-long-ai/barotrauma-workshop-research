using System;
using Steamworks;
using Steamworks.Data;
using Steamworks.Ugc;

Environment.CurrentDirectory = @"D:/steam/steamapps/common/Barotrauma";
SteamClient.Init(602960, true);
try
{
    ulong id = 3852787651UL;
    string folder = @"D:/baro_mod_sources/qyz-advancedarmor-bridge-renderfix-20261212";
    var before = await Item.GetAsync((PublishedFileId)id);
    if (!before.HasValue) throw new Exception("AdvancedArmor bridge item not found");
    Console.WriteLine($"BEFORE title={before.Value.Title} visibility={before.Value.Visibility} updated={before.Value.Updated:O}");
    if (before.Value.Visibility != Visibility.Private) throw new Exception("Refusing non-private item");
    var result = await before.Value.Edit()
        .WithContent(folder)
        .WithChangeLog("Stability: suppress exact AdvancedArmor wearable enumeration race and disable unstable AdvancedArmor client native/PBR render hooks while preserving gameplay, items, armor and repair logic.")
        .SubmitAsync(null, null);
    Console.WriteLine($"SUBMIT success={result.Success} result={result.Result}");
    if (!result.Success) throw new Exception($"upload failed: {result.Result}");
    await Task.Delay(1200);
    var after = await Item.GetAsync((PublishedFileId)id);
    Console.WriteLine($"AFTER title={after?.Title} visibility={after?.Visibility} updated={after?.Updated:O}");
}
finally { SteamClient.Shutdown(); }
