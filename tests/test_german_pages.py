"""German (de) service pages built by tools/de_pages_build.py.

Checks the things that make a translated page work for search and for the
visitor: German language and SEO fields, reciprocal hreflang with the English
original (and every other translation in tools/hreflang_clusters.py), German menu pointing at German pages, the proposal form, links from
the /de/dmc-tuerkei/ hub, sitemap listing, and that rebuilding changes nothing.
"""

import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import de_pages_build as de  # noqa: E402
import hreflang_clusters as hc  # noqa: E402
import seo_audit  # noqa: E402

SITE = "https://dmcturkeypartner.com"


def read(path):
    with open(os.path.join(ROOT, path.strip("/"), "index.html"), encoding="utf-8") as handle:
        return handle.read()


def alternates(html):
    return dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="https://dmcturkeypartner\.com([^"]+)">', html))


class GermanPages(unittest.TestCase):
    def test_thirteen_pages_with_german_seo_fields(self):
        self.assertEqual(len(de.PAGES), 13)
        for p in de.PAGES:
            with self.subTest(page=p["path"]):
                html = read(p["path"])
                self.assertIn('<html lang="de">', html)
                self.assertIn('<link rel="canonical" href="%s%s">' % (SITE, p["path"]), html)
                title = re.search(r"<title>(.*?)</title>", html).group(1)
                self.assertLessEqual(len(title.replace("&amp;", "&")), 65)
                self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1)
                self.assertIn('content="de_DE"', html)
                self.assertNotIn("Request a Proposal<", html)  # chrome is German

    def test_hreflang_is_reciprocal_with_english(self):
        for p in de.PAGES:
            with self.subTest(page=p["path"]):
                expected = dict(hc.cluster_of(p["path"]), **{"x-default": p["en"]})
                self.assertEqual(expected["de"], p["path"])
                self.assertEqual(expected["en"], p["en"])
                self.assertEqual(alternates(read(p["path"])), expected)
                self.assertEqual(alternates(read(p["en"])), expected)

    def test_german_menu_points_at_german_pages(self):
        for path in [p["path"] for p in de.PAGES] + [de.HUB]:
            with self.subTest(page=path):
                header = read(path).split('<main id="main-content">')[0]
                for en, de_path in de.PEERS.items():
                    if en in ("/event-costs/antalya/",):
                        continue  # not in the menu
                    self.assertNotIn('href="%s"' % en, header)
                self.assertIn('href="/de/mice-tuerkei/"', header)

    def test_footer_english_link_goes_to_the_original(self):
        for p in de.PAGES:
            with self.subTest(page=p["path"]):
                self.assertIn('<a href="%s" hreflang="en" lang="en">English</a>' % p["en"], read(p["path"]))

    def test_proposal_form_and_faq_schema(self):
        for p in de.PAGES:
            with self.subTest(page=p["path"]):
                html = read(p["path"])
                self.assertIn('action="/api/request-proposal"', html)
                self.assertIn('id="anfrage"', html)
                self.assertIn('href="#anfrage"', html)
                blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)]
                faq = next(b for b in blocks if b.get("@type") == "FAQPage")
                self.assertEqual(len(faq["mainEntity"]), len(p["faq"]))
                crumbs = next(b for b in blocks if b.get("@type") == "BreadcrumbList")
                self.assertEqual([i["name"] for i in crumbs["itemListElement"]], ["Startseite", "DMC Türkei", p["crumb"]])

    def test_hub_links_every_german_page(self):
        hub = read(de.HUB)
        for p in de.PAGES:
            self.assertIn('href="%s"' % p["path"], hub)

    def test_listed_in_sitemap(self):
        urls = seo_audit.sitemap_urls()
        for p in de.PAGES:
            self.assertIn(p["path"], urls)

    def test_audit_clean_for_german_pages(self):
        _, issues = seo_audit.audit()
        bad = [i for i in issues if i["page"].startswith("/de/") and i["severity"] != "notice"]
        self.assertEqual(bad, [])

    def test_transfer_prices_match_english_page(self):
        en = read("/antalya-airport-transfers-group-transport/")
        de_html = read("/de/antalya-flughafen-transfer/")
        for price in ("€70", "€90", "€160", "€240", "€320", "€260", "€380", "€330", "€480", "€450", "€650"):
            self.assertIn(price, en)
            self.assertIn(price, de_html)

    def test_rebuild_is_idempotent(self):
        files = [os.path.join(ROOT, p["path"].strip("/"), "index.html") for p in de.PAGES]
        files += [os.path.join(ROOT, p["en"].strip("/"), "index.html") for p in de.PAGES]
        files.append(de.HUB_FILE)
        def content(f):
            with open(f, encoding="utf-8") as handle:
                return handle.read()
        before = {f: content(f) for f in files}
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "de_pages_build.py")], check=True, capture_output=True)
        for f in files:
            with self.subTest(file=f):
                self.assertEqual(content(f), before[f])


if __name__ == "__main__":
    unittest.main()
