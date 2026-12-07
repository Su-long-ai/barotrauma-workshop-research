#!/usr/bin/env python3
import argparse
import hashlib
import json
import pathlib
import re
import xml.etree.ElementTree as ET

TARGET_PATTERNS = {
    "mapentity_updateall": re.compile(r"MapEntity\s*\.\s*UpdateAll|nameof\s*\(\s*MapEntity\.UpdateAll", re.I),
    "item_update": re.compile(r"Item\s*\.\s*Update|nameof\s*\(\s*Item\.Update", re.I),
    "start_round": re.compile(r"GameSession\s*\.\s*StartRound|nameof\s*\(\s*GameSession\.StartRound", re.I),
    "end_round": re.compile(r"GameSession\s*\.\s*EndRound|nameof\s*\(\s*GameSession\.EndRound", re.I),
    "client_write_ingame": re.compile(r"ClientWriteIngame", re.I),
    "server_peer_update": re.compile(r"ServerPeer\s*\.\s*Update|nameof\s*\(\s*ServerPeer\.Update", re.I),
    "harmony": re.compile(r"Harmony(?:Patch|Method|Provider|Lib|X)?", re.I),
    "return_false": re.compile(r"return\s+false\s*;", re.I),
    "parallel": re.compile(r"Parallel\.(?:Invoke|For|ForEach)|Task\.(?:Run|WhenAll|WaitAll)|Thread\b|Semaphore|Monitor\.", re.I),
    "network": re.compile(r"IGameNetwork|RegisterHandler|NetworkSerialize|EntityEvent|ClientWrite|ServerWrite", re.I),
    "lifecycle": re.compile(r"PluginRoundStarted|PluginRoundEnded|OnLoadCompleted|Dispose\s*\(|Unload|OnRoundStart|OnRoundEnd", re.I),
    "mapentity_tick_field": re.compile(r"mapEntityUpdateTick", re.I),
    "mapentity_interval": re.compile(r"MapEntityUpdateInterval", re.I),
    "powered_interval": re.compile(r"PoweredUpdateInterval", re.I),
    "gamescreen_update": re.compile(r"GameScreen\s*[,.)\"']|typeof\s*\(\s*GameScreen\s*\).*Update|GameScreen\.Update", re.I),
    "character_update_all": re.compile(r"Character\s*\.\s*UpdateAll|nameof\s*\(\s*Character\.UpdateAll|typeof\s*\(\s*Character\s*\).*UpdateAll", re.I),
    "character_update": re.compile(r"Character\s*\.\s*Update\b|nameof\s*\(\s*Character\.Update\b|typeof\s*\(\s*Character\s*\).*[\"']Update[\"']", re.I),
    "gameserver_update": re.compile(r"GameServer\s*\.\s*Update\b|nameof\s*\(\s*GameServer\.Update\b|typeof\s*\(\s*GameServer\s*\).*[\"']Update[\"']", re.I),
    "server_read_input": re.compile(r"ServerReadInput", re.I),
    "round_hooks": re.compile(r"PluginRoundStartedDelegate|PluginRoundEndedDelegate|roundStart|roundEnd", re.I),
    "harmony_prefix": re.compile(r"HarmonyMethod.*prefix|prefix\s*:|\[HarmonyPrefix\]|PatchType\.Prefix", re.I),
    "harmony_transpiler": re.compile(r"HarmonyMethod.*transpiler|transpiler\s*:|\[HarmonyTranspiler\]|PatchType\.Transpiler", re.I),
    "patch_declaration": re.compile(r"HarmonyPatch\s*\(|AccessTools\.(?:Method|DeclaredMethod)\s*\(|\.Patch\s*\(|TryPatch\s*\(", re.I),
}

TEXT_SUFFIXES = {
    ".cs", ".lua", ".xml", ".json", ".txt", ".md", ".props", ".targets",
    ".csproj", ".fsproj", ".vbproj", ".yml", ".yaml"
}

def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def scan_text(path: pathlib.Path):
    try:
        body = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return {}
    hits = {}
    for name, rx in TARGET_PATTERNS.items():
        matched = []
        for i, line in enumerate(body.splitlines(), 1):
            if rx.search(line):
                matched.append({"line": i, "text": line.strip()[:500]})
                if len(matched) >= 30:
                    break
        if matched:
            hits[name] = matched
    return hits

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--decompiled")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="")
    ap.add_argument("--expected-workshop-id", default="")
    args = ap.parse_args()

    roots = [pathlib.Path(args.root)]
    if args.decompiled:
        d = pathlib.Path(args.decompiled)
        if d.exists():
            roots.append(d)

    inventory = []
    target_hits = {}
    contentpackages = []
    metadata_files = []
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(p for p in root.rglob("*") if p.is_file()):
            rel = f"{root.name}/{path.relative_to(root)}"
            try:
                size = path.stat().st_size
                digest = sha256(path)
            except Exception:
                continue
            inventory.append({"path": rel, "size": size, "sha256": digest})
            if path.name.lower() == "audit_metadata.json":
                try:
                    metadata_files.append({"path": rel, "data": json.loads(path.read_text(encoding="utf-8"))})
                except Exception as e:
                    metadata_files.append({"path": rel, "parse_error": str(e)})
            if path.name.lower() == "filelist.xml":
                try:
                    node = ET.parse(path).getroot()
                    contentpackages.append({
                        "path": rel,
                        "name": node.attrib.get("name"),
                        "modversion": node.attrib.get("modversion"),
                        "gameversion": node.attrib.get("gameversion"),
                        "steamworkshopid": node.attrib.get("steamworkshopid"),
                        "corepackage": node.attrib.get("corepackage"),
                    })
                except Exception as e:
                    contentpackages.append({"path": rel, "parse_error": str(e)})
            if path.suffix.lower() in TEXT_SUFFIXES:
                hits = scan_text(path)
                if hits:
                    target_hits[rel] = hits

    summary = {name: 0 for name in TARGET_PATTERNS}
    for file_hits in target_hits.values():
        for name, hits in file_hits.items():
            summary[name] += len(hits)

    identity_checks = []
    if args.expected_workshop_id:
        ids = [str(x.get("steamworkshopid") or "") for x in contentpackages if x.get("steamworkshopid")]
        identity_checks.append({
            "kind": "steamworkshopid",
            "expected": str(args.expected_workshop_id),
            "observed": ids,
            "match": (not ids) or str(args.expected_workshop_id) in ids,
            "note": "Missing internal steamworkshopid is unknown, not a mismatch."
        })

    result = {
        "label": args.label,
        "expected_workshop_id": str(args.expected_workshop_id) if args.expected_workshop_id else None,
        "identity_checks": identity_checks,
        "roots": [str(r) for r in roots],
        "file_count": len(inventory),
        "dll_count": sum(1 for x in inventory if x["path"].lower().endswith(".dll")),
        "contentpackages": contentpackages,
        "metadata_files": metadata_files,
        "summary": summary,
        "target_hits": target_hits,
        "inventory": inventory,
    }
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "label": result["label"],
        "file_count": result["file_count"],
        "dll_count": result["dll_count"],
        "summary": result["summary"],
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
