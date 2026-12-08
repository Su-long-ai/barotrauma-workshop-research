import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage_b0_bhu_announcement_language as gate

SRC = '''<?xml version="1.0" encoding="utf-8"?>
<announcements><announcement id="mock1">
  <title language="English">Fixture title</title>
  <body language="English">Fixture body</body>
  <title language="Russian">Синтетический пример</title>
  <body language="Russian">Проба</body>
  <title language="SimplifiedChinese">测试标题</title>
  <body lang='SimplifiedChinese'>测试正文</body>
</announcement></announcements>
'''.encode("utf-8")


class AliasTest(unittest.TestCase):
    def build(self, source=SRC):
        return gate.normalize(source, gate.digest(source), ("mock1",))

    def test_before_english_after_chinese(self):
        old = gate.rows(SRC)["mock1"]
        fixed, tokens = self.build()
        after = gate.rows(fixed)["mock1"]
        self.assertEqual(2, tokens)
        self.assertEqual("Fixture title", gate.resolve_record(old, "title"))
        self.assertEqual("Fixture body", gate.resolve_record(old, "body"))
        self.assertEqual("测试标题", gate.resolve_record(after, "title"))
        self.assertEqual("测试正文", gate.resolve_record(after, "body"))
        self.assertEqual("测试标题", gate.resolve_record(after, "title", "simplified CHINESE"))

    def test_only_two_literal_changes_other_langs_unchanged(self):
        fixed, _ = self.build()
        self.assertEqual(SRC.replace(b'SimplifiedChinese', b'Simplified Chinese'), fixed)
        before, after = gate.rows(SRC)["mock1"], gate.rows(fixed)["mock1"]
        for language in ("English", "Russian", "Missing"):
            for field in ("title", "body"):
                self.assertEqual(gate.resolve_record(before, field, language), gate.resolve_record(after, field, language))

    def test_rejects_reserialized_or_drifted_source(self):
        with self.assertRaisesRegex(gate.Blocked, "SOURCE_DRIFT"):
            gate.normalize(SRC+b"\n",gate.digest(SRC),("mock1",))

    def test_rejects_extra_duplicate_alias_even_with_hash(self):
        changed=SRC.replace(b"</announcement>",b'<title language="Simplified Chinese">new</title></announcement>')
        with self.assertRaisesRegex(gate.Blocked, "LOCALE_SOURCE_DRIFT"):
            self.build(changed)

    def test_rejects_changed_ids_even_with_hash(self):
        with self.assertRaisesRegex(gate.Blocked,"ANNOUNCEMENT_ID_OR_SEQUENCE_DRIFT"):
            self.build(SRC.replace(b'mock1', b'mock2'))

    def test_rejects_schema_and_doctype(self):
        with self.assertRaisesRegex(gate.Blocked, "UNSUPPORTED_XML"):
            self.build(SRC.replace(b"<announcements>", b"<!DOCTYPE announcements><announcements>"))

    def test_lexical_match_in_comment_does_not_pass(self):
        with self.assertRaisesRegex(gate.Blocked, "UNEXPECTED_LEXICAL_DIFF"):
            self.build(SRC.replace(b'<announcements>', b'<announcements><!-- lang="SimplifiedChinese" -->'))

    def test_stage_only_private_and_no_overwrite(self):
        data, _ = self.build()
        with tempfile.TemporaryDirectory() as part:
            p = Path(part).resolve()
            target = p/"fixture"
            if os.name != "posix":
                with self.assertRaisesRegex(gate.Blocked,"OUTPUT_PRIVACY_UNVERIFIED_ON_THIS_OS"):
                    gate.stage(target,data)
                self.assertFalse(target.exists())
                return
            gate.stage(target,data)
            self.assertEqual(data,(target/"Announcements.xml").read_bytes())
            self.assertEqual(0o700,target.stat().st_mode & 0o777)
            self.assertEqual(0o600,(target/"Announcements.xml").stat().st_mode & 0o777)
            with self.assertRaises(FileExistsError):
                gate.stage(target,data)

    def test_stage_rejects_live_directory_git_tree_and_unsafe_mode(self):
        if os.name != "posix":
            self.skipTest("POSIX stage only")
        with tempfile.TemporaryDirectory() as part:
            root = Path(part).resolve()
            (root/"ModLists").mkdir()
            with self.assertRaisesRegex(gate.Blocked,"LIVE_OR_GIT_OUTPUT_FORBIDDEN"):
                gate.stage(root/"ModLists"/"fixture",SRC)
            (root/".git").mkdir()
            with self.assertRaisesRegex(gate.Blocked,"LIVE_OR_GIT_OUTPUT_FORBIDDEN"):
                gate.stage(root/"fixture",SRC)
            (root/".git").rmdir()
            (root/"shared").mkdir();(root/"shared").chmod(0o755)
            with self.assertRaisesRegex(gate.Blocked,"OUTPUT_PARENT_NOT_PRIVATE"):
                gate.stage(root/"shared"/"fixture",SRC)


if __name__ == "__main__":
    unittest.main()
