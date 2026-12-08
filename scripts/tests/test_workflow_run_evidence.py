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
