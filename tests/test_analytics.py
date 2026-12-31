"""GA4 safeguards in assets/js/privacy.js and the lead events.

- Analytics loads only on the live host, even after consent: preview deployments
  and local test servers (127.0.0.1) used to send data to the GA4 property.
- Event parameters that GA4 reads as campaign fields (source, medium, campaign,
  utm_*, campaign_*) are renamed, so a form event can no longer overwrite the
  session's traffic source ("Unassigned" traffic).
- Every lead form sends generate_lead with a lead_type, so one key event counts
  all leads.
"""

import os
import shutil
import threading
import unittest
from functools import partial
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

from test_calculator_proposal import ROOT, StaticHandler

ACCEPTED = "localStorage.setItem('dmc_cookie_choice_v1', JSON.stringify({version: 1, analytics: true, savedAt: Date.now() - 1000}));"


class AnalyticsSource(unittest.TestCase):
    def test_every_lead_form_sends_generate_lead_with_a_type(self):
        main = (ROOT / "assets/js/main.js").read_text(encoding="utf-8")
        fam = (ROOT / "assets/js/fam-trip-campaign.js").read_text(encoding="utf-8")
        calc = (ROOT / "assets/js/calculator.js").read_text(encoding="utf-8")
        self.assertIn('lead_type:        "proposal_form"', main)
        self.assertIn('track("generate_lead", { lead_type: "fam_trip" })', fam)
        self.assertIn('lead_type: "estimate_email"', calc)

    def test_page_language_is_sent_with_every_event(self):
        js = (ROOT / "assets/js/privacy.js").read_text(encoding="utf-8")
        self.assertIn("page_language:", js)


class AnalyticsBrowser(unittest.TestCase):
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

    def open(self, path):
        context = self.browser.new_context()
        self.addCleanup(context.close)
        context.add_init_script(ACCEPTED)
        self.external = []

        def route(r):
            if urlsplit(r.request.url).netloc != urlsplit(self.base_url).netloc:
                self.external.append(r.request.url)
                return r.abort()
            return r.continue_()
        context.route("**/*", route)
        page = context.new_page()
        page.goto(self.base_url + path)
        page.wait_for_load_state("networkidle")
        return page

    def test_no_google_tag_off_the_live_host_even_with_consent(self):
        page = self.open("/dmc-turkey/")
        self.assertTrue(page.evaluate("window.dmcPrivacy.analyticsAllowed()"))
        self.assertEqual([u for u in self.external if "googletagmanager" in u or "google-analytics" in u], [])

    def test_reserved_campaign_parameters_are_renamed(self):
        page = self.open("/dmc-turkey/")
        sent = page.evaluate("""() => {
            const out = [];
            window.gtag = function () { out.push(Array.from(arguments)); };
            window.dmcPrivacy.trackEvent('generate_lead', {lead_type: 'proposal_form', source: '/cs/dmc-turecko/',
                campaign: 'x', utm_source: 'newsletter', campaign_name: 'uk_fam_trip_2027', page_path: '/p/'});
            return out;
        }""")
        self.assertEqual(len(sent), 1)
        name, params = sent[0][1], sent[0][2]
        self.assertEqual(name, "generate_lead")
        self.assertEqual(params, {"lead_type": "proposal_form", "form_source": "/cs/dmc-turecko/",
                                  "form_campaign": "x", "lead_utm_source": "newsletter",
                                  "promo_name": "uk_fam_trip_2027", "page_path": "/p/"})
        for reserved in ("source", "medium", "campaign", "utm_source", "campaign_name"):
            self.assertNotIn(reserved, params)


if __name__ == "__main__":
    unittest.main()
