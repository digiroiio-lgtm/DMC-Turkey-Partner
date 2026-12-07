"""Industry (sector) pages and the Selected Works sector filter (Sprint 3, Dec 2026)."""

import json
import os
import re
import shutil
import sys
import threading
import unittest
from functools import partial
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

from test_calculator_proposal import ROOT, StaticHandler

sys.path.insert(0, str(ROOT / "tools"))
import industry_data as data  # noqa: E402
import industry_pages_build as build  # noqa: E402

PAGES = ["industries"] + ["industries/%s" % p["slug"] for p in data.PAGES.values()]


def read(rel):
    return (ROOT / rel / "index.html").read_text(encoding="utf-8")


class IndustryPageTests(unittest.TestCase):
    def test_every_project_has_a_sector_and_a_page(self):
        works = sorted(p.name for p in (ROOT / "selected-works").iterdir() if (p / "index.html").exists())
        self.assertEqual(sorted(data.PROJECT_SECTOR), works)
        self.assertTrue(set(data.PROJECT_SECTOR.values()) <= set(data.SECTOR_LABELS))

    def test_builder_is_idempotent(self):
        cards = build.cards()
        self.assertEqual(build.hub_page() + "\n", read("industries"))
        for key, spec in data.PAGES.items():
            self.assertEqual(build.sector_page(key, spec, cards) + "\n", read("industries/" + spec["slug"]), key)

    def test_structured_data_and_project_links(self):
        for rel in PAGES:
            text = read(rel)
            blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)]
            types = {b.get("@type") for b in blocks}
            self.assertIn("CollectionPage", types, rel)
            self.assertIn("BreadcrumbList", types, rel)
            self.assertEqual(len(re.findall(r"<h1\b", text)), 1, rel)
            self.assertIn('<link rel="canonical" href="https://dmcturkeypartner.com/%s/">' % rel, text)
            for href in re.findall(r'href="(/(?:selected-works|industries)/[^"#?]*)"', text):
                self.assertTrue((ROOT / href.strip("/") / "index.html").exists(), (rel, href))
        for key, spec in data.PAGES.items():
            text = read("industries/" + spec["slug"])
            projects = [s for s, sec in data.PROJECT_SECTOR.items() if sec == key]
            for slug in projects:
                self.assertIn('href="/selected-works/%s/"' % slug, text)
            faq = [b for b in (json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S))
                   if b.get("@type") == "FAQPage"][0]
            self.assertEqual(len(faq["mainEntity"]), text.count('class="faq-item"'))

    def test_pages_are_linked_and_listed(self):
        self.assertIn('href="/industries/"', read("selected-works"))
        self.assertIn('href="/industries/"', read("corporate-events-turkey"))
        sitemap = (ROOT / "sitemap-services.xml").read_text(encoding="utf-8")
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        for rel in PAGES:
            self.assertIn("https://dmcturkeypartner.com/%s/" % rel, sitemap)
            self.assertIn("https://dmcturkeypartner.com/%s/" % rel, llms)

    def test_every_card_carries_its_sector(self):
        text = read("selected-works")
        for slug, sector in data.PROJECT_SECTOR.items():
            self.assertRegex(text, r'href="/selected-works/%s/" data-works-card data-sector="%s"' % (re.escape(slug), sector))


class SectorFilterBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), partial(StaticHandler, directory=str(ROOT)))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base_url = "http://127.0.0.1:" + str(cls.server.server_port)
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        chromium = os.environ.get("DMC_CHROMIUM") or shutil.which("chromium")
        options = {"headless": True}
        if chromium:
            options["executable_path"] = chromium
        cls.browser = cls.playwright.chromium.launch(**options)
        cls.addClassCleanup(cls.browser.close)

    def open(self, path, width=1280):
        context = self.browser.new_context(viewport={"width": width, "height": 900})
        self.addCleanup(context.close)
        base = urlsplit(self.base_url).netloc
        context.route("**/*", lambda r: r.continue_() if urlsplit(r.request.url).netloc == base else r.abort())
        page = context.new_page()
        page.goto(self.base_url + path, wait_until="networkidle")
        return page

    def test_sector_buttons_filter_the_cards(self):
        page = self.open("/selected-works/")
        page.locator('[data-works-filter="sector:banking-insurance"]').click()
        visible = page.locator("[data-works-card]:visible")
        expected = sum(1 for s in data.PROJECT_SECTOR.values() if s == "banking-insurance")
        self.assertEqual(visible.count(), expected)
        page.locator('[data-works-filter="corporate-events"]').click()
        self.assertGreater(page.locator("[data-works-card]:visible").count(), 0)
        page.locator('[data-works-filter=""]').click()
        self.assertEqual(page.locator("[data-works-card]:visible").count(), len(data.PROJECT_SECTOR))

    def test_no_horizontal_overflow(self):
        for rel in PAGES:
            for width in (375, 1280):
                with self.subTest(page=rel, width=width):
                    page = self.open("/%s/" % rel, width)
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)


if __name__ == "__main__":
    unittest.main()
