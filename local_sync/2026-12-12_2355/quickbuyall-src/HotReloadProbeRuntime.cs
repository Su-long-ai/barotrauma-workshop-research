using System;
using System.IO;
using System.Reflection;
using Barotrauma.Plugins;

[assembly: AssemblyTitle("QYZ Hot Reload Probe Runtime")]
[assembly: AssemblyCompany("OpenAI")]
[assembly: AssemblyMetadata("GameVersion", "1.15.38.1")]
#if PROBE_B
[assembly: AssemblyVersion("9.9.4.0")]
[assembly: AssemblyFileVersion("9.9.4.0")]
#else
[assembly: AssemblyVersion("9.9.3.0")]
[assembly: AssemblyFileVersion("9.9.3.0")]
#endif

namespace QYZHotReloadProbe
{
    public sealed class ProbeRuntime : IBarotraumaPlugin
    {
        private static readonly string Log = Path.Combine("LocalMods","QYZ_HotReload_Server_Test","probe_runtime.log");
        public void Init()
        {
            Directory.CreateDirectory(Path.GetDirectoryName(Log) ?? ".");
#if PROBE_B
            File.AppendAllText(Log, $"INIT 9.9.4.0 {DateTime.Now:O}{Environment.NewLine}");
#else
            File.AppendAllText(Log, $"INIT 9.9.3.0 {DateTime.Now:O}{Environment.NewLine}");
#endif
        }
        public void OnContentLoaded()
        {
#if PROBE_B
            File.AppendAllText(Log, $"CONTENT 9.9.4.0 {DateTime.Now:O}{Environment.NewLine}");
#else
            File.AppendAllText(Log, $"CONTENT 9.9.3.0 {DateTime.Now:O}{Environment.NewLine}");
#endif
        }
        public void Dispose()
        {
#if PROBE_B
            File.AppendAllText(Log, $"DISPOSE 9.9.4.0 {DateTime.Now:O}{Environment.NewLine}");
#else
            File.AppendAllText(Log, $"DISPOSE 9.9.3.0 {DateTime.Now:O}{Environment.NewLine}");
#endif
        }
    }
}
