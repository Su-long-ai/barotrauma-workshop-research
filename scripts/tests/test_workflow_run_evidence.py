"""Offline regression for Actions pagination and evidence interpretation."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import workflow_run_evidence as h

PATH = ".github/workflows/probe.yml"
REPO = "example/project"
STAMP = h.utc("2026-12-08T12:00:00Z")


def run(identity=10, conclusion="success", created="2026-12-07T12:00:00Z", **fields):
    return {
        "id": identity, "workflow_id": 1, "path": PATH, "head_branch": "main",
        "head_sha": "0"*40, "event": "workflow_dispatch", "status": "completed", "conclusion": conclusion,
        "created_at": created, "updated_at": created, "run_attempt": 1, **fields,
    }


class PaginationTests(unittest.TestCase):
    def test_full_pagination_and_empty_server(self):
        pages = [({"workflow_runs": [run()], "total_count": 2}, True),
                 ({"workflow_runs": [run(11)], "total_count": 2}, False)]
        rows, info = h.paginate(lambda _, page: pages[page - 1], "runs", 3)
        self.assertEqual([x["id"] for x in rows], [10, 11])
        self.assertEqual(info["coverage"], "FULL_VISIBLE")
        self.assertEqual(info["pages_read"], 2)
        _, empty = h.paginate(lambda *_: ({"workflows": [], "total_count": 0}, False), "workflows", 1)
        self.assertEqual(empty["coverage"], "FULL_VISIBLE")

    def test_cap_duplicate_changing_total_and_missing_next(self):
        pages = [({"workflow_runs": [run()], "total_count": 2}, True),
                 ({"workflow_runs": [run(updated_at="2026-12-08T00:00:00Z")], "total_count": 3}, False)]
        f = lambda _, page: pages[page - 1]
        _, cap = h.paginate(f, "runs", 1)
        self.assertEqual(cap["coverage"], "PARTIAL")
        self.assertFalse(cap["pagination_ended"])
        rows, duplicate = h.paginate(f, "runs", 2)
        self.assertEqual(list(rows)[0]["updated_at"], "2026-12-08T00:00:00Z")
        self.assertEqual(duplicate["duplicates"], 1)
        self.assertEqual(duplicate["reported_totals"], [2, 3])
        self.assertEqual(duplicate["coverage"], "PARTIAL")
        _, gap = h.paginate(lambda *_: ({"workflow_runs": [run()], "total_count": 2}, False), "runs", 2)
        self.assertEqual(gap["coverage"], "PARTIAL")

    def test_http_failure_keeps_fetched_partial_rows(self):
        def f(_, page):
            if page == 1:
                return {"workflow_runs": [run()], "total_count": 2}, True
            raise RuntimeError("HTTP 403")
        rows, info = h.paginate(f, "runs", 2)
        self.assertEqual(list(rows)[0]["id"], 10)
        self.assertEqual(info["error"], "HTTP 403")
        self.assertEqual(info["coverage"], "PARTIAL")

    def test_malformed_response_stays_partial(self):
        _, info = h.paginate(lambda *_: ({"workflow_runs": [{}], "total_count": 1}, False), "runs", 1)
        self.assertEqual(info["malformed"], 1)
        self.assertEqual(info["coverage"], "PARTIAL")

    @patch.object(h, "build_opener")
    def test_api_is_read_only_and_does_not_leak_http_error_details(self, fake):
        fake.return_value.open.side_effect = HTTPError("https://api.github.com", 403, "sensitive", {}, None)
        fetch = h.api_fetcher(REPO, "example-token")
        with self.assertRaisesRegex(RuntimeError, r"^HTTP 403$"):
            fetch("runs", 1)
        req = fake.return_value.open.call_args.args[0]
        self.assertEqual(req.get_method(), "GET")
        self.assertEqual(req.full_url, f"https://api.github.com/repos/{REPO}/actions/runs?per_page=100&page=1")
        self.assertEqual(req.get_header("Authorization"), "Bearer example-token")
        self.assertIsInstance(fake.call_args.args[0], h.NoRedirect)


class StableWindowTests(unittest.TestCase):
    def test_cutoff_never_uses_incomplete_utc_second(self):
        now = h.utc("2026-12-08T12:57:05.300Z")
        self.assertEqual(h.completed_second(now, now), h.utc("2026-12-08T12:57:04Z"))
        historical = h.utc("2026-12-07T13:00:00Z")
        self.assertEqual(h.completed_second(historical, now), historical)
        self.assertEqual(h.completed_second(h.utc("2026-12-09T00:00:00Z"), now),
                         h.utc("2026-12-08T12:57:04Z"))

    @patch.object(h, "build_opener")
    def test_live_request_uses_full_timestamp_closed_range(self, fake):
        fake.return_value.open.side_effect = HTTPError("https://api.github.com", 503, "private", {}, None)
        fetch = h.api_fetcher(REPO, "test")
        window = (h.utc("2026-12-08T12:00:00Z"), h.utc("2026-12-08T12:00:07Z"))
        with self.assertRaisesRegex(RuntimeError, "^HTTP 503$"):
            fetch("runs", 2, window)
        req = fake.return_value.open.call_args.args[0]
        from urllib.parse import parse_qs, urlsplit
        self.assertEqual(parse_qs(urlsplit(req.full_url).query), {
            "per_page": ["100"], "page": ["2"],
            "created": ["2026-12-08T12:00:00Z..2026-12-08T12:00:07Z"]})

    @patch.object(h.time, "monotonic", side_effect=[10, 251])
    @patch.object(h, "build_opener")
    def test_live_time_budget_refuses_unbounded_calls(self, fake, unused_clock):
        get = h.api_fetcher(REPO, None)
        with self.assertRaisesRegex(RuntimeError, "time budget exhausted"):
            get("workflows", 1)
        fake.return_value.open.assert_not_called()

    def fixture(self):
        begin, finish = h.utc("2026-12-08T12:00:00Z"), h.utc("2026-12-08T12:00:07Z")
        rows = [run(i + 10, created=f"2026-12-08T12:00:0{i}Z") for i in (0, 2, 3, 4, 7)]
        return (begin, finish), rows

    @patch.object(h, "PER_PAGE", 2)
    def test_subcap_history_is_partitioned_to_single_page_leaves(self):
        window, records = self.fixture()
        calls = []
        def get(_, page, w):
            calls.append((page, w))
            matching = [r for r in records if w[0] <= h.utc(r["created_at"]) <= w[1]]
            return {"workflow_runs": matching[:2], "total_count": len(matching)}, len(matching) > 2
        rows, result = h.stable_runs(get, window[1], 10, 30, oldest=window[0])
        self.assertEqual({r["id"] for r in rows}, {r["id"] for r in records})
        self.assertEqual(result["coverage"], "FULL_VISIBLE")
        self.assertEqual(result["cross_window_duplicates"], 0)
        self.assertTrue(result["search_cap_splits"])
        self.assertTrue(all(leaf["pages_read"] == 1 for leaf in result["windows"]))
        self.assertTrue(all(page == 1 for page, _ in calls))

    @patch.object(h, "PER_PAGE", 2)
    def test_density_split_avoids_wasting_budget_on_empty_years(self):
        oldest = h.utc("2020-01-01T00:00:00Z")
        newest = h.utc("2026-12-08T12:00:05Z")
        records = [
            run(100 + i, created=f"2026-12-08T12:00:0{i}Z")
            for i in range(6)
        ]
        calls = []
        def get(_, page, w):
            self.assertEqual(page, 1)
            calls.append(w)
            matching = sorted(
                (r for r in records if w[0] <= h.utc(r["created_at"]) <= w[1]),
                key=lambda r: r["created_at"],
                reverse=True,
            )
            return {"workflow_runs": matching[:2], "total_count": len(matching)}, len(matching) > 2

        rows, result = h.stable_runs(get, newest, 10, 10, oldest=oldest)
        self.assertEqual({r["id"] for r in rows}, {r["id"] for r in records})
        self.assertEqual(result["coverage"], "FULL_VISIBLE")
        self.assertLessEqual(result["requests"], 5)
        self.assertTrue(result["search_cap_splits"])
        self.assertTrue(all(x["strategy"] == "page-density" for x in result["search_cap_splits"]))

    @patch.object(h, "SEARCH_CAP", 3)
    def test_apparent_1000_search_results_are_partitioned_without_boundary_overlap(self):
        window, records = self.fixture()
        claims = []
        def get(_, page, w):
            claims.append(w)
            self.assertEqual(page, 1)
            rows = [r for r in records if w[0] <= h.utc(r["created_at"]) <= w[1]]
            return {"workflow_runs": rows[:3], "total_count": min(len(rows), 3)}, False
        rows, result = h.stable_runs(get, window[1], 10, 20, oldest=window[0])
        self.assertEqual({r["id"] for r in rows}, {r["id"] for r in records})
        self.assertEqual(result["coverage"], "FULL_VISIBLE")
        self.assertEqual(result["cross_window_duplicates"], 0)
        windows = result["windows"]
        self.assertEqual(windows[0]["start"], window[0].isoformat())
        self.assertEqual(windows[-1]["end"], window[1].isoformat())
        for a, b in zip(windows, windows[1:]):
            self.assertEqual((h.utc(b["start"]) - h.utc(a["end"])).total_seconds(), 1)
        self.assertGreater(len(claims), 1)

    @patch.object(h, "SEARCH_CAP", 3)
    def test_parent_count_disagreement_remains_partial(self):
        window, records = self.fixture()
        def get(_, page, w):
            matching = [r for r in records if w[0] <= h.utc(r["created_at"]) <= w[1]]
            return {"workflow_runs": matching[:3], "total_count": 6 if w == window else len(matching)}, False
        _, result = h.stable_runs(get, window[1], 4, 20, oldest=window[0])
        self.assertEqual(result["coverage"], "PARTIAL")
        self.assertIn("do not reconcile", result["error"])

    @patch.object(h, "COUNT_SATURATION", 5)
    @patch.object(h, "SEARCH_CAP", 3)
    def test_saturated_parent_count_accepts_complete_disjoint_children(self):
        window, records = self.fixture()
        records = records + [run(99, created="2026-12-08T12:00:06Z")]
        def get(_, page, w):
            matching = [r for r in records if w[0] <= h.utc(r["created_at"]) <= w[1]]
            total = 5 if w == window else len(matching)
            return {"workflow_runs": matching[:3], "total_count": total}, False
        rows, result = h.stable_runs(get, window[1], 4, 30, oldest=window[0])
        self.assertEqual({r["id"] for r in rows}, {r["id"] for r in records})
        self.assertEqual(result["coverage"], "FULL_VISIBLE")
        root = next(x for x in result["search_cap_splits"]
                    if x["start"] == window[0].isoformat() and x["end"] == window[1].isoformat())
        self.assertEqual(root["reported_total"], 5)
        self.assertEqual(root["observed"], 6)
        self.assertTrue(root["count_matches_or_is_capped"])

    @patch.object(h, "SEARCH_CAP", 3)
    def test_single_second_cap_and_budget_exhaustion_never_pass(self):
        window, records = self.fixture()
        def saturated(*_):
            return {"workflow_runs": records[:3], "total_count": 3}, False
        _, one = h.stable_runs(saturated, window[0], 5, 8, oldest=window[0])
        self.assertEqual(one["coverage"], "PARTIAL")
        self.assertIn("single-second", one["error"])
        _, budget = h.stable_runs(saturated, window[1], 5, 2, oldest=window[0])
        self.assertEqual(budget["coverage"], "PARTIAL")
        self.assertEqual(budget["requests"], 2)
        self.assertIn("budget", budget["error"])

    def test_partial_attempts_never_combined_even_if_union_looks_complete(self):
        window, rows = self.fixture()
        first = [rows[:2], rows[2:]]
        def get(*_):
            return {"workflow_runs": first.pop(0), "total_count": len(rows)}, False
        kept, result = h.stable_runs(get, window[1], 4, 10, oldest=window[0])
        self.assertEqual(result["coverage"], "PARTIAL")
        self.assertEqual(len(list(kept)), 3)
        self.assertEqual(result["window_retries"], 1)

    def test_same_cutoff_retry_survives_page_movement_only_with_clean_restart(self):
        window, candidates = self.fixture()
        calls = []
        first = [({"workflow_runs": [candidates[0]], "total_count": 2}, True),
                 ({"workflow_runs": [candidates[0]], "total_count": 3}, False),
                 ({"workflow_runs": candidates[:2], "total_count": 2}, False)]
        def get(_, page, w):
            calls.append((page, w))
            return first.pop(0)
        rows, result = h.stable_runs(get, window[1], 4, 10, oldest=window[0])
        self.assertEqual(calls, [(1, window), (2, window), (1, window)])
        self.assertEqual(result["coverage"], "FULL_VISIBLE")
        self.assertEqual(result["window_retries"], 1)
        self.assertEqual(len(list(rows)), 2)

    def test_future_or_malformed_times_do_not_count_towards_snapshot(self):
        window, _ = self.fixture()
        future = run(10, created="2026-12-08T12:00:08Z")
        malformed = run(11, created="2026-12-08T12:00:00")
        _, result = h.stable_runs(lambda *_: ({"workflow_runs": [future, malformed], "total_count": 2}, False),
                                  window[1], 4, 5, oldest=window[0])
        self.assertEqual(result["coverage"], "PARTIAL")
        self.assertEqual(result["outside_window"], 1)
        self.assertEqual(result["malformed"], 1)
        self.assertEqual(result["unique_records"], 0)

    @patch.object(h, "SEARCH_CAP", 3)
    def test_duplicate_run_claimed_in_distinct_windows_is_not_complete(self):
        window, _ = self.fixture()
        same_id_a = run(10, created="2026-12-08T12:00:02Z")
        same_id_b = run(10, created="2026-12-08T12:00:06Z")
        def get(_, page, w):
            if w == window:
                return {"workflow_runs": [same_id_a, same_id_b], "total_count": 3}, False
            rows = [r for r in (same_id_a, same_id_b) if w[0] <= h.utc(r["created_at"]) <= w[1]]
            return {"workflow_runs": rows, "total_count": len(rows)}, False
        _, result = h.stable_runs(get, window[1], 4, 20, oldest=window[0])
        self.assertEqual(result["coverage"], "PARTIAL")
        # Partition strategy is intentionally not part of the safety contract:
        # the duplicate may land inside one leaf or across two leaves, but it
        # must never disappear from the aggregate duplicate count.
        self.assertEqual(result["duplicates"], 1)

    def test_registry_recovers_only_with_a_complete_retry(self):
        evid = [({"workflows": [{"id": 1}], "total_count": 2}, False),
                ({"workflows": [{"id": 1}, {"id": 2}], "total_count": 2}, False)]
        rows, report = h.stable_registry(lambda *_: evid.pop(0), 5)
        self.assertEqual(len(rows), 2)
        self.assertEqual(report["coverage"], "FULL_VISIBLE")
        self.assertEqual(report["attempts"], 2)



class HistoryTests(unittest.TestCase):
    def test_ids_are_not_folded_and_evidence_not_promoted(self):
        paths = {PATH, ".github/workflows/empty.yml"}
        definitions = [{"id": 1, "path": PATH, "state": "active"}, {"id": 2, "path": PATH, "state": "disabled"}]
        runs = [run(), run(11, "failure", "2026-10-01T12:00:00Z"), run(12, "cancelled", "2026-12-08T11:59:59Z"),
                run(13, None, "2026-12-08T11:59:59Z", status="in_progress", workflow_id=2)]
        rows, ignored = h.summarize(REPO, paths, definitions, runs, STAMP, 30)
        data = [dict(zip(h.FIELDS, row)) for row in rows]
        self.assertFalse(ignored)
        self.assertEqual(data[0]["run_visibility"], "NOT_OBSERVED")
        self.assertEqual(data[0]["registry_state"], "NOT_LISTED")
        self.assertEqual(data[1]["latest_conclusion"], "cancelled")
        self.assertEqual(data[1]["success_evidence"], "RECENT")
        self.assertEqual(data[1]["failure_evidence"], "STALE")
        self.assertEqual(data[1]["failure_head_sha"], "0"*40)
        self.assertEqual(data[1]["success_run_url"], f"https://github.com/{REPO}/actions/runs/10")
        self.assertEqual(data[2]["registry_state"], "disabled")
        self.assertEqual(data[2]["success_evidence"], "NOT_OBSERVED")
        self.assertEqual(data[2]["failure_evidence"], "NOT_OBSERVED")

    def test_path_ref_and_formula_safety(self):
        self.assertEqual(h.path_of({"path": PATH + "@refs/heads/main"}), PATH)
        self.assertEqual(h.path_of({"path": "../probe.yml"}), "")
        self.assertEqual(h.path_of({"path": None}), "")
        self.assertEqual(h.safe_csv(" +sum(1)"), "' +sum(1)")
        self.assertEqual(h.recency(run(created="2026-11-08T12:00:00Z"), STAMP, 30), "RECENT")
        self.assertEqual(h.recency(run(created="invalid"), STAMP, 30), "TIME_UNKNOWN")

    def test_offline_cli_partial_report_has_evidence_without_secrets(self):
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            inventory, pages = d / "inventory.json", d / "data.json"
            inventory.write_text(json.dumps({"occurrences": [{"path": PATH}]}))
            pages.write_text(json.dumps({
                "workflows": [{"payload": {"workflows": [], "total_count": 0}, "has_next": False}],
                "runs": [{"payload": {"workflow_runs": [run(actor={"login":"never-store-this"})],
                                      "total_count": 2}, "has_next": True}],
            }))
            args = ["--repo", REPO, "--inventory", str(inventory), "--out", str(d / "out"),
                    "--offline-pages", str(pages), "--max-pages", "1", "--as-of", STAMP.isoformat()]
            with patch.object(h.sys, "stderr"), patch.object(h.sys, "stdout"):
                self.assertEqual(h.main(args), 2)
            md = json.loads((d / "out/workflow_history_coverage.json").read_text())
            self.assertEqual(md["runs"]["coverage"], "PARTIAL")
            self.assertEqual(md["counts"]["git_paths_with_run"], 1)
            result = (d / "out/workflow_history.csv").read_text()
            self.assertNotIn("never-store-this", result)
            self.assertEqual(list(csv.DictReader(result.splitlines()))[0]["observed_runs"], "1")


if __name__ == "__main__":
    unittest.main()
