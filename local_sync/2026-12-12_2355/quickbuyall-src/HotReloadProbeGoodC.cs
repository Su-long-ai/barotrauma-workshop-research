using System; using System.IO; using System.Reflection; using Barotrauma.Plugins;
[assembly: AssemblyTitle("QYZ Hot Reload Probe Runtime")]
[assembly: AssemblyCompany("OpenAI")]
[assembly: AssemblyMetadata("GameVersion","1.15.38.1")]
[assembly: AssemblyVersion("9.9.6.0")]
[assembly: AssemblyFileVersion("9.9.6.0")]
namespace QYZHotReloadProbe {
public sealed class ProbeRuntime : IBarotraumaPlugin {
static readonly string Log=Path.Combine("LocalMods","QYZ_HotReload_Server_Test","probe_runtime.log");
public void Init(){Directory.CreateDirectory(Path.GetDirectoryName(Log)??".");File.AppendAllText(Log,$"INIT 9.9.6.0 {DateTime.Now:O}{Environment.NewLine}");}
public void OnContentLoaded(){File.AppendAllText(Log,$"CONTENT 9.9.6.0 {DateTime.Now:O}{Environment.NewLine}");}
public void Dispose(){File.AppendAllText(Log,$"DISPOSE 9.9.6.0 {DateTime.Now:O}{Environment.NewLine}");}
}}
