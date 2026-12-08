using System;
using System.Collections.Generic;
using Barotrauma;

namespace QYZ.FleetMatrixAssert
{
    public sealed class FleetMatrixAssert : IAssemblyPlugin
    {
        private const string Prefix = "[QYZ FLEET ASSERT]";
        private const string CommandName = "qyzfleetassert";
        private static readonly Dictionary<string,string> ExpectedNames = new(StringComparer.OrdinalIgnoreCase)
        {
            ["3850067179"] = "Bastion F 1.06",
            ["3116931023"] = "[LRSS] D-15歼星舰",
            ["3330701878"] = "海夜曲级洋誓歌号",
            ["3330701878_8DRONE"] = "海夜曲护航型无人机母舰",
            ["2911269447"] = "奇点级",
            ["3744659028"] = "海鲨号MK1",
            ["QYZ-TAURUS-CN"] = "金牛座~Taurus",
            ["QYZ-RED-MORNING-T-CN"] = "红晨T级超重型潜艇",
            ["QYZ-DTVN-CN"] = "DTV-N",
        };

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
                    string pathToken = token.EndsWith("_8DRONE", StringComparison.OrdinalIgnoreCase)
                        ? token[..token.IndexOf("_8DRONE", StringComparison.OrdinalIgnoreCase)]
                        : token;
                    bool pathMatched = !string.IsNullOrWhiteSpace(pathToken) &&
                                       path.Contains(pathToken, StringComparison.OrdinalIgnoreCase);
                    bool nameMatched = ExpectedNames.TryGetValue(token, out string expectedName) &&
                                       string.Equals(name, expectedName, StringComparison.Ordinal);
                    bool matched = pathMatched || nameMatched;
                    LuaCsLogger.Log($"{Prefix} name={name} path={path} token={token} expected={expectedName ?? "null"} pathMatched={pathMatched} nameMatched={nameMatched} matched={matched}");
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
