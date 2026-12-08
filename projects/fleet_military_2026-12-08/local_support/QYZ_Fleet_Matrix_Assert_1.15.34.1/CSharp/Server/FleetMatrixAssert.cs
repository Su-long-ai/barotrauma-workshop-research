using System;
using Barotrauma;

namespace QYZ.FleetMatrixAssert
{
    public sealed class FleetMatrixAssert : IAssemblyPlugin
    {
        private const string Prefix = "[QYZ FLEET ASSERT]";
        private const string CommandName = "qyzfleetassert";

        public void Initialize()
        {
            DebugConsole.Commands.RemoveAll(c => c.Matches(CommandName));
            DebugConsole.Commands.Add(new DebugConsole.Command(
                CommandName,
                "qyzfleetassert [path-token]: prove selected main submarine comes from expected package path.",
                args =>
                {
                    string token = args.Length > 0 ? args[0] : string.Empty;
                    string path = Submarine.MainSub?.Info?.FilePath ?? string.Empty;
                    string name = Submarine.MainSub?.Info?.Name ?? "null";
                    bool matched = !string.IsNullOrWhiteSpace(token) &&
                                   path.Contains(token, StringComparison.OrdinalIgnoreCase);
                    LuaCsLogger.Log($"{Prefix} name={name} path={path} token={token} matched={matched}");
                }));
            LuaCsLogger.Log($"{Prefix} READY");
        }

        public void OnLoadCompleted() { }
        public void PreInitPatching() { }

        public void Dispose()
        {
            DebugConsole.Commands.RemoveAll(c => c.Matches(CommandName));
        }
    }
}
