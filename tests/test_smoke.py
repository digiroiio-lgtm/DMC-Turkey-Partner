"""Browser smoke tests for the main English pages.

Loads each key page in Chromium against the local static server (with the
deployed CSP) and checks what a visitor would notice first: the page loads,
has one H1, raises no JavaScript or CSP errors, shows no horizontal scroll on
a phone, and the new Antalya menu opens and leads to live pages.
"""

import json
import os
import shutil
import threading
import unittest
from functools import partial
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from test_calculator_proposal import ROOT, StaticHandler

PAGES = [
    "/", "/dmc-turkey/", "/services/", "/mice-turkey/", "/incentive-travel-turkey/",
    "/corporate-events-turkey/", "/white-label-dmc-turkey/", "/dmc-turkey-uk-agencies/",
    "/destinations/", "/destinations/antalya/", "/destinations/istanbul/",
    "/antalya-airport-transfers-group-transport/", "/exhibition-stands-antalya/",
    "/event-staff-antalya/", "/antalya-event-production/", "/selected-works/",
    "/insights/", "/event-costs/", "/request-proposal/", "/contact/", "/about/",
    "/de/dmc-tuerkei/", "/cs/dmc-turecko/",
    "/de/antalya-flughafen-transfer/", "/de/dmc-antalya/", "/de/mice-tuerkei/", "/de/eventkosten-antalya/",
]


class SmokeTests(unittest.TestCase):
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

        def route(r):
            url = urlsplit(r.request.url)
            if url.netloc != base:
                r.abort()
            elif url.path == "/api/geo":
                r.fulfill(status=200, content_type="application/json",
                          body=json.dumps({"country": "GB", "timezone": None, "bot": False}))
            else:
                r.continue_()

        context.route("**/*", route)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: m.type == "error" and "net::ERR_FAILED" not in m.text
                and "Failed to load resource" not in m.text and errors.append(m.text))
        response = page.goto(self.base_url + path, wait_until="load")
        return page, response, errors

    def test_key_pages_load_cleanly(self):
        for path in PAGES:
            with self.subTest(path=path):
                page, response, errors = self.open(path)
                self.assertEqual(response.status, 200)
                expect(page.locator("h1")).to_have_count(1)
                expect(page.locator("h1")).to_be_visible()
                self.assertEqual(errors, [])

    def test_no_horizontal_scroll_on_phones(self):
        for path in ("/", "/destinations/antalya/", "/dmc-turkey/", "/mice-turkey/", "/de/antalya-flughafen-transfer/"):
            with self.subTest(path=path):
                page, _, _ = self.open(path, width=375)
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 375)

    def test_antalya_menu_opens_and_links_resolve(self):
        page, _, _ = self.open("/")
        trigger = page.locator('[aria-controls="nav-antalya"]')
        expect(trigger).to_have_count(1)
        trigger.click()
        menu = page.locator("#nav-antalya")
        expect(menu).to_be_visible()
        hrefs = menu.locator("a").evaluate_all("els => els.map(e => e.getAttribute('href'))")
        self.assertIn("/destinations/antalya/", hrefs)
        for href in hrefs:
            self.assertTrue((ROOT / href.strip("/") / "index.html").exists(), href)
        self.assertEqual(page.locator('a[href^="/cop31"]').count(), 0)

    def test_related_services_block_is_visible(self):
        page, _, _ = self.open("/destinations/antalya/")
        block = page.locator(".related-services")
        expect(block).to_be_visible()
        expect(block.locator('a[href="/antalya-airport-transfers-group-transport/"]')).to_have_count(1)

    def test_footer_headings_keep_their_style(self):
        page, _, _ = self.open("/services/")
        heading = page.locator(".site-footer__heading").first
        expect(heading).to_be_visible()
        style = heading.evaluate("e => [getComputedStyle(e).textTransform, getComputedStyle(e).fontWeight]")
        self.assertEqual(style, ["uppercase", "600"])

    def test_404_page_renders(self):
        page, response, errors = self.open("/404.html")
        self.assertEqual(response.status, 200)  # the local server serves the file itself
        expect(page.locator("h1")).to_have_text("Page Not Found")
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
