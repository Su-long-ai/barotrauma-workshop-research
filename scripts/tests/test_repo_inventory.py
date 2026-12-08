import csv
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

spec=importlib.util.spec_from_file_location("repo_inventory",Path(__file__).resolve().parents[1]/"repo_inventory.py")
inv=importlib.util.module_from_spec(spec)
spec.loader.exec_module(inv)


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        cwd=os.getcwd(); self.addCleanup(os.chdir,cwd);os.chdir(self.tmp.name)
        self.git("init","-q"); self.git("config","user.name","test"); self.git("config","user.email","test@example.invalid")
        self.w=Path(".github/workflows");self.w.mkdir(parents=True)
        (self.w/"gate.yml").write_text("name: gate\non: [push]\njobs:\n  t:\n    runs-on: ubuntu-latest\n    steps: []\n")
        (self.w/"ignored.txt").write_text("not a workflow")
        Path("状态.md").write_text("基线")
        self.git("add",".");self.git("commit","-qm","base");self.base=self.git("rev-parse","HEAD")
        (self.w/"gate.yml").write_text("name: gate\non: workflow_dispatch\njobs:\n  t:\n    runs-on: windows-latest\n    steps: []\n")
        (self.w/"bad.yaml").write_text("jobs:\n  [x\n")
        self.git("add",".");self.git("commit","-qm","topic");self.topic=self.git("rev-parse","HEAD")
        self.roles={"main":"main","integration":"integration/current","release":"release/current"}
        self.refs={"main":self.base,"integration/current":self.topic,"release/current":self.base,"agent/fleet":self.topic}
        self.report=inv.make_report(self.refs,self.roles)
        for fn in (inv.tree,inv.spec): self.addCleanup(fn.cache_clear)

    @staticmethod
    def git(*args):
        return subprocess.check_output(["git",*args],text=True).strip()

    def test_remote_symbolic_head_excluded(self):
        for name,sha in self.refs.items(): self.git("update-ref","refs/remotes/origin/"+name,sha)
        self.git("symbolic-ref","refs/remotes/origin/HEAD","refs/remotes/origin/main")
        self.assertEqual(inv.refs_now(),self.refs)

    def test_all_branches_distinct_workflow_definitions_and_unicode_paths(self):
        self.assertEqual(len(self.report["branches"]),4)
        files=inv.tree(self.base);self.assertIn("状态.md",files)
        self.assertNotIn(".github/workflows/ignored.txt",{r["path"] for r in self.report["occurrences"]})
        versions=self.report["workflow_versions"];self.assertEqual(len(versions),3)
        self.assertEqual({tuple(x["events"]) for x in versions.values() if x["parse"]=="OK"},{("push",),("workflow_dispatch",)})
        head=next(x for x in self.report["branches"] if x["name"]=="main")
        self.assertEqual(head["relation"]["integration"]["behind_commits"],1)

    def test_drift_preserves_old_failure_and_detects_new_one(self):
        state=inv.gate_state(self.report)
        self.assertEqual(len(state["unparseable"]),1)
        before={"paths":[],"unparseable":[]}
        self.assertEqual(len(inv.drift({},self.refs,before,state)["new_unparseable"]),1)
        delta=inv.drift(self.refs,self.refs,state,state)
        self.assertFalse(delta["new_unparseable"])
        self.assertEqual(len(delta["historical_unparseable_still_present"]),1)

    def test_artifact_coverage_and_determinism(self):
        out=Path("out");inv.emit(self.report,out)
        with (out/"catalog.csv").open() as f:
            rows=list(csv.DictReader(f))
        r=next(x for x in rows if x["path"]=="状态.md")
        self.assertEqual(set(r["branches"].split(";")),set(self.refs))
        first={p.name:p.read_bytes() for p in out.iterdir()}
        inv.emit(self.report,out)
        self.assertEqual(first,{p.name:p.read_bytes() for p in out.iterdir()})
        with (out/"workflows.csv").open() as f: dispositions={r["disposition"] for r in csv.DictReader(f)}
        self.assertTrue(dispositions <= {"TRACK","KEEP","UNKNOWN"})
        self.assertIn("UNKNOWN:",(out/"INDEX.md").read_text())

    def test_unknown_authority_and_non_sha_fail_closed(self):
        with self.assertRaises(ValueError):inv.make_report({"main":self.base},self.roles)
        with self.assertRaises(ValueError):inv.make_report(dict(self.refs,main="HEAD"),self.roles)
