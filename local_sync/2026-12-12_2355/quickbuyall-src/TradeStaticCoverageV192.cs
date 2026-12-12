using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Text.RegularExpressions;
using System.Xml.Linq;
using QuickBuyAllMod;

internal static class TradeStaticCoverageV192
{
    private sealed class Row
    {
        public string Id { get; set; } = "";
        public string Package { get; set; } = "";
        public string File { get; set; } = "";
        public bool PotentiallyStoreSold { get; set; }
        public bool PotentiallyPlayerSellable { get; set; }
        public string Disposition { get; set; } = "";
        public string SupplyKind { get; set; } = "";
        public string Family { get; set; } = "";
        public int BaseTarget { get; set; }
        public double Confidence { get; set; }
        public string Reason { get; set; } = "";
        public string[] Tags { get; set; } = Array.Empty<string>();
        public string[] Components { get; set; } = Array.Empty<string>();
    }

    private static string A(XElement e, string name)
        => e.Attributes().FirstOrDefault(a => a.Name.LocalName.Equals(name, StringComparison.OrdinalIgnoreCase))?.Value ?? "";

    private static bool BoolAttr(XElement e, string name, bool fallback)
    {
        string s = A(e, name);
        if (string.IsNullOrWhiteSpace(s)) return fallback;
        return s.Equals("true", StringComparison.OrdinalIgnoreCase) || s == "1";
    }

    private static int IntAttr(XElement e, string name, int fallback)
        => int.TryParse(A(e, name), out int v) ? v : fallback;

    private static bool HasDirect(XElement e, string name)
        => e.Elements().Any(x => x.Name.LocalName.Equals(name, StringComparison.OrdinalIgnoreCase));

    private static IEnumerable<XElement> PriceNodes(XElement item)
        => item.Elements().Where(x => x.Name.LocalName.Equals("Price", StringComparison.OrdinalIgnoreCase));

    private static bool PotentiallyStoreSold(XElement item)
    {
        foreach (var price in PriceNodes(item))
        {
            bool parentSold = BoolAttr(price, "sold", true);
            bool soldEverywhere = BoolAttr(price, "soldeverywhere", true);
            var children = price.Elements().Where(x => x.Name.LocalName.Equals("Price", StringComparison.OrdinalIgnoreCase)).ToList();
            if (children.Count == 0 && parentSold && soldEverywhere) return true;
            foreach (var child in children)
            {
                if (BoolAttr(child, "sold", parentSold)) return true;
            }
        }
        return false;
    }

    private static string Resolve(
        string filelist,
        string raw,
        string gameRoot,
        IReadOnlyDictionary<string, string> packageDirs)
    {
        string modDir = Path.GetDirectoryName(filelist) ?? gameRoot;
        string s = Regex.Replace(
            raw,
            @"%ModDir:([^%]+)%",
            m => packageDirs.TryGetValue(m.Groups[1].Value, out string dir) ? dir : m.Value,
            RegexOptions.IgnoreCase);
        s = s.Replace("%ModDir%", modDir, StringComparison.OrdinalIgnoreCase)
             .Replace('/', Path.DirectorySeparatorChar);
        if (Path.IsPathRooted(s)) return Path.GetFullPath(s);
        return Path.GetFullPath(Path.Combine(gameRoot, s));
    }

    public static int Main(string[] args)
    {
        string gameRoot = args.Length > 0 ? args[0] : @"D:\steam\steamapps\common\Barotrauma";
        string config = Path.Combine(gameRoot, "config_player.xml");
        string output = Path.Combine(gameRoot, "LocalMods", "QuickBuyAll", "static_trade_coverage_v192.json");

        var errors = new List<string>();
        var rowsById = new Dictionary<string, Row>(StringComparer.OrdinalIgnoreCase);
        var configDoc = XDocument.Load(config, LoadOptions.SetLineInfo);

        var packagePaths = new List<string> { Path.Combine(gameRoot, "Content", "ContentPackages", "Vanilla.xml") };
        packagePaths.AddRange(
            configDoc.Descendants()
                .Where(x => x.Name.LocalName.Equals("package", StringComparison.OrdinalIgnoreCase))
                .Select(x => A(x, "path"))
                .Where(x => !string.IsNullOrWhiteSpace(x))
                .Select(x => Path.IsPathRooted(x) ? x : Path.Combine(gameRoot, x)));

        var packageDirs = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        foreach (string filelistRaw in packagePaths.Distinct(StringComparer.OrdinalIgnoreCase))
        {
            try
            {
                string candidate = Path.GetFullPath(filelistRaw);
                if (!File.Exists(candidate)) continue;
                XDocument d = XDocument.Load(candidate);
                string n = A(d.Root, "name");
                if (!string.IsNullOrWhiteSpace(n))
                    packageDirs[n] = Path.GetDirectoryName(candidate) ?? gameRoot;
            }
            catch { }
        }

        int packageCount = 0, itemFileCount = 0, itemNodeCount = 0, pricedNodeCount = 0;
        foreach (string filelistRaw in packagePaths.Distinct(StringComparer.OrdinalIgnoreCase))
        {
            string filelist = Path.GetFullPath(filelistRaw);
            if (!File.Exists(filelist))
            {
                errors.Add("missing filelist: " + filelist);
                continue;
            }

            XDocument fl;
            try { fl = XDocument.Load(filelist); }
            catch (Exception ex)
            {
                errors.Add("filelist parse: " + filelist + " :: " + ex.Message);
                continue;
            }
            packageCount++;
            string packageName = A(fl.Root, "name");
            foreach (var entry in fl.Descendants().Where(x => x.Name.LocalName.Equals("Item", StringComparison.OrdinalIgnoreCase)))
            {
                string raw = A(entry, "file");
                if (string.IsNullOrWhiteSpace(raw)) continue;
                string itemFile;
                try { itemFile = Resolve(filelist, raw, gameRoot, packageDirs); }
                catch (Exception ex)
                {
                    errors.Add("resolve: " + raw + " :: " + ex.Message);
                    continue;
                }
                if (!File.Exists(itemFile))
                {
                    errors.Add("missing item file: " + itemFile);
                    continue;
                }

                itemFileCount++;
                XDocument doc;
                try { doc = XDocument.Load(itemFile, LoadOptions.PreserveWhitespace); }
                catch (Exception ex)
                {
                    errors.Add("item parse: " + itemFile + " :: " + ex.Message);
                    continue;
                }

                foreach (var e in doc.Descendants().Where(x => !string.IsNullOrWhiteSpace(A(x, "identifier"))))
                {
                    itemNodeCount++;
                    var priceNodes = PriceNodes(e).ToList();
                    if (priceNodes.Count == 0) continue;
                    pricedNodeCount++;

                    string id = TradeItemClassifier.NormalizeToken(A(e, "identifier"));
                    if (string.IsNullOrWhiteSpace(id)) continue;

                    string tagsText = A(e, "tags");
                    var tags = new HashSet<string>(
                        tagsText.Split(new[]{',',';'}, StringSplitOptions.RemoveEmptyEntries)
                            .Select(TradeItemClassifier.NormalizeToken)
                            .Where(x => !string.IsNullOrWhiteSpace(x)),
                        StringComparer.OrdinalIgnoreCase);

                    string name = A(e, "name");
                    string category = A(e, "category");
                    string subcategory = A(e, "subcategory");
                    string elementName = e.Name.LocalName;
                    var components = new HashSet<string>(
                        e.Elements()
                            .Select(x => TradeItemClassifier.NormalizeToken(x.Name.LocalName))
                            .Where(x => !string.IsNullOrWhiteSpace(x)),
                        StringComparer.OrdinalIgnoreCase);
                    string search = string.Join(" ", new[]{id, name, category, subcategory, elementName}
                        .Concat(tags));

                    bool recipeBacked = HasDirect(e, "Fabricate") || HasDirect(e, "Deconstruct");
                    int maxStack = IntAttr(e, "maxstacksize", 1);
                    bool isModded = !filelist.StartsWith(Path.Combine(gameRoot, "Content"), StringComparison.OrdinalIgnoreCase)
                                 && !filelist.StartsWith(Path.Combine(gameRoot, "DLC"), StringComparison.OrdinalIgnoreCase);

                    var c = TradeItemClassifier.ClassifyDescriptor(new TradeItemDescriptor
                    {
                        ItemId = id,
                        SearchText = search,
                        Tags = tags,
                        ComponentNames = components,
                        MaxStackSize = Math.Max(1, maxStack),
                        RecipeBacked = recipeBacked,
                        IsModded = isModded,
                        HideInMenus = BoolAttr(e, "hideinmenus", false),
                        IsDangerous = BoolAttr(e, "isdangerous", false),
                        CanBeBoughtSomewhere = PotentiallyStoreSold(e)
                    });

                    var row = new Row
                    {
                        Id = id,
                        Package = packageName,
                        File = itemFile,
                        PotentiallyStoreSold = PotentiallyStoreSold(e),
                        PotentiallyPlayerSellable = !A(e, "canbesold").Equals("false", StringComparison.OrdinalIgnoreCase),
                        Disposition = c.Disposition.ToString(),
                        SupplyKind = c.SupplyKind.ToString(),
                        Family = c.DurableFamily ?? "",
                        BaseTarget = c.BaseTarget,
                        Confidence = Math.Round(c.Confidence, 3),
                        Reason = c.Reason ?? "",
                        Tags = tags.OrderBy(x => x, StringComparer.Ordinal).ToArray(),
                        Components = components.OrderBy(x => x, StringComparer.Ordinal).ToArray()
                    };

                    // Later enabled packages override earlier ones.
                    rowsById[id] = row;
                }
            }
        }

        var rows = rowsById.Values
            .Where(r => r.PotentiallyStoreSold || r.PotentiallyPlayerSellable)
            .OrderBy(r => r.Id, StringComparer.OrdinalIgnoreCase)
            .ToList();
        var holds = rows.Where(r => r.Disposition == TradeDisposition.ProtectedHold.ToString()).ToList();
        var potentialStore = rows.Where(r => r.PotentiallyStoreSold).ToList();
        var potentialStoreHolds = potentialStore.Where(r => r.Disposition == TradeDisposition.ProtectedHold.ToString()).ToList();

        var payload = new
        {
            schema = "qyz-static-trade-prefab-preaudit-v192",
            generated_at = DateTime.Now.ToString("O"),
            note = "Static superset pre-audit from enabled Item XML Price definitions; not a replacement for live buycoverage.",
            packages = packageCount,
            item_files = itemFileCount,
            item_nodes = itemNodeCount,
            priced_nodes = pricedNodeCount,
            unique_trade_price_prefabs = rows.Count,
            potentially_store_sold = potentialStore.Count,
            adaptive = rows.Count(r => r.Disposition == TradeDisposition.AdaptiveConsumable.ToString()),
            durable = rows.Count(r => r.Disposition == TradeDisposition.DurablePortfolio.ToString()),
            surplus_commodity = rows.Count(r => r.Disposition == TradeDisposition.SurplusCommodity.ToString()),
            explicit_hold = holds.Count,
            potentially_store_sold_hold = potentialStoreHolds.Count,
            hold_reason_counts = holds.GroupBy(r => r.Reason).OrderByDescending(g => g.Count()).ToDictionary(g => g.Key, g => g.Count()),
            hold_packages = holds.GroupBy(r => r.Package).OrderByDescending(g => g.Count()).Take(30).ToDictionary(g => g.Key, g => g.Count()),
            errors = errors.Take(200).ToArray(),
            error_count = errors.Count,
            store_hold_sample = potentialStoreHolds.Take(300).ToArray(),
            all_hold_sample = holds.Take(500).ToArray(),
            all_rows = rows.Take(5000).ToArray()
        };

        File.WriteAllText(output, JsonSerializer.Serialize(payload, new JsonSerializerOptions { WriteIndented = true }));
        Console.WriteLine(JsonSerializer.Serialize(new
        {
            payload.packages,
            payload.item_files,
            payload.unique_trade_price_prefabs,
            payload.potentially_store_sold,
            payload.adaptive,
            payload.durable,
            payload.explicit_hold,
            payload.potentially_store_sold_hold,
            payload.error_count,
            output
        }, new JsonSerializerOptions { WriteIndented = true }));

        Console.WriteLine("TOP STORE-SOLD HOLDS:");
        foreach (var h in potentialStoreHolds.Take(80))
            Console.WriteLine($"{h.Id}\t{h.Package}\t{h.Reason}\t{string.Join(",", h.Tags)}\t[{string.Join(",", h.Components)}]");

        return 0;
    }
}
