#!/usr/bin/env python3
"""Read-only Actions run evidence. Never downloads logs or changes a workflow."""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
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
# Filtered Actions run queries return at most 1,000 rows per search.
SEARCH_CAP = 1_000
# Since 2026-09 GitHub reports 2,500+ matches as a saturated 2,500 count.
# Treat exactly this value as a lower bound when reconciling disjoint windows.
COUNT_SATURATION = 2_500
HISTORY_START = datetime(2008, 1, 1, tzinfo=timezone.utc)  # before GitHub Actions existed
ATTEMPTS = 2
LIVE_API_SECONDS = 240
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
    deadline = time.monotonic() + LIVE_API_SECONDS

    def call(kind, page, window=None):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise RuntimeError("history API time budget exhausted")
        params = {"per_page": PER_PAGE, "page": page}
        if window is not None:
            if kind != "runs":
                raise ValueError("created window is supported only for runs")
            params["created"] = "..".join(t.strftime("%Y-%m-%dT%H:%M:%SZ") for t in window)
        query = urlencode(params)
        url = f"https://api.github.com/repos/{repo}/actions/{kind}?{query}"
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
                   "User-Agent": "barotrauma-workflow-history"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        try:
            with opener.open(Request(url, headers=headers), timeout=min(30, remaining)) as response:
                body = json.load(response)
                links = response.headers.get("Link", "")
                return body, bool(re.search(r'\brel="next"', links))
        except HTTPError as err:
            # Response bodies and headers can include sensitive data. Report only the code.
            raise RuntimeError(f"HTTP {err.code}") from None
        except (URLError, TimeoutError, ValueError, OSError) as err:
            raise RuntimeError(type(err).__name__) from None

    return call


def paginate(fetch, kind, max_pages, window=None, first=None):
    key = "workflow_runs" if kind == "runs" else "workflows"
    records, totals = {}, []
    duplicated, malformed, outside_window, pages = 0, 0, 0, 0
    ended = False
    issue = None
    for page in range(1, max_pages + 1):
        try:
            response = first if page == 1 and first is not None else fetch(kind, page)
            values, total, has_next = page_fields(response, key)
        except (KeyError, IndexError, TypeError, ValueError, RuntimeError) as err:
            issue = str(err) if isinstance(err, RuntimeError) else "invalid or missing page"
            break
        pages += 1
        totals.append(total)
        for row in values:
            if not isinstance(row, dict) or type(row.get("id")) is not int or row["id"] <= 0:
                malformed += 1
                continue
            if window is not None:
                try:
                    created = utc(row["created_at"])
                    if not window[0] <= created <= window[1]:
                        outside_window += 1
                        continue
                except (KeyError, AttributeError, TypeError, ValueError):
                    malformed += 1
                    continue
            identity = row["id"]
            if identity in records:
                duplicated += 1
                if str(records[identity].get("updated_at") or "") >= str(row.get("updated_at") or ""):
                    continue
            records[identity] = row
        if not has_next:
            ended = True
            break
        if not values:
            issue = "empty page with next link"
            break
    cap = window is not None and any(n >= SEARCH_CAP for n in totals)
    complete = (ended and not (issue or malformed or duplicated or outside_window or cap)
                and len(set(totals)) == 1 and totals[-1] == len(records))
    return records.values(), {
        "pages_read": pages, "reported_totals": sorted(set(totals)), "unique_records": len(records),
        "pagination_ended": ended, "duplicates": duplicated, "malformed": malformed,
        "outside_window": outside_window, "cap_reached": cap,
        "error": issue, "coverage": "FULL_VISIBLE" if complete else "PARTIAL",
    }


def page_fields(response, key):
    payload, has_next = response
    values, total = payload[key], payload["total_count"]
    if (not isinstance(values, list) or len(values) > PER_PAGE or type(total) is not int
            or total < len(values) or type(has_next) is not bool):
        raise ValueError("invalid page shape")
    return values, total, has_next


def completed_second(reference, now):
    """Exclude runs that arrive during the first iteration's own UTC second."""
    second = timedelta(seconds=1)
    return min(reference.replace(microsecond=0), now.replace(microsecond=0) - second)


def stable_runs(fetch, newest, max_pages, max_requests, oldest=HISTORY_START):
    """Partition counted searches, never claim completeness from a capped page."""
    second = timedelta(seconds=1)
    calls, repeats = 0, 0
    leaves, splits = [], []
    records = {}
    cross_duplicates = 0

    def get(window, page):
        nonlocal calls
        if calls >= max_requests:
            raise RuntimeError("snapshot request budget exhausted")
        calls += 1
        return fetch("runs", page, window)

    def accept(rows):
        nonlocal cross_duplicates
        for row in rows:
            identity = row["id"]
            if identity in records:
                cross_duplicates += 1
                continue
            records[identity] = row

    def collect(window):
        nonlocal repeats
        lo, hi = window
        reported = []
        for n in range(ATTEMPTS):
            if n:
                if calls >= max_requests:
                    break
                repeats += 1
            try:
                first = get(window, 1)
                _, total, _ = page_fields(first, "workflow_runs")
            except (KeyError, IndexError, TypeError, RuntimeError, ValueError) as err:
                reported.append(([], {"coverage": "PARTIAL",
                                     "error": str(err) if isinstance(err, RuntimeError) else "invalid or missing page",
                                     "pages_read": 0, "reported_totals": [], "duplicates": 0,
                                     "outside_window": 0, "malformed": 0}))
                continue
            timestamp_fields = {"start": lo.isoformat(), "end": hi.isoformat()}
            if (total > PER_PAGE or total >= SEARCH_CAP) and lo < hi:
                # Keep normal leaves to one API page. GitHub returns run searches
                # newest-first, so use the oldest valid timestamp from page 1 as
                # a density-aware split point. This peels roughly one page of the
                # newest history at a time instead of recursively bisecting years
                # of empty time. If the page is malformed/unhelpful, fall back to
                # the conservative midpoint split. Both paths keep closed UTC
                # second ranges disjoint and reconcile every parent count.
                first_rows, _, _ = page_fields(first, "workflow_runs")
                first_times = []
                for row in first_rows:
                    try:
                        created = utc(row.get("created_at"))
                    except (AttributeError, TypeError, ValueError):
                        continue
                    if lo <= created <= hi:
                        first_times.append(created)
                pivot = min(first_times) if first_times else None
                if pivot is not None and lo < pivot <= hi:
                    left_window = (lo, pivot - second)
                    right_window = (pivot, hi)
                    strategy = "page-density"
                else:
                    mid = lo + second * (int((hi - lo).total_seconds()) // 2)
                    left_window = (lo, mid)
                    right_window = (mid + second, hi)
                    pivot = right_window[0]
                    strategy = "midpoint-fallback"

                left = collect(left_window)
                right = collect(right_window)
                found = left + right
                # SEARCH_CAP can be a retrieval-cap floor, while GitHub's
                # large-query total_count now saturates at COUNT_SATURATION.
                # In both cases the parent count is a lower bound; every leaf
                # still has to be independently FULL_VISIBLE.
                lower_bound = total in {SEARCH_CAP, COUNT_SATURATION}
                agrees = found >= total if lower_bound else found == total
                splits.append({**timestamp_fields, "reported_total": total, "observed": found,
                               "strategy": strategy, "pivot": pivot.isoformat(),
                               "count_matches_or_is_capped": agrees})
                return found

            rows, evidence = paginate(lambda _, page: get(window, page), "runs", max_pages,
                                      window=window, first=first)
            if total >= SEARCH_CAP:
                evidence["error"] = "search cap even in a single-second window"
                # Retrying a full batch at the same timestamp cannot uncap it.
                reported.append((list(rows), evidence))
                break
            reported.append((list(rows), evidence))
            if evidence["coverage"] == "FULL_VISIBLE":
                break
        # Prefer a complete attempt; otherwise keep the most informative
        # partial attempt. Never union retries to manufacture completeness.
        chosen_rows, chosen = max(reported, key=lambda item: (
            item[1]["coverage"] == "FULL_VISIBLE", len(item[0])))
        leaves.append({"start": lo.isoformat(), "end": hi.isoformat(), "attempts": len(reported),
                       "unique_records": len(chosen_rows), **chosen})
        accept(chosen_rows)
        return len(chosen_rows)

    if oldest <= newest:
        collect((oldest, newest))
    complete = (not cross_duplicates and all(x["coverage"] == "FULL_VISIBLE" for x in leaves)
                and all(x["count_matches_or_is_capped"] for x in splits))
    errors = {x["error"] for x in leaves if x["error"]}
    if any(not x["count_matches_or_is_capped"] for x in splits):
        errors.add("one or more disjoint-window totals do not reconcile with their parent")
    return records.values(), {
        "coverage": "FULL_VISIBLE" if complete else "PARTIAL",
        "snapshot_start_utc": oldest.isoformat(), "snapshot_end_utc": newest.isoformat(),
        "pages_read": sum(x["pages_read"] for x in leaves), "unique_records": len(records),
        "reported_totals": sorted({n for x in leaves for n in x["reported_totals"]}),
        "pagination_ended": all(x.get("pagination_ended", False) for x in leaves),
        "duplicates": cross_duplicates + sum(x["duplicates"] for x in leaves),
        "cross_window_duplicates": cross_duplicates,
        "outside_window": sum(x["outside_window"] for x in leaves),
        "malformed": sum(x["malformed"] for x in leaves),
        "requests": calls, "max_requests": max_requests, "window_retries": repeats,
        "windows": sorted(leaves, key=lambda x: x["start"]),
        "search_cap_splits": sorted(splits, key=lambda x: (x["start"], x["end"])),
        "error": "; ".join(sorted(errors)) or None,
    }


def stable_registry(fetch, max_pages):
    # The registry endpoint has no created filter. A retry must pass
    # independently; do not combine partial registries.
    snapshots = []
    for _ in range(ATTEMPTS):
        rows, report = paginate(fetch, "workflows", max_pages)
        snapshots.append((list(rows), report))
        if report["coverage"] == "FULL_VISIBLE":
            break
    rows, report = max(snapshots, key=lambda value: (
        value[1]["coverage"] == "FULL_VISIBLE", len(value[0])))
    return rows, {**report, "attempts": len(snapshots)}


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
    p.add_argument("--max-pages", default=30, type=int, help="each endpoint/window, 100 results per page")
    p.add_argument("--max-run-requests", default=120, type=int,
                   help="total live run requests including splits and bounded retries")
    a = p.parse_args(argv)
    if not SLUG.fullmatch(a.repo) or any(s in {".", ".."} for s in a.repo.split("/")):
        p.error("--repo expects owner/name")
    if min(a.stale_days, a.max_pages, a.max_run_requests) < 1:
        p.error("stale-days, max-pages and max-run-requests must be positive")
    index = json.loads(a.inventory.read_text(encoding="utf-8"))
    paths = {i["path"] for i in index["occurrences"]}
    # Hash only the consumed set, independent of inventory JSON presentation.
    paths_sha = hashlib.sha256(("\n".join(sorted(paths)) + "\n").encode()).hexdigest()
    started = datetime.now(timezone.utc)
    as_of = a.as_of or started.replace(microsecond=0)
    if a.offline_pages:
        fetch = offline_fetcher(json.loads(a.offline_pages.read_text(encoding="utf-8")))
    else:
        fetch = api_fetcher(a.repo, os.environ.get("GH_TOKEN"))
    if a.offline_pages:
        registry, reg_report = paginate(fetch, "workflows", a.max_pages)
        runs, run_report = paginate(fetch, "runs", a.max_pages)
    else:
        registry, reg_report = stable_registry(fetch, a.max_pages)
        runs, run_report = stable_runs(fetch, completed_second(as_of, started),
                                       a.max_pages, a.max_run_requests)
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
        "limits": ["FULL_VISIBLE applies only to records visible to the endpoints in the reported capture scope.",
                   "Live run snapshots end at the last complete UTC second; closed search windows are disjoint.",
                   f"Live History API shares a {LIVE_API_SECONDS}-second time budget.",
                   "A run may update after cutoff; the window filters creation time, not the conclusion timestamp.",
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
        if run_report["coverage"] != "FULL_VISIBLE":
            print(
                "Run history partial diagnostics: " + json.dumps({
                    "error": run_report.get("error"),
                    "requests": run_report.get("requests"),
                    "max_requests": run_report.get("max_requests"),
                    "unique_records": run_report.get("unique_records"),
                    "windows": len(run_report.get("windows") or []),
                    "splits": len(run_report.get("search_cap_splits") or []),
                    "cross_window_duplicates": run_report.get("cross_window_duplicates"),
                    "outside_window": run_report.get("outside_window"),
                    "malformed": run_report.get("malformed"),
                }, sort_keys=True),
                file=sys.stderr,
            )
        print("History is partial; inspect workflow_history_coverage.json.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
