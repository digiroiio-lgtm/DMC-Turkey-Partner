"""Sprint 4 planning guides and the 2027 trade-show calendar (December 2026)."""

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
import events_next_edition  # noqa: E402
import guides_build  # noqa: E402
import guides_data as data  # noqa: E402

GUIDES = ["guides/" + data.RETREATS["slug"], "guides/" + data.VENUES["slug"]]
SITE = "https://dmcturkeypartner.com"


def read(rel):
    return (ROOT / rel / "index.html").read_text(encoding="utf-8")


class GuideTests(unittest.TestCase):
    def test_builder_is_idempotent(self):
        for build in (guides_build.retreats, guides_build.venues):
            rel, html = build()
            self.assertEqual(html + "\n", read(rel), rel)

    def test_page_basics(self):
        for rel in GUIDES:
            text = read(rel)
            types = {json.loads(b).get("@type") for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)}
            self.assertTrue({"Article", "BreadcrumbList", "FAQPage"} <= types, rel)
            self.assertEqual(len(re.findall(r"<h1\b", text)), 1, rel)
            self.assertIn('<link rel="canonical" href="%s/%s/">' % (SITE, rel), text)
            for href in re.findall(r'href="(/[^"#?]*)"', re.search(r"<main.*?</main>", text, re.S).group(0)):
                self.assertTrue((ROOT / href.strip("/") / "index.html").exists() or href == "/", (rel, href))

    def test_retreat_guide_and_polish_page_are_hreflang_peers(self):
        en, pl = read(GUIDES[0]), read("pl/wyjazdy-integracyjne-turcja")
        for page in (en, pl):
            self.assertIn('hreflang="en" href="%s/%s/"' % (SITE, GUIDES[0]), page)
            self.assertIn('hreflang="pl" href="%s/pl/wyjazdy-integracyjne-turcja/"' % SITE, page)

    def test_guides_are_linked_and_listed(self):
        hub = read("guides")
        sitemaps = "".join(p.read_text(encoding="utf-8") for p in ROOT.glob("sitemap-*.xml"))
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        for rel in GUIDES:
            self.assertIn('href="/%s/"' % rel, hub)
            self.assertIn("%s/%s/" % (SITE, rel), sitemaps)
            self.assertIn("%s/%s/" % (SITE, rel), llms)


class Calendar2027Tests(unittest.TestCase):
    def test_tool_is_idempotent(self):
        before = [read("events")] + [read(s["page"].strip("/")) for s in data.SHOWS_2027]
        events_next_edition.main()
        after = [read("events")] + [read(s["page"].strip("/")) for s in data.SHOWS_2027]
        self.assertEqual(before, after)

    def test_cards_match_the_verified_dates(self):
        hub = read("events")
        self.assertIn('<option value="2027">2027</option>', hub)
        for show in data.SHOWS_2027:
            self.assertIn(show["label"], hub)
            self.assertIn(show["source"], hub)
        unannounced = [s for s in data.SHOWS_2027 if not s["start"]]
        for show in unannounced:
            page = read(show["page"].strip("/"))
            # A page still on a concluded edition carries a "Next edition" note; a page already moved to the
            # 2027 edition (tools/events_2027_migrate.py) says so in its facts and has no Event schema.
            self.assertTrue("2027 dates not yet announced by the organiser" in page
                            or ("Dates not yet announced by the organiser" in page and '"@type": "Event"' not in page))

    def test_trade_show_pages_are_year_free_and_on_the_2027_edition(self):
        import json
        redirects = {r["source"]: r["destination"] for r in json.loads((ROOT / "vercel.json").read_text())["redirects"]}
        for old, new, name, dates in (("itb-berlin-2026", "itb-berlin", "ITB Berlin 2027", "16 March 2027"),
                                      ("wtm-london-2026", "wtm-london", "London 2027", "2 November 2027"),
                                      ("ibtm-world-2026", "ibtm-world", "IBTM World 2027", "not yet announced")):
            with self.subTest(page=new):
                html = read("events/" + new)
                self.assertIn(name, re.search(r"<title>(.*?)</title>", html).group(1).replace("(WTM) ", ""))
                self.assertIn(dates, html)
                self.assertNotIn("Concluded", html)
                self.assertEqual(redirects["/events/" + old], "/events/%s/" % new)
                self.assertFalse((ROOT / "events" / old).exists())


class GuideBrowserTests(unittest.TestCase):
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

    def test_no_horizontal_overflow(self):
        base = urlsplit(self.base_url).netloc
        for rel in GUIDES + ["events"]:
            for width in (375, 1280):
                with self.subTest(page=rel, width=width):
                    context = self.browser.new_context(viewport={"width": width, "height": 900})
                    context.route("**/*", lambda r: r.continue_() if urlsplit(r.request.url).netloc == base else r.abort())
                    page = context.new_page()
                    page.goto("%s/%s/" % (self.base_url, rel), wait_until="networkidle")
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
                    context.close()


if __name__ == "__main__":
    unittest.main()
