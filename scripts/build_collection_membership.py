import csv
import datetime
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "data" / "latest"
snapshot = json.loads((root / "BROWSE_SNAPSHOT_EXPANDED.json").read_text(encoding="utf-8"))
collections = {}
for page in snapshot:
    if page.get("kind") != "collection":
        continue
    for item in page.get("items", []):
        collections[item["publishedfileid"]] = item

rows = []
for collection_id, item in collections.items():
    for child in item.get("children", []) or []:
        updated = item.get("time_updated")
        rows.append({
            "CollectionID": collection_id,
            "CollectionTitle": item.get("title", ""),
            "Updated": datetime.datetime.fromtimestamp(updated, datetime.timezone.utc).isoformat() if updated else "",
            "ChildCount": item.get("num_children", ""),
            "ChildID": child.get("publishedfileid", ""),
            "SortOrder": child.get("sortorder", ""),
        })

path = root / "COLLECTION_MEMBERSHIP_EXPANDED.csv"
with path.open("w", encoding="utf-8-sig", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]) if rows else [
        "CollectionID", "CollectionTitle", "Updated", "ChildCount", "ChildID", "SortOrder"
    ])
    writer.writeheader()
    writer.writerows(rows)

print(f"collections={len(collections)} memberships={len(rows)} unique_children={len({r['ChildID'] for r in rows if r['ChildID']})}")
