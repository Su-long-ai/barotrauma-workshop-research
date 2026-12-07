from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/"
DEFAULT_IDS = [
    "3790825866",  # Enhanced Pirates reconstructed
    "3786423733",  # Better Submarine Upgrades
    "3810623890",  # Adaptive Europa
    "3428506670",  # XCOM:TFTA
    "3797834409",  # XCOM Alien Intelligence Patch
    "2510534927",  # AVP-Aliens
    "2542258497",  # AVP-Predators
    "3169653196",  # Anomalous Artefacts
]


def probe(ids: list[str]) -> dict:
    form = {"itemcount": str(len(ids))}
    for i, wid in enumerate(ids):
        form[f"publishedfileids[{i}]"] = wid
    req = urllib.request.Request(
        API,
        data=urllib.parse.urlencode(form).encode(),
        headers={"User-Agent": "barotrauma-workshop-research/hostile-ecology-probe"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = json.load(resp)

    details = raw.get("response", {}).get("publishedfiledetails", [])
    out = []
    for d in details:
        out.append(
            {
                "publishedfileid": str(d.get("publishedfileid", "")),
                "result": d.get("result"),
                "title": d.get("title"),
                "consumer_app_id": d.get("consumer_app_id"),
                "creator_app_id": d.get("creator_app_id"),
                "file_size": d.get("file_size"),
                "file_url": d.get("file_url") or "",
                "hcontent_file": str(d.get("hcontent_file", "")),
                "time_created": d.get("time_created"),
                "time_updated": d.get("time_updated"),
                "visibility": d.get("visibility"),
                "banned": d.get("banned"),
                "num_children": d.get("num_children"),
                "filename": d.get("filename"),
            }
        )
    return {"requested": ids, "returned": len(out), "details": out}


def main() -> int:
    ids = sys.argv[1:] or DEFAULT_IDS
    result = probe(ids)
    out = Path("projects/hostile_ecology_2026-12-08/cloud_probe")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "workshop_public_probe.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    usable = [d for d in result["details"] if d.get("file_url")]
    print(f"PUBLIC_FILE_URL_COUNT={len(usable)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
