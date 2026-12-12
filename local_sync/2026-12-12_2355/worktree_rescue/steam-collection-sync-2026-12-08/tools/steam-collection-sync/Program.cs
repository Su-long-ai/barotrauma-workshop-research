using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Steamworks;
using Steamworks.Data;
using Steamworks.Ugc;

static async Task<T> Pump<T>(Task<T> task)
{
    while (!task.IsCompleted)
    {
        SteamClient.RunCallbacks();
        await Task.Delay(35);
    }
    SteamClient.RunCallbacks();
    return await task;
}

static async Task<bool> AddDependency(ulong collectionId, ulong childId)
{
    PublishedFileId parent = collectionId;
    PublishedFileId child = childId;
    return await Pump(new Item(parent).AddDependency(child));
}

static string[] ReadChildren(Item item)
{
    var flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
    var field = typeof(Item).GetField("Children", flags);
    var property = typeof(Item).GetProperty("Children", flags);
    var value = field?.GetValue(item) ?? property?.GetValue(item);
    return value is PublishedFileId[] ids
        ? ids.Select(x => x.ToString()).ToArray()
        : Array.Empty<string>();
}

static string Arg(string[] args, string name, string? fallback = null)
{
    var index = Array.IndexOf(args, name);
    if (index < 0) return fallback ?? throw new ArgumentException($"Missing {name}");
    if (index + 1 >= args.Length) throw new ArgumentException($"Missing value for {name}");
    return args[index + 1];
}

static HashSet<ulong> ReadManifest(string path, out int rawCount)
{
    var ids = new List<ulong>();
    foreach (var raw in File.ReadAllLines(path, Encoding.UTF8))
    {
        var line = raw.Trim().TrimStart('\uFEFF');
        if (line.Length == 0 || line.StartsWith('#')) continue;
        if (!ulong.TryParse(line, out var id) || id == 0)
            throw new InvalidDataException($"Invalid Workshop ID in {path}: {raw}");
        ids.Add(id);
    }
    rawCount = ids.Count;
    var unique = ids.ToHashSet();
    if (unique.Count != rawCount)
        throw new InvalidDataException($"Manifest contains {rawCount - unique.Count} duplicate IDs.");
    return unique;
}

static async Task<Item> LoadCollection(ulong id)
{
    var page = await Pump(Query.Collections.WithFileId(new[] { (PublishedFileId)id })
        .WithChildren(true).GetPageAsync(1));
    if (page is null) throw new InvalidOperationException($"Steam query failed for collection {id}.");
    var item = page.Value.Entries.FirstOrDefault();
    if (item.Id == 0) throw new InvalidOperationException($"Collection {id} is not visible to the logged-in Steam account.");
    return item;
}

var gameDir = Arg(args, "--game-dir", Environment.GetEnvironmentVariable("BAROTRAUMA_GAME_DIR")
    ?? @"D:\steam\steamapps\common\Barotrauma");
var manifestPath = Path.GetFullPath(Arg(args, "--manifest"));
var reportPath = Path.GetFullPath(Arg(args, "--report"));
var collectionId = ulong.Parse(Arg(args, "--collection"));
var apply = args.Contains("--apply", StringComparer.OrdinalIgnoreCase);

if (!Directory.Exists(gameDir)) throw new DirectoryNotFoundException($"Barotrauma game folder not found: {gameDir}");
if (!File.Exists(Path.Combine(gameDir, "Facepunch.Steamworks.Win64.dll")))
    throw new FileNotFoundException("Facepunch.Steamworks.Win64.dll not found in game folder.");

Console.OutputEncoding = new UTF8Encoding(false);
Directory.SetCurrentDirectory(gameDir);
Environment.SetEnvironmentVariable("SteamAppId", "602960");
Environment.SetEnvironmentVariable("PATH", gameDir + Path.PathSeparator + Environment.GetEnvironmentVariable("PATH"));

var manifest = ReadManifest(manifestPath, out var manifestCount);
var manifestText = (await File.ReadAllTextAsync(manifestPath, Encoding.UTF8)).TrimStart('\uFEFF');
var normalizedManifest = manifestText.Replace("\r\n", "\n").Replace("\r", "\n");
var manifestHash = Convert.ToHexString(SHA256.HashData(new UTF8Encoding(false).GetBytes(normalizedManifest))).ToLowerInvariant();
var added = new List<Dictionary<string, object?>>();

SteamClient.Init(602960, false);
try
{
    if (!SteamClient.IsValid || !SteamClient.IsLoggedOn)
        throw new InvalidOperationException("Steam must be running and logged in before syncing.");

    var collection = await LoadCollection(collectionId);
    var ownerVerified = collection.Owner.Id == SteamClient.SteamId;
    var visibility = collection.Visibility.ToString();

    if (!ownerVerified)
        throw new InvalidOperationException("The logged-in Steam account does not own this collection.");
    if (visibility != "Private")
        throw new InvalidOperationException($"Refusing to manage collection because visibility is {visibility}, not Private.");

    var actual = ReadChildren(collection).Select(ulong.Parse).ToHashSet();
    var missing = manifest.Except(actual).OrderBy(x => x).ToArray();

    Console.WriteLine($"COLLECTION id={collectionId} title={collection.Title} visibility={visibility} owner_verified={ownerVerified}");
    Console.WriteLine($"COUNTS manifest={manifestCount} actual={actual.Count} present={manifest.Intersect(actual).Count()} missing={missing.Length} extra={actual.Except(manifest).Count()}");
    Console.WriteLine($"MODE {(apply ? "ADD_MISSING_ONLY" : "DRY_RUN")}");
    foreach (var id in actual.Except(manifest).OrderBy(x => x)) Console.WriteLine($"EXTRA id={id}");
    foreach (var method in typeof(Item).GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic).Where(m => m.Name.Contains("Dependency"))) Console.WriteLine("UGC_METHOD " + method);

    if (apply)
    {
        foreach (var id in missing)
        {
            var ok = await AddDependency(collectionId, id);
            added.Add(new Dictionary<string, object?> { ["id"] = id.ToString(), ["success"] = ok });
            Console.WriteLine($"ADD id={id} success={ok}");
            await Task.Delay(250);
        }
    }

    collection = await LoadCollection(collectionId);
    var finalChildren = ReadChildren(collection);
    actual = finalChildren.Select(ulong.Parse).ToHashSet();
    var finalMissing = manifest.Except(actual).OrderBy(x => x).Select(x => x.ToString()).ToArray();
    var report = new Dictionary<string, object?>
    {
        ["schemaVersion"] = 1,
        ["generatedUtc"] = DateTimeOffset.UtcNow.ToString("O"),
        ["collectionId"] = collectionId.ToString(),
        ["collectionTitle"] = collection.Title,
        ["visibility"] = collection.Visibility.ToString(),
        ["ownerVerified"] = collection.Owner.Id == SteamClient.SteamId,
        ["verificationSource"] = "Facepunch.Steamworks ISteamUGC collection query in the logged-in owner session",
        ["manifestSha256"] = manifestHash,
        ["manifestCount"] = manifestCount,
        ["manifestPresentCount"] = manifest.Intersect(actual).Count(),
        ["missingCount"] = finalMissing.Length,
        ["missingIds"] = finalMissing,
        ["actualCount"] = actual.Count,
        ["extraCount"] = actual.Except(manifest).Count(),
        ["extraIdsOmitted"] = true,
        ["duplicateManifestCount"] = 0,
        ["duplicateChildCount"] = finalChildren.Length - actual.Count,
        ["addedCount"] = added.Count(x => Equals(x["success"], true)),
        ["addResults"] = added,
        ["applyRequested"] = apply,
        ["noRemovals"] = true,
        ["noPrivacyChanges"] = true,
        ["isSynced"] = finalMissing.Length == 0 && collection.Visibility.ToString() == "Private"
    };

    Directory.CreateDirectory(Path.GetDirectoryName(reportPath)!);
    await File.WriteAllTextAsync(reportPath,
        JsonSerializer.Serialize(report, new JsonSerializerOptions { WriteIndented = true }) + Environment.NewLine,
        new UTF8Encoding(false));

    Console.WriteLine($"REPORT {reportPath}");
    Console.WriteLine($"SYNCED {report["isSynced"]}");
    if (finalMissing.Length > 0) Environment.ExitCode = 2;
}
finally
{
    SteamClient.Shutdown();
}
