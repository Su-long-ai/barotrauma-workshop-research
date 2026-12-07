from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

TITLES = {
    "3810623890": "Adaptive Europa",
    "3790825866": "Enhanced Pirates reconstructed",
    "3786423733": "Better Submarine Upgrades",
    "3797834409": "XCOM Alien Intelligence Patch",
    "2510534927": "AVP-Aliens",
    "2542258497": "AVP-Predators",
    "3169653196": "Anomalous Artefacts",
    "3428506670": "XCOM:TFTA",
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
            f"- overrides: {d.get('override_identifier_count', 0)}",
            f"- Lua hooks found: {d.get('lua_hook_count', 0)}",
            f"- Harmony/C# textual patches found: {d.get('harmony_patch_count', 0)}",
            f"- DLLs: {d.get('dll_count', 0)}",
            f"- XML parse errors: {len(d.get('xml_parse_errors', []))}",
            "",
        ]
        manifests = d.get("manifests", [])
        if manifests:
            lines.append("### Package manifests")
            lines.append("")
            for m in manifests[:8]:
                attrs = m.get("attributes", {})
                lines.append(f"- {m.get('path')} attrs={json.dumps(attrs, ensure_ascii=False, sort_keys=True)}")
                deps = m.get("dependency_like_nodes", [])
                for dep in deps[:20]:
                    lines.append(f"  - {dep.get('tag')}: {json.dumps(dep.get('attributes', {}), ensure_ascii=False, sort_keys=True)}")
            lines.append("")

        overrides = d.get("overrides", [])
        if overrides:
            lines.append("### Explicit overrides")
            lines.append("")
            for x in overrides[:80]:
                lines.append(f"- {x.get('tag')} {x.get('identifier')} @ {x.get('path')}")
            if len(overrides) > 80:
                lines.append(f"- … {len(overrides)-80} more in raw report")
            lines.append("")

        hook_rows = []
        for hf in d.get("hook_files", []):
            for h in hf.get("lua_hooks", []):
                hook_rows.append(("Lua", hf.get("path", ""), h))
            for h in hf.get("harmony_patches", []):
                hook_rows.append(("C#", hf.get("path", ""), h))
        if hook_rows:
            lines.append("### Text-visible hook / patch targets")
            lines.append("")
            for kind, path, target in hook_rows[:120]:
                lines.append(f"- {kind} {target} @ {path}")
            if len(hook_rows) > 120:
                lines.append(f"- … {len(hook_rows)-120} more in raw report")
            lines.append("")

        if d.get("binaries"):
            lines.append("### DLLs")
            lines.append("")
            for b in d["binaries"][:40]:
                lines.append(f"- {b.get('path')} size={b.get('size')} sha256={b.get('sha256')}")
            lines.append("")

        tags = collections.Counter()
        for x in d.get("identifiers", []):
            if x.get("interesting"):
                tags[str(x.get("tag"))] += 1
        if tags:
            lines.append("### Interesting identifier tags")
            lines.append("")
            for tag, n in tags.most_common(30):
                lines.append(f"- {tag}: {n}")
            lines.append("")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
