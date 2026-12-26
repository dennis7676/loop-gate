import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/loop-gate/scripts"))
import main
import settings


def filled(stage="design"):
    sheet = main.blank("sample")
    for row in main.checklist():
        if row["group"] in main.STAGES[stage]:
            sheet["items"][row["id"]] = {"verdict": "pass", "evidence": "written in the design"}
    return sheet


def quiet(call, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = call(*args)
    return result, out.getvalue()


class GateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        env = patch.dict(os.environ, {"HOME": str(self.root)}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.cfg = settings.load(str(self.root))

    def test_missing_folder_says_what_to_do(self):
        with self.assertRaisesRegex(ValueError, "Run setup --directory"):
            settings.load()
        with self.assertRaisesRegex(ValueError, "Folder not found: .*absent"):
            settings.load(str(self.root / "absent"))

    def test_checklist_has_both_languages(self):
        rows = main.checklist()
        self.assertEqual(len(rows), 24)
        for row in rows:
            for lang in ("en", "ko"):
                self.assertTrue(all(row[lang][key].strip() for key in ("title", "ask", "evidence")))

    def test_full_sheet_is_ready(self):
        ready, text = quiet(main.report, filled())
        self.assertTrue(ready)
        self.assertIn("Pass 21/21", text)

    def test_pass_without_evidence_fails(self):
        sheet = filled()
        sheet["items"]["watch"]["evidence"] = "  "
        rows, counts = main.judge(sheet)
        self.assertEqual(counts["fail"], 1)
        self.assertIn((10, "watch", "fail", "pass without evidence"), rows)

    def test_na_needs_a_reason(self):
        sheet = filled()
        sheet["items"]["goal"] = {"verdict": "na", "evidence": ""}
        self.assertEqual(main.judge(sheet)[1]["fail"], 1)
        sheet["items"]["goal"]["evidence"] = "runs once per trigger"
        self.assertEqual(main.judge(sheet)[1], {"pass": 20, "fail": 0, "na": 1})

    def test_rows_are_never_dropped(self):
        sheet = filled()
        del sheet["items"]["blindspot"]
        rows, counts = main.judge(sheet)
        self.assertEqual(len(rows), 21)
        self.assertIn((14, "blindspot", "fail", "row missing"), rows)

    def test_unknown_item_is_rejected(self):
        sheet = filled()
        sheet["items"]["extra"] = {"verdict": "pass", "evidence": "x"}
        with self.assertRaises(ValueError):
            main.judge(sheet)

    def test_after_stage_adds_three_rows(self):
        sheet = filled()
        self.assertEqual(main.judge(sheet, "after")[1]["fail"], 3)
        self.assertEqual(main.judge(filled("after"), "after")[1]["pass"], 24)

    def test_new_does_not_replace_a_sheet(self):
        quiet(main.new, self.cfg, "nightly")
        path = self.root / "nightly.json"
        self.assertEqual(len(json.loads(path.read_text())["items"]), 24)
        path.write_text(json.dumps(filled()))
        with self.assertRaises(OSError):
            main.new(self.cfg, "nightly")
        self.assertEqual(json.loads(path.read_text())["items"]["trigger"]["verdict"], "pass")
        with self.assertRaises(ValueError):
            main.new(self.cfg, "../outside")

    def test_listing_counts_sheets(self):
        quiet(main.new, self.cfg, "nightly")
        (self.root / "weekly.json").write_text(json.dumps(filled()))
        text = quiet(main.listing, self.cfg, "en")[1]
        self.assertIn("nightly | 21 to fix | 24 to fix", text)
        self.assertIn("weekly | ready | 3 to fix", text)

    def test_example_shows_two_rows_to_fix(self):
        text = quiet(main.example)[1]
        self.assertIn("Pass 18/21 | Fail 2 | N/A 1", text)
        self.assertIn("Not ready. Fix rows 10, 14", text)


if __name__ == "__main__":
    unittest.main()
