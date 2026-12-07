from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

TITLES = {
    "2518816103": "Barotraumatic",
    "3822006749": "Kubek Advanced AI",
    "3810623890": "Adaptive Europa",
    "3790825866": "Enhanced Pirates reconstructed",
    "3786423733": "Better Submarine Upgrades",
    "3006663408": "Original pirate/faction suppression",
    "3797834409": "XCOM Alien Intelligence Patch",
    "2510534927": "AVP-Aliens",
    "2542258497": "AVP-Predators",
    "3169653196": "Anomalous Artefacts",
    "3428506670": "XCOM:TFTA",
    "2750789266": "High Difficulty Hunting",
    "3844806077": "Fake Mission",
    "2810462005": "Sellable Pirates",
    "3368559590": "Chimera Remake",
    "3637873201": "Evil Fish That Kills You",
}

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("reports_dir", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    docs = []
    for p in sorted(args.reports_dir.glob("*.json")):
        try:
            docs.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception as exc:
            docs.append({"workshop_id": p.stem, "_error": str(exc)})

    lines = ["# Hostile Ecology Package Audit Summary", ""]
    for d in docs:
        wid = str(d.get("workshop_id", ""))
        title = TITLES.get(wid, wid)
        lines += [
            f"## {title} — {wid}",
            "",
            f"- files: {d.get('file_count', 0)}",
            f"- bytes: {d.get('total_bytes', 0)}",
            f"- identifiers: {d.get('identifier_count', 0)}",
            f"- interesting identifiers: {d.get('interesting_identifier_count', 0)}",
            f"- definition candidates: {d.get('definition_candidate_count', 0)}",
            f"- explicit definition overrides: {d.get('override_identifier_count', 0)}",
            f"- Lua hooks found: {d.get('lua_hook_count', 0)}",
            f"- exact Lua patch targets: {d.get('lua_patch_target_count', 0)}",
            f"- Harmony/C# textual patches: {d.get('harmony_patch_count', 0)}",
            f"- exact C# method targets: {d.get('csharp_method_target_count', 0)}",
            f"- DLLs: {d.get('dll_count', 0)}",
            f"- XML parse errors: {len(d.get('xml_parse_errors', []))}",
            "",
        ]
        manifests = d.get("manifests", [])
        if manifests:
            lines += ["### Package manifests", ""]
            for m in manifests[:8]:
                attrs = m.get("attributes", {})
                lines.append(f"- {m.get('path')} attrs={json.dumps(attrs, ensure_ascii=False, sort_keys=True)}")
                for dep in m.get("dependency_like_nodes", [])[:20]:
                    lines.append(f"  - {dep.get('tag')}: {json.dumps(dep.get('attributes', {}), ensure_ascii=False, sort_keys=True)}")
            lines.append("")

        hook_rows = []
        for hf in d.get("hook_files", []):
            for p in hf.get("lua_patch_targets", []):
                hook_rows.append(("LuaPatch", hf.get("path", ""), f"{p.get('type')}::{p.get('method')} [{p.get('patch_id')}]"))
            for p in hf.get("csharp_method_targets", []):
                hook_rows.append(("CSharp", hf.get("path", ""), p.get("target", "")))
            for e in hf.get("lua_events", []):
                hook_rows.append(("LuaEvent", hf.get("path", ""), e))
        if hook_rows:
            lines += ["### Exact hooks / events", ""]
            for kind, path, target in hook_rows[:180]:
                lines.append(f"- {kind} {target} @ {path}")
            if len(hook_rows) > 180:
                lines.append(f"- … {len(hook_rows)-180} more in raw report")
            lines.append("")

        if d.get("binaries"):
            lines += ["### DLLs", ""]
            for b in d["binaries"][:50]:
                lines.append(f"- {b.get('path')} size={b.get('size')} sha256={b.get('sha256')}")
            lines.append("")

        tags = collections.Counter()
        for x in d.get("definitions", []):
            tags[str(x.get("tag"))] += 1
        if tags:
            lines += ["### Definition candidate tags", ""]
            for tag, n in tags.most_common(30):
                lines.append(f"- {tag}: {n}")
            lines.append("")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
