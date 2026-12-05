"""Polish (pl) pages built by tools/pl_pages_build.py.

Checks what makes a translated page work for search and for the visitor:
Polish language and SEO fields, hreflang matching the shared registry in
tools/hreflang_clusters.py on every member, Polish menu, the proposal form,
links from the /pl/dmc-turcja/ hub, sitemap and llms listing, Polish news-hub
articles, and that rebuilding changes nothing.
"""

import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import hreflang_clusters as hc  # noqa: E402
import pl_pages_build as pl  # noqa: E402
import seo_audit  # noqa: E402

SITE = "https://dmcturkeypartner.com"


def read(path):
    with open(os.path.join(ROOT, path.strip("/"), "index.html"), encoding="utf-8") as handle:
        return handle.read()


def alternates(html):
    return dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="https://dmcturkeypartner\.com([^"]+)">', html))


class PolishPages(unittest.TestCase):
    def test_twelve_pages_with_polish_seo_fields(self):
        self.assertEqual(len(pl.PAGES), 12)
        for p in pl.PAGES:
            with self.subTest(page=p["path"]):
                html = read(p["path"])
                self.assertIn('<html lang="pl">', html)
                self.assertIn('<link rel="canonical" href="%s%s">' % (SITE, p["path"]), html)
                title = re.search(r"<title>(.*?)</title>", html).group(1)
                self.assertLessEqual(len(title.replace("&amp;", "&")), 65)
                desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
                self.assertLessEqual(len(desc.replace("&amp;", "&")), 160)
                self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1)
                self.assertIn('content="pl_PL"', html)
                self.assertIn("<!-- site-identity:begin -->", html)
                self.assertNotIn("Request a Proposal<", html)  # chrome is Polish

    def test_hreflang_matches_registry_on_every_member(self):
        for c in hc.CLUSTERS:
            expected = dict(c, **{"x-default": c["en"]})
            for path in c.values():
                with self.subTest(page=path):
                    self.assertEqual(alternates(read(path)), expected)

    def test_registry_is_in_sync(self):
        result = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "hreflang_clusters.py"), "--check"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_every_translated_page_is_in_the_registry(self):
        for p in pl.PAGES:
            if p.get("en"):
                with self.subTest(page=p["path"]):
                    self.assertEqual(hc.cluster_of(p["path"])["en"], p["en"])

    def test_polish_menu_points_at_polish_pages(self):
        for p in pl.PAGES:
            with self.subTest(page=p["path"]):
                header = read(p["path"]).split('<main id="main-content">')[0]
                for en in ("/mice-turkey/", "/incentive-travel-turkey/", "/corporate-events-turkey/",
                           "/destinations/antalya/", "/destinations/cappadocia/"):
                    self.assertNotIn('href="%s"' % en, header)
                self.assertIn('href="/pl/mice-turcja/"', header)
                self.assertNotIn("Fam Trip", header)

    def test_footer_links_back_to_english(self):
        for p in pl.PAGES:
            with self.subTest(page=p["path"]):
                self.assertIn('<a href="%s" hreflang="en" lang="en">English</a>' % (p.get("en") or "/"), read(p["path"]))

    def test_english_footer_links_to_polish_hub(self):
        self.assertIn('<a href="/pl/dmc-turcja/" hreflang="pl" lang="pl">Polski</a>', read("/dmc-turkey/"))

    def test_proposal_form_and_schema(self):
        for p in pl.PAGES:
            with self.subTest(page=p["path"]):
                html = read(p["path"])
                self.assertIn('action="/api/request-proposal"', html)
                self.assertIn('id="zapytanie"', html)
                self.assertIn('name="locale" value="pl"', html)
                blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)]
                faq = next(b for b in blocks if b.get("@type") == "FAQPage")
                self.assertEqual(len(faq["mainEntity"]), len(p["faq"]))
                crumbs = [i["name"] for i in next(b for b in blocks if b.get("@type") == "BreadcrumbList")["itemListElement"]]
                self.assertEqual(crumbs[:2], ["Strona główna", "DMC Turcja"])

    def test_hub_links_every_polish_page(self):
        hub = read(pl.HUB)
        for p in pl.PAGES:
            if p["path"] != pl.HUB:
                self.assertIn('href="%s"' % p["path"], hub)

    def test_listed_in_sitemap_and_llms(self):
        urls = seo_audit.sitemap_urls()
        with open(os.path.join(ROOT, "llms.txt"), encoding="utf-8") as handle:
            llms = handle.read()
        for p in pl.PAGES:
            with self.subTest(page=p["path"]):
                self.assertIn(p["path"], urls)
                self.assertIn(SITE + p["path"], llms)

    def test_polish_news_articles_listed_on_hub(self):
        hub = read(pl.HUB)
        self.assertIn("<!-- news-hub-pl:begin -->", hub)
        articles = sorted(os.listdir(os.path.join(ROOT, "pl", "analizy")))
        self.assertGreaterEqual(len(articles), 2)
        for slug in articles:
            with self.subTest(article=slug):
                path = "/pl/analizy/%s/" % slug
                self.assertIn('href="%s"' % path, hub)
                html = read(path)
                self.assertIn('<html lang="pl">', html)
                self.assertIn('hreflang="en"', html)

    def test_audit_clean_for_polish_pages(self):
        _, issues = seo_audit.audit()
        bad = [i for i in issues if i["page"].startswith("/pl/") and i["severity"] != "notice"]
        self.assertEqual(bad, [])

    def test_transfer_prices_match_english_page(self):
        en = read("/antalya-airport-transfers-group-transport/")
        pl_html = read("/pl/transfer-lotnisko-antalya/")
        for price in ("€70", "€90", "€160", "€240", "€320"):
            self.assertIn(price, en)
            self.assertIn(price, pl_html)

    def test_rebuild_is_idempotent(self):
        files = [os.path.join(ROOT, p["path"].strip("/"), "index.html") for p in pl.PAGES]
        files += [os.path.join(ROOT, p["en"].strip("/"), "index.html") for p in pl.PAGES if p.get("en")]

        def content(f):
            with open(f, encoding="utf-8") as handle:
                return handle.read()
        before = {f: content(f) for f in files}
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "pl_pages_build.py")], check=True, capture_output=True)
        for f in files:
            with self.subTest(file=f):
                self.assertEqual(content(f), before[f])


if __name__ == "__main__":
    unittest.main()
