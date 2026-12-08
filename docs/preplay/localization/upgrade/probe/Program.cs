using System.Reflection;
using System.Runtime.Loader;
using System.Security.Cryptography;
using System.Text.Json;
using System.Xml.Linq;
using QYZ.B0.BetterHealthAnnouncement;

static string Digest(string path) => Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(path))).ToLowerInvariant();
static void Check(bool predicate, string code) { if (!predicate) throw new InvalidOperationException(code); }
if (args.Length != 4) return 2;
var mode = args[0];
var game = Path.GetFullPath(args[1]); var assembly = Path.GetFullPath(args[2]); var incoming = Path.GetFullPath(args[3]);
Check(mode is "present" or "late", "MODE");
Check(Digest(assembly) == "f134dffb37257c172c6753c443480959fda4b5ea9658b39c6d08c4f540ae889c", "BHU_DLL");
Check(Digest(incoming) == "cedc70b96b56d0ea8c65ca926ebacd54b65ac291cc9bdb1a7e40df9f43e5743a", "PUBLIC_ORIGINAL_ANNOUNCEMENTS");
var load = AssemblyLoadContext.Default;
load.Resolving += (context, name) =>
{
    string candidate = Path.Combine(game, name.Name + ".dll");
    return File.Exists(candidate) ? context.LoadFromAssemblyPath(candidate) : null;
};
using var shim = new AnnouncementLocalePlugin();
if (mode == "late") shim.PreInitPatching();
var loaded = load.LoadFromAssemblyPath(assembly);
var t = loaded.GetType("BetterHealthUI.BetterHealthUIMod+AnnouncementManager", throwOnError:true)!;
var scope = BindingFlags.NonPublic | BindingFlags.Static;
var read = t.GetMethod("ReadLocalizedContent", scope)!;
var resolve = t.GetMethod("ResolveText", scope)!;
var notices = XDocument.Load(incoming).Root!.Elements("announcement").ToArray();
Check(notices.Length == 7, "RECORD_COUNT");
var rows = new List<(Dictionary<string,string> values,string fallback,string id)>();
foreach (var a in notices)
{
    string id = a.Attribute("id")!.Value;
    foreach (string field in new[]{"title","body"})
    {
        var values = new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase);
        var input = new object?[]{a,field,values,null};
        read.Invoke(null,input);
        Check(values.TryGetValue("SimplifiedChinese", out var old) && !string.IsNullOrWhiteSpace(old)
              && !values.ContainsKey("Simplified Chinese") && values.ContainsKey("English") && values.ContainsKey("Russian"),
              "LOADED_OLD_ALIAS");
        rows.Add((values,(string?)input[3]??"",id));
    }
}
string Actual(Dictionary<string,string> values, string language, string fallback = "", string id = "") =>
    (string) resolve.Invoke(null, new object[]{values,language,"English",fallback,id})!;
if (mode == "present")
{
    foreach(var row in rows)
        Check(Actual(row.values,"Simplified Chinese",row.fallback,row.id)==row.values["English"], "UNPATCHED_FALLBACK");
    shim.PreInitPatching(); shim.Initialize(); shim.OnLoadCompleted();
}
// In late mode, require success before OnLoadCompleted: only the verified live
// AssemblyLoad callback could have installed the prefix.
foreach (var row in rows)
{
    Check(Actual(row.values,"Simplified Chinese",row.fallback,row.id)==row.values["SimplifiedChinese"],"PRESENTATION_ALIAS");
    Check(Actual(row.values,"English",row.fallback,row.id)==row.values["English"],"ENGLISH_CHANGED");
    Check(Actual(row.values,"Russian",row.fallback,row.id)==row.values["Russian"],"RUSSIAN_CHANGED");
}
if (mode == "late") { shim.Initialize(); shim.OnLoadCompleted(); }
var both = new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase)
    {["English"]="fallback",["Simplified Chinese"]="current",["SimplifiedChinese"]="legacy"};
Check(Actual(both,"Simplified Chinese") == "current", "CANONICAL_WAS_OVERRIDDEN");
var noData = new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase)
    {["English"]="fallback",["SimplifiedChinese"]=" "};
Check(Actual(noData,"Simplified Chinese") == "fallback", "BLANK_ALIAS");
Check(Actual(both,"Traditional Chinese") == "fallback", "TRADITIONAL_CHANGED");
shim.Dispose();
foreach(var row in rows)
    Check(Actual(row.values,"Simplified Chinese",row.fallback,row.id)==row.values["English"],"ROLLBACK_PREFIX_REMAINS");
Console.WriteLine(JsonSerializer.Serialize(new{mode, status="EXACT_COMPILED_PLUGIN_RESOLVER_PASS",
    opened_real_compiled_client_dll=true, game_entrypoint_invoked=false, game_menu_called=false,
    player_preferences_or_saves_read=false, original_announcement_fields=rows.Count,
    simplified_chinese_fixed=rows.Count, other_languages_unchanged=true,
    dispose_restored_original_english=true, graphical_client="NOT_RUN" }));
return 0;
