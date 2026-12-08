#!/usr/bin/env python3
"""Read-only Actions run evidence. Never downloads logs or changes a workflow."""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

SLUG = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
WORKFLOW = re.compile(r"\.github/workflows/[^/\r\n@]+\.(?:yml|yaml)\Z")
SHA = re.compile(r"[a-f0-9]{40}\Z")
PER_PAGE = 100
FIELDS = ["path", "workflow_id", "in_fetched_git_refs", "registry_state", "run_visibility",
          "observed_runs", "success_evidence", "failure_evidence"]
for group in ("latest", "success", "failure"):
    FIELDS.extend(f"{group}_{k}" for k in ("created_at", "updated_at", "conclusion", "branch",
                                          "head_sha", "event", "attempt", "run_url"))


def utc(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("time must include a timezone")
    return t.astimezone(timezone.utc)


def path_of(entry):
    # Some workflow-run path values carry a ref suffix.
    refpath = entry.get("path", "")
    path = refpath.split("@", 1)[0] if isinstance(refpath, str) else ""
    return path if WORKFLOW.fullmatch(path) and not any(ord(c) < 32 for c in path) else ""


def safe_csv(value):
    # Branches are public but can begin with spreadsheet formula characters.
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


class NoRedirect(HTTPRedirectHandler):
    # Do not transmit the repository token to a redirected host.
    def redirect_request(self, *args, **kwargs):
        return None


def api_fetcher(repo, token):
    opener = build_opener(NoRedirect())

    def call(kind, page):
        query = urlencode({"per_page": PER_PAGE, "page": page})
        url = f"https://api.github.com/repos/{repo}/actions/{kind}?{query}"
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
                   "User-Agent": "barotrauma-workflow-history"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        try:
            with opener.open(Request(url, headers=headers), timeout=30) as response:
                body = json.load(response)
                links = response.headers.get("Link", "")
                return body, bool(re.search(r'\brel="next"', links))
        except HTTPError as err:
            # Response bodies and headers can include sensitive data. Report only the code.
            raise RuntimeError(f"HTTP {err.code}") from None
        except (URLError, TimeoutError, ValueError, OSError) as err:
            raise RuntimeError(type(err).__name__) from None

    return call


def paginate(fetch, kind, max_pages):
    key = "workflow_runs" if kind == "runs" else "workflows"
    records, totals = {}, []
    duplicated, malformed, pages = 0, 0, 0
    ended = False
    issue = None
    for page in range(1, max_pages + 1):
        try:
            payload, has_next = fetch(kind, page)
            values = payload[key]
            total = payload["total_count"]
            if not isinstance(values, list) or not isinstance(total, int) or total < 0:
                raise ValueError("invalid page shape")
        except (KeyError, IndexError, TypeError, ValueError, RuntimeError) as err:
            issue = str(err) if isinstance(err, RuntimeError) else "invalid or missing page"
            break
        pages += 1
        totals.append(total)
        for row in values:
            if not isinstance(row, dict) or type(row.get("id")) is not int or row["id"] <= 0:
                malformed += 1
                continue
            identity = row["id"]
            if identity in records:
                duplicated += 1
                if (records[identity].get("updated_at") or "") >= (row.get("updated_at") or ""):
                    continue
            records[identity] = row
        if not has_next:
            ended = True
            break
        if not values:
            issue = "empty page with next link"
            break
    complete = ended and not (issue or malformed or duplicated) and len(set(totals)) == 1 and totals[-1] == len(records)
    return records.values(), {
        "pages_read": pages, "reported_totals": sorted(set(totals)), "unique_records": len(records),
        "pagination_ended": ended, "duplicates": duplicated, "malformed": malformed,
        "error": issue, "coverage": "FULL_VISIBLE" if complete else "PARTIAL",
    }


def recency(row, as_of, stale_days):
    if row is None:
        return "NOT_OBSERVED"
    try:
        return "STALE" if utc(row["created_at"]) < as_of - timedelta(days=stale_days) else "RECENT"
    except (KeyError, ValueError, TypeError, AttributeError):
        return "TIME_UNKNOWN"


def runs_rank(row):
    try:
        t = utc(row["created_at"])
    except (KeyError, ValueError, TypeError, AttributeError):
        t = datetime.min.replace(tzinfo=timezone.utc)
    return t, row["id"], row.get("run_attempt", 0)


def run_fields(row, repo):
    if row is None:
        return [""] * 8
    head = row.get("head_sha") or ""
    return [row.get("created_at"), row.get("updated_at"), row.get("conclusion"), row.get("head_branch"),
            head if isinstance(head, str) and SHA.fullmatch(head) else "", row.get("event"), row.get("run_attempt"),
            f"https://github.com/{repo}/actions/runs/{row['id']}"]


def summarize(repo, paths, registry, runs, as_of, stale_days):
    work = defaultdict(list)
    states = {}
    ignored = Counter()
    for rec in registry:
        if path := path_of(rec):
            states[(path, rec["id"])] = rec.get("state") or "UNSPECIFIED"
        else:
            ignored["registry_path_missing_or_not_workflow"] += 1
    for rec in runs:
        path, wid = path_of(rec), rec.get("workflow_id")
        if not path or type(wid) is not int or wid <= 0:
            ignored["run_path_or_workflow_id_missing"] += 1
            continue
        work[(path, wid)].append(rec)

    keys = set(states) | set(work)
    found = {p for p, _ in keys}
    keys.update((p, 0) for p in paths - found)
    rows = []
    for path, wid in sorted(keys):
        entries = sorted(work[path, wid], key=runs_rank, reverse=True)
        latest = next(iter(entries), None)
        # Cancelled, skipped, timed out, etc. remain visible as latest conclusion;
        # they are not mislabeled as a literal success or failure.
        ok, bad = (next((row for row in entries if row.get("status") == "completed"
                         and row.get("conclusion") == val), None) for val in ("success", "failure"))
        visible = "OBSERVED" if entries else "NOT_OBSERVED"
        rows.append([path, wid or "", path in paths, states.get((path, wid), "NOT_LISTED"),
                     visible, len(entries), recency(ok, as_of, stale_days), recency(bad, as_of, stale_days),
                     *run_fields(latest, repo), *run_fields(ok, repo), *run_fields(bad, repo)])
    return rows, ignored


def offline_fetcher(value):
    def fetch(kind, page):
        record = value[kind][page - 1]
        return record["payload"], record["has_next"]

    return fetch


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", required=True)
    p.add_argument("--inventory", type=Path, required=True, help="inventory.json from repo_inventory.py")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--offline-pages", type=Path, help="normalized GitHub page snapshot; no network")
    p.add_argument("--as-of", type=utc, help="reference time for recency; defaults to now (UTC)")
    p.add_argument("--stale-days", default=30, type=int)
    p.add_argument("--max-pages", default=30, type=int, help="per endpoint, at most 100 results per page")
    a = p.parse_args(argv)
    if not SLUG.fullmatch(a.repo) or any(s in {".", ".."} for s in a.repo.split("/")):
        p.error("--repo expects owner/name")
    if min(a.stale_days, a.max_pages) < 1:
        p.error("stale-days and max-pages must be positive")
    index = json.loads(a.inventory.read_text(encoding="utf-8"))
    paths = {i["path"] for i in index["occurrences"]}
    # Hash only the consumed set, independent of inventory JSON presentation.
    paths_sha = hashlib.sha256(("\n".join(sorted(paths)) + "\n").encode()).hexdigest()
    as_of = a.as_of or datetime.now(timezone.utc).replace(microsecond=0)
    if a.offline_pages:
        fetch = offline_fetcher(json.loads(a.offline_pages.read_text(encoding="utf-8")))
    else:
        fetch = api_fetcher(a.repo, os.environ.get("GH_TOKEN"))
    registry, reg_report = paginate(fetch, "workflows", a.max_pages)
    runs, run_report = paginate(fetch, "runs", a.max_pages)
    rows, ignored = summarize(a.repo, paths, registry, runs, as_of, a.stale_days)
    coverage = {
        "schema": 1, "repo": a.repo, "as_of": as_of.isoformat(), "stale_days": a.stale_days,
        "per_page": PER_PAGE, "max_pages_each": a.max_pages, "registry": reg_report, "runs": run_report,
        "counts": {"git_workflow_paths": len(paths), "rows": len(rows),
                   "paths_with_run": len({r[0] for r in rows if r[4] == "OBSERVED"}),
                   "git_paths_with_run": len({r[0] for r in rows if r[2] and r[4] == "OBSERVED"}),
                   "rows_with_success": sum(r[6] != "NOT_OBSERVED" for r in rows),
                   "rows_with_failure": sum(r[7] != "NOT_OBSERVED" for r in rows)},
        "unmapped_metadata": dict(ignored),
        "limits": ["FULL_VISIBLE applies only to records returned by the endpoints during this capture.",
                   "Run head SHA is not workflow blob SHA, checkout ref, or runtime acceptance evidence.",
                   "Latest GitHub attempt only. Deleted runs, jobs, logs and failure causes are not collected.",
                   "Observations cannot prove that another workflow is a safe replacement."],
    }
    a.out.mkdir(parents=True, exist_ok=True)
    csv_path = a.out / "workflow_history.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows([safe_csv(x) for x in row] for row in rows)
    coverage["inventory_workflow_paths_sha256"] = paths_sha
    coverage["collector_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    coverage["csv_sha256"] = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    (a.out / "workflow_history_coverage.json").write_text(
        json.dumps(coverage, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"History: {run_report['unique_records']} run records / {reg_report['unique_records']} registrations; "
          f"{len(rows)} path/ID rows; runs={run_report['coverage']}, registry={reg_report['coverage']}")
    if ignored or any(x["coverage"] != "FULL_VISIBLE" for x in (run_report, reg_report)):
        print("History is partial; inspect workflow_history_coverage.json.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
