import io
import json
import tempfile
import unittest
import urllib.error
import xml.dom.minidom
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from unittest import mock

from tracker import __main__ as app
from tracker import charts, leetcode, stats


def row(day, easy, medium=0, hard=0):
    return {"date": day, "easy": easy, "medium": medium, "hard": hard,
            "total": easy + medium + hard}


def profile(**changes):
    return {"easy": 3, "medium": 2, "hard": 0, "total": 5, "ranking": 1234567,
            "year_longest_streak": 2, "year_active_days": 3, "active_years": [2026],
            "badges": [("50 Days", "2026-06-11")], "languages": [("Java", 5)],
            "topics": [("Array", 4), ("C & D", 1)],
            "recent": [{"date": "2026-12-28", "title": "Two Sum", "slug": "two-sum"}], **changes}


class Streaks(unittest.TestCase):
    days = ["2026-04-01", "2026-04-02", "2026-04-03", "2026-04-10", "2026-04-11"]

    def test_current_and_longest(self):
        self.assertEqual(stats.streaks(self.days, date(2026, 4, 11)), (2, 3))

    def test_streak_survives_until_today_ends(self):
        self.assertEqual(stats.streaks(self.days, date(2026, 4, 12)), (2, 3))

    def test_streak_ends_after_a_missed_day(self):
        self.assertEqual(stats.streaks(self.days, date(2026, 4, 13)), (0, 3))

    def test_streak_crosses_new_year(self):
        self.assertEqual(stats.streaks(["2026-12-31", "2027-01-01"], date(2027, 1, 1)), (2, 2))

    def test_no_activity(self):
        self.assertEqual(stats.streaks([], date(2026, 4, 1)), (0, 0))


class Weeks(unittest.TestCase):
    def test_new_year_week_uses_iso_year(self):
        self.assertEqual(stats.iso_week(date(2027, 1, 3)), "2026-W53")

    def test_solved_per_week(self):
        rows = [row("2026-04-24", 10), row("2026-04-26", 11), row("2026-05-03", 11, 2)]
        weeks = stats.weekly(rows, {"2026-05-01": 3}, date(2026, 5, 3))
        self.assertEqual([(w["week"], w["total"], w["medium"], w["active_days"]) for w in weeks],
                         [("2026-W18", 2, 2, 1), ("2026-W17", 1, 0, 0)])


class Problems(unittest.TestCase):
    def test_merge_keeps_first_date_and_details(self):
        saved = [{"slug": "a", "title": "A", "date": "2026-01-01", "difficulty": "Easy", "topics": "Array"}]
        recent = [{"slug": "a", "title": "A", "date": "2026-02-01"},
                  {"slug": "b", "title": "B", "date": "2026-02-02"}]
        merged = stats.merge_problems(saved, recent)
        self.assertEqual([p["slug"] for p in merged], ["b", "a"])
        self.assertEqual((merged[1]["date"], merged[1]["difficulty"]), ("2026-01-01", "Easy"))


class Api(unittest.TestCase):
    def test_retries_then_succeeds(self):
        good = io.BytesIO(json.dumps({"data": {"ok": 1}}).encode())
        with mock.patch("urllib.request.urlopen", side_effect=[urllib.error.URLError("down"), good]), \
                mock.patch("time.sleep"), redirect_stdout(io.StringIO()):
            self.assertEqual(leetcode.graphql("query"), {"ok": 1})


class Charts(unittest.TestCase):
    def test_valid_svg_for_small_and_large_counts(self):
        for total in (0, 1, 104, 3000):
            s = profile(easy=total, medium=0, hard=0, total=total)
            rows = [row("2026-12-28", total)]
            for name, svg in charts.draw_all(s, rows, {"2026-12-28": 2}, date(2026, 12, 28)):
                with self.subTest(total=total, chart=name):
                    xml.dom.minidom.parseString(svg)


class EndToEnd(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        logs = self.root / "leetcode" / "logs"
        logs.mkdir(parents=True)
        (logs / "heatmap.json").write_text('{"2025-12-31": 4}')
        (self.root / "README.md").write_text(f"Top\n{app.START}\nold\n{app.END}\nBottom\n")
        self.logs = logs

    def run_tracker(self, s):
        paths = {"ROOT": self.root, "LOGS": self.logs,
                 "REPORTS": self.root / "leetcode/reports", "CHARTS": self.root / "leetcode/charts"}
        with mock.patch.multiple(app, **paths), redirect_stdout(io.StringIO()), \
                mock.patch.object(leetcode, "fetch_profile", return_value=s), \
                mock.patch.object(leetcode, "fetch_calendar", return_value={"2026-12-28": 1}), \
                mock.patch.object(leetcode, "fetch_problems",
                                  return_value={"two-sum": {"difficulty": "Easy", "topics": "Array; Hash Table"}}):
            app.main()

    def test_two_runs_in_a_day_keep_one_row_and_old_history(self):
        self.run_tracker(profile())
        first = (self.root / "README.md").read_text()
        self.run_tracker(profile())
        self.assertEqual(len((self.logs / "daily.csv").read_text().splitlines()), 2)
        self.assertEqual(json.loads((self.logs / "heatmap.json").read_text()),
                         {"2025-12-31": 4, "2026-12-28": 1})
        self.assertEqual((self.root / "README.md").read_text(), first)
        self.assertTrue(first.startswith("Top\n") and first.endswith("\nBottom\n"))
        self.assertIn("Two Sum", first)

    def test_suspicious_drop_saves_nothing(self):
        self.run_tracker(profile(easy=100, total=102))
        before = (self.logs / "daily.csv").read_text()
        with self.assertRaises(SystemExit):
            self.run_tracker(profile())
        self.assertEqual((self.logs / "daily.csv").read_text(), before)


if __name__ == "__main__":
    unittest.main()
