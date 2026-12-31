"""Sprint 5: project FAQ wording and the CSV-driven Outcome sections (Dec 2026)."""

import csv
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import selected_works_enrich as enrich  # noqa: E402
import selected_works_outcomes as outcomes  # noqa: E402

PAGES = sorted((ROOT / "selected-works").glob("*/index.html"))


class ProjectFaqTests(unittest.TestCase):
    def test_no_raw_iso_dates_or_repeated_places(self):
        for path in PAGES:
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"take place\?</h3><p>In \d{4}-\d{2}", path.parent.name)
            for place in re.findall(r"held\?</h3><p>At ([^<]+)</p>", text):
                parts = [p.strip().lower() for p in place.rstrip(".").split(",")]
                self.assertNotEqual(parts[0], parts[1], path.parent.name)

    def test_human_dates(self):
        self.assertEqual(enrich.human_date("2024-04-04"), "4 April 2024")
        self.assertEqual(enrich.human_date("2026-05"), "May 2026")
        self.assertEqual(enrich.human_date("2025"), "2025")


class OutcomeTests(unittest.TestCase):
    def test_csv_lists_every_project(self):
        with open(ROOT / "content" / "selected-works-outcomes.csv", encoding="utf-8", newline="") as handle:
            slugs = sorted(row["slug"] for row in csv.DictReader(handle))
        self.assertEqual(slugs, sorted(p.parent.name for p in PAGES))

    def test_pages_match_the_csv(self):
        out = subprocess.run([sys.executable, str(ROOT / "tools" / "selected_works_outcomes.py")],
                             capture_output=True, text=True, check=True).stdout
        self.assertIn("(0 changed)", out)

    def test_section_rules(self):
        page = PAGES[0].read_text(encoding="utf-8")
        row = {"slug": PAGES[0].parent.name, "guests": "220", "countries": "6", "nights": "",
               "outcome_note": "Awards gala on the final night.", "quote": "Ran to the minute.",
               "quote_name_role": "A. Client, Director", "quote_permission": "no"}
        text = outcomes.apply(page, row)
        self.assertIn('<h2>Outcome</h2>', text)
        self.assertIn("<dt>Guests</dt><dd>220</dd>", text)
        self.assertNotIn("Ran to the minute.", text)  # no permission, no quote
        row["quote_permission"] = "yes"
        self.assertIn("<blockquote><p>Ran to the minute.</p><footer>A. Client, Director</footer></blockquote>",
                      outcomes.apply(page, row))
        self.assertEqual(outcomes.apply(outcomes.apply(page, row), row), outcomes.apply(page, row))
        empty = {k: "" for k in row}
        self.assertEqual(outcomes.apply(outcomes.apply(page, row), empty), outcomes.apply(page, empty))

    def test_tool_runs_against_a_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            slug = PAGES[0].parent.name
            (Path(tmp) / "selected-works" / slug).mkdir(parents=True)
            shutil.copy(PAGES[0], Path(tmp) / "selected-works" / slug / "index.html")
            sheet = Path(tmp) / "o.csv"
            sheet.write_text("slug,guests,countries,nights,outcome_note,quote,quote_name_role,quote_permission\n"
                             "%s,150,,,,,,\n" % slug, encoding="utf-8")
            subprocess.run([sys.executable, str(ROOT / "tools" / "selected_works_outcomes.py"),
                            "--csv", str(sheet), "--root", tmp], check=True, capture_output=True)
            self.assertIn("<dt>Guests</dt><dd>150</dd>",
                          (Path(tmp) / "selected-works" / slug / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()


class NoRepeatedPlaceNames(unittest.TestCase):
    """'Titanic Deluxe Golf Belek, Belek, Antalya' and 'Turkey, Turkey' read as typos."""

    def test_project_and_event_pages_do_not_repeat_a_place(self):
        import glob
        import os
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pattern = re.compile(r"\b(Belek|Antalya|Korkuteli|Turkey|London|Lara|Bodrum|Istanbul), \1\b")
        for f in glob.glob(os.path.join(root, "selected-works", "*", "index.html")) + \
                glob.glob(os.path.join(root, "events", "*", "index.html")):
            with open(f, encoding="utf-8") as handle:
                found = pattern.findall(handle.read())
            with self.subTest(page=os.path.relpath(f, root)):
                self.assertEqual(found, [])
