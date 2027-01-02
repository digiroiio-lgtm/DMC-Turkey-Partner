"""Redirect rules in vercel.json.

Vercel did not match "/old-page/" with the rules "/old-page" and "/old-page/:path*", so
retired URLs in their indexed (trailing-slash) form answered 404 (see
tools/redirects_trailing_slash.py). Every slash-less source needs its slash twin.
"""

import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Redirects(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "vercel.json"), encoding="utf-8") as handle:
            self.rules = json.load(handle)["redirects"]

    def test_every_redirect_has_a_trailing_slash_twin(self):
        sources = {r["source"] for r in self.rules}
        for r in self.rules:
            src = r["source"]
            if ":" in src or src.endswith("/") or r["destination"] == src + "/":
                continue
            if os.path.isfile(os.path.join(ROOT, src.strip("/"), "index.html")):
                continue
            with self.subTest(source=src):
                self.assertIn(src + "/", sources)

    def test_no_redirect_points_at_a_missing_page(self):
        for r in self.rules:
            dest = r["destination"].split("#")[0].split("?")[0]
            if dest.startswith("http") or ":" in dest:
                continue
            with self.subTest(source=r["source"]):
                target = os.path.join(ROOT, dest.strip("/"), "index.html") if dest.endswith("/") else os.path.join(ROOT, dest.strip("/"))
                self.assertTrue(os.path.exists(target) or dest == "/", dest)

    def test_no_source_is_listed_twice(self):
        sources = [r["source"] for r in self.rules]
        self.assertEqual(len(sources), len(set(sources)))


if __name__ == "__main__":
    unittest.main()
