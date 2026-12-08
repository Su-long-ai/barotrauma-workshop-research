#!/usr/bin/env python3
"""Apply the minimal safe-degraded ItemOptimizer 1.15.34.1 compatibility patch.

This tool patches an already downloaded Workshop payload in place for CI/research.
It does not redistribute ItemOptimizer source or a modified package.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def one(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one occurrence, got {count}: {old!r}")
    return text.replace(old, new)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("package_root", type=Path)
    ap.add_argument("--receipt", type=Path)
    args = ap.parse_args()

    root = args.package_root
    takeover = root / "CSharp" / "Shared" / "Patches" / "MapEntity" / "UpdateAllTakeover.cs"
    plugin = root / "CSharp" / "Shared" / "Core" / "ItemOptimizerPlugin.cs"
    if not takeover.is_file() or not plugin.is_file():
        raise SystemExit(f"ItemOptimizer source layout not found under {root}")

    ts = takeover.read_text(encoding="utf-8-sig")
    original_takeover = ts
    ts = one(ts, "internal static bool Enabled;",
             "internal static bool Enabled;\n        internal static bool IsRegistered => _patchAttached && _reflectionOk;",
             "takeover registration truth")
    ts = one(ts, "int mapInterval = MapEntity.MapEntityUpdateInterval;", "int mapInterval = 1;",
             "legacy map interval")
    ts = one(ts, "int powerInterval = MapEntity.PoweredUpdateInterval;", "int powerInterval = 1;",
             "legacy power interval")
    ts = one(ts,
             "if (!item.IsActive || item.IsLayerHidden || item.IsInRemoveQueue) return;",
             "if (!item.IsActive || item.IsDisabled || item.IsInRemoveQueue) return;",
             "current item disabled guard")
    takeover.write_text(ts, encoding="utf-8")

    ps = plugin.read_text(encoding="utf-8-sig")
    original_plugin = ps
    ps = one(ps, "UpdateAllTakeover.Enabled = true;",
             "UpdateAllTakeover.Enabled = UpdateAllTakeover.IsRegistered;",
             "truthful takeover enable")
    old_comment = "// Safe to enable takeover now — all systems are initialized"
    if old_comment in ps:
        ps = ps.replace(old_comment,
                        "// Enable only when Register() actually attached a reflection-safe takeover prefix.", 1)
    ps = one(
        ps,
        'LuaCsLogger.Log("[ItemOptimizer] UpdateAllTakeover enabled (OnLoadCompleted)");',
        'LuaCsLogger.Log($"[ItemOptimizer] UpdateAllTakeover {(UpdateAllTakeover.Enabled ? "enabled" : "disabled (reflection fallback)")} (OnLoadCompleted)");',
        "truthful takeover log",
    )

    start_marker = "// PostFix on GameSession.StartRound(LevelData, bool, SubmarineInfo, SubmarineInfo)"
    end_marker = "// Prefix on GameSession.EndRound (entities still alive)"
    if start_marker not in ps or end_marker not in ps:
        raise SystemExit("StartRound lifecycle marker drift")
    start_pos = ps.index(start_marker)
    block_start = ps.rfind("\n", 0, start_pos) + 1
    end_pos = ps.index(end_marker, start_pos)
    block_end = ps.rfind("\n", 0, end_pos) + 1
    indent = "            "
    new_lifecycle = "\n".join([
        indent + "// 1.15.34.1 changed GameSession.StartRound overloads. Patch every current",
        indent + "// instance overload with the same argument-free postfix.",
        indent + "int startRoundPatches = 0;",
        indent + "var startPostfix = new HarmonyMethod(AccessTools.Method(typeof(ItemOptimizerPlugin), nameof(OnRoundStartPostfix)));",
        indent + "foreach (var method in typeof(GameSession).GetMethods(BindingFlags.Public | BindingFlags.Instance))",
        indent + "{",
        indent + "    if (method.Name != nameof(GameSession.StartRound)) continue;",
        indent + "    harmony.Patch(method, postfix: startPostfix);",
        indent + "    startRoundPatches++;",
        indent + "}",
        indent + "if (startRoundPatches > 0)",
        indent + "{",
        indent + '    LuaCsLogger.Log($"[ItemOptimizer] Round lifecycle: StartRound postfix registered on {startRoundPatches} overload(s)");',
        indent + "}",
        indent + "else",
        indent + "{",
        indent + '    LuaCsLogger.LogError("[ItemOptimizer] Round lifecycle: GameSession.StartRound not found!");',
        indent + "}",
        "",
    ])
    ps = ps[:block_start] + new_lifecycle + ps[block_end:]
    plugin.write_text(ps, encoding="utf-8")

    receipt = {
        "schema": "qyz.performance.itemoptimizer-compat-patch.v1",
        "workshop_id": "3706355579",
        "scope": "EPHEMERAL_RESEARCH_PATCH_NOT_REDISTRIBUTION",
        "takeover_source_sha256": sha(original_takeover),
        "takeover_patched_sha256": sha(ts),
        "plugin_source_sha256": sha(original_plugin),
        "plugin_patched_sha256": sha(ps),
        "edits": {
            "MapEntity.MapEntityUpdateInterval": "constant 1 only to compile dead legacy takeover branch",
            "MapEntity.PoweredUpdateInterval": "constant 1 only to compile dead legacy takeover branch",
            "Item.IsLayerHidden": "Item.IsDisabled",
            "UpdateAllTakeover.Enabled": "IsRegistered == _patchAttached && _reflectionOk",
            "GameSession.StartRound": "all current public instance overloads",
        },
        "safety_boundary": "Original Workshop remains HOLD; modified third-party source/package is not redistributed.",
        "historical_freeze_attribution": "UNATTRIBUTED",
    }
    if args.receipt:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
