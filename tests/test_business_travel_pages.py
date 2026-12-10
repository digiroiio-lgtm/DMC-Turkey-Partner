"""Business & Trade Travel pilot: Izmir and Aegean olive-oil pages (Dec 2026)."""

import json
import re
import sys
import unittest

from test_calculator_proposal import ROOT

sys.path.insert(0, str(ROOT / "tools"))
import business_travel_build as build  # noqa: E402
import business_travel_data as data  # noqa: E402

FORBIDDEN = [r"\bour partners?\b", r"\bin partnership with\b", r"\bagreement\b", r"wholesaleoliveoil",
             r"\bexclusive (?:partner|agent)\b", r"/100\b"]


def read(rel):
    return (ROOT / rel / "index.html").read_text(encoding="utf-8")


class BusinessTravelPageTests(unittest.TestCase):
    def test_builder_is_idempotent(self):
        header, footer = build.chrome()
        for key, spec in data.PAGES.items():
            self.assertEqual(build.page(key, header, footer) + "\n", read(spec["path"]), key)

    def test_structure_and_schema(self):
        for key, spec in data.PAGES.items():
            text = read(spec["path"])
            self.assertEqual(len(re.findall(r"<h1\b", text)), 1, key)
            self.assertIn('<link rel="canonical" href="https://dmcturkeypartner.com/%s/">' % spec["path"], text)
            blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)]
            types = {b.get("@type") for b in blocks}
            self.assertIn("BreadcrumbList", types, key)
            faq = [b for b in blocks if b.get("@type") == "FAQPage"][0]
            self.assertEqual(len(faq["mainEntity"]), text.count('class="faq-item"'), key)
            for href in set(re.findall(r'href="(/[^"#?]*)"', text)):
                if href.endswith("/") and not href.startswith(("/assets/", "/cdn-cgi/")):
                    self.assertTrue((ROOT / href.strip("/") / "index.html").exists() or href == "/", (key, href))

    def test_sources_are_cited_and_external_claims_stay_cautious(self):
        for key, spec in data.PAGES.items():
            text = read(spec["path"])
            for sid in spec.get("sources", []):
                self.assertIn(data.SOURCES[sid][1], text, (key, sid))
            low = re.sub(r"<[^>]+>", " ", text.split('<main id="main-content">')[1].split("</main>")[0]).lower()
            for pattern in FORBIDDEN:
                self.assertIsNone(re.search(pattern, low), (key, pattern))

    def test_menu_on_every_english_page(self):
        for path in ROOT.rglob("*.html"):
            if ".git" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            if '<html lang="en"' in text and 'id="nav-services"' in text:
                self.assertEqual(text.count(build.NAV_BEGIN), 1, path)
                self.assertEqual(text.count("<!-- izmir-nav -->"), 1, path)
            if '<html lang="en"' not in text:
                self.assertNotIn(build.NAV_BEGIN, text, path)

    def test_consent_and_ga4_are_loaded(self):
        for key, spec in data.PAGES.items():
            text = read(spec["path"])
            self.assertEqual(text.count("<!-- site-identity:begin -->"), 1, key)
            self.assertIn('src="/assets/js/privacy.js" defer data-ga4="G-', text, key)

    def test_izmir_on_destinations_hub(self):
        text = read("destinations")
        self.assertEqual(text.count(build.CARD_BEGIN), 1)
        self.assertIn('href="/destinations/izmir/"', text)


if __name__ == "__main__":
    unittest.main()
