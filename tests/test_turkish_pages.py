"""Turkish (tr) pages built by tools/tr_pages_build.py.

Checks what makes a translated page work for search and for the visitor:
Turkish language and SEO fields, hreflang matching the shared registry in
tools/hreflang_clusters.py on every member, Turkish menu, the proposal form,
links from the /tr/dmc-turkiye/ hub, sitemap and llms listing, the cookie banner,
and that rebuilding changes nothing.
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
import tr_pages_build as tr  # noqa: E402
import seo_audit  # noqa: E402

SITE = "https://dmcturkeypartner.com"


def read(path):
    with open(os.path.join(ROOT, path.strip("/"), "index.html"), encoding="utf-8") as handle:
        return handle.read()


def alternates(html):
    return dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="https://dmcturkeypartner\.com([^"]+)">', html))


class TurkishPages(unittest.TestCase):
    def test_eleven_pages_with_turkish_seo_fields(self):
        self.assertEqual(len(tr.PAGES), 11)
        for p in tr.PAGES:
            with self.subTest(page=p["path"]):
                html = read(p["path"])
                self.assertIn('<html lang="tr">', html)
                self.assertIn('<link rel="canonical" href="%s%s">' % (SITE, p["path"]), html)
                title = re.search(r"<title>(.*?)</title>", html).group(1)
                self.assertLessEqual(len(title.replace("&amp;", "&")), 65)
                desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
                self.assertLessEqual(len(desc.replace("&amp;", "&")), 160)
                self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1)
                self.assertIn('content="tr_TR"', html)
                self.assertIn("<!-- site-identity:begin -->", html)
                self.assertNotIn("Request a Proposal<", html)  # chrome is Turkish

    def test_hreflang_matches_registry_on_every_member(self):
        for c in hc.CLUSTERS:
            expected = dict(c, **{"x-default": c["en"]})
            for path in c.values():
                with self.subTest(page=path):
                    self.assertEqual(alternates(read(path)), expected)

    def test_every_translated_page_links_its_translations(self):
        for c in hc.CLUSTERS:
            for lang, path in c.items():
                with self.subTest(page=path):
                    html = read(path)
                    block = html[html.index(hc.LB):html.index(hc.LE)]
                    self.assertLess(html.index(hc.LE), html.rindex("</main>"))
                    for other, target in c.items():
                        if other != lang:
                            self.assertIn('href="%s" hreflang="%s"' % (target, other), block)
                    self.assertNotIn('href="%s"' % path, block)

    def test_registry_is_in_sync(self):
        result = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "hreflang_clusters.py"), "--check"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_every_translated_page_is_in_the_registry(self):
        for p in tr.PAGES:
            if p.get("en"):
                with self.subTest(page=p["path"]):
                    self.assertEqual(hc.cluster_of(p["path"])["en"], p["en"])

    def test_turkish_menu_points_at_turkish_pages(self):
        for p in tr.PAGES:
            with self.subTest(page=p["path"]):
                header = read(p["path"]).split('<main id="main-content">')[0]
                for en in ("/mice-turkey/", "/incentive-travel-turkey/", "/corporate-events-turkey/",
                           "/destinations/antalya/", "/destinations/cappadocia/", "/destinations/istanbul/"):
                    self.assertNotIn('href="%s"' % en, header)
                self.assertIn('href="/tr/kongre-ve-toplanti-organizasyonu/"', header)
                self.assertNotIn("Fam Trip", header)

    def test_footer_links_back_to_english(self):
        for p in tr.PAGES:
            with self.subTest(page=p["path"]):
                self.assertIn('<a href="%s" hreflang="en" lang="en">English</a>' % (p.get("en") or "/"), read(p["path"]))

    def test_english_footer_links_to_turkish_hub(self):
        self.assertIn('<a href="/tr/dmc-turkiye/" hreflang="tr" lang="tr">Türkçe</a>', read("/dmc-turkey/"))

    def test_proposal_form_and_schema(self):
        for p in tr.PAGES:
            with self.subTest(page=p["path"]):
                html = read(p["path"])
                self.assertIn('action="/api/request-proposal"', html)
                self.assertIn('id="teklif"', html)
                self.assertIn('name="locale" value="tr"', html)
                blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)]
                faq = next(b for b in blocks if b.get("@type") == "FAQPage")
                self.assertEqual(len(faq["mainEntity"]), len(p["faq"]))
                crumbs = [i["name"] for i in next(b for b in blocks if b.get("@type") == "BreadcrumbList")["itemListElement"]]
                self.assertEqual(crumbs[:2], ["Ana Sayfa", "DMC Türkiye"])

    def test_hub_links_every_turkish_page(self):
        hub = read(tr.HUB)
        for p in tr.PAGES:
            if p["path"] != tr.HUB:
                self.assertIn('href="%s"' % p["path"], hub)

    def test_listed_in_sitemap_and_llms(self):
        urls = seo_audit.sitemap_urls()
        with open(os.path.join(ROOT, "llms.txt"), encoding="utf-8") as handle:
            llms = handle.read()
        for p in tr.PAGES:
            with self.subTest(page=p["path"]):
                self.assertIn(p["path"], urls)
                self.assertIn(SITE + p["path"], llms)

    def test_cookie_banner_has_turkish_and_polish_text(self):
        with open(os.path.join(ROOT, "assets", "js", "privacy.js"), encoding="utf-8") as handle:
            js = handle.read()
        self.assertIn("    tr: {", js)
        self.assertIn("    pl: {", js)

    def test_turkish_news_articles_listed_on_hub(self):
        hub = read(tr.HUB)
        self.assertIn("<!-- news-hub-tr:begin -->", hub)
        articles = sorted(os.listdir(os.path.join(ROOT, "tr", "analizler")))
        self.assertGreaterEqual(len(articles), 2)
        for slug in articles:
            with self.subTest(article=slug):
                path = "/tr/analizler/%s/" % slug
                self.assertIn('href="%s"' % path, hub)
                html = read(path)
                self.assertIn('<html lang="tr">', html)
                self.assertIn('hreflang="en"', html)
                self.assertNotIn("abgerufen", html)

    def test_audit_clean_for_turkish_pages(self):
        _, issues = seo_audit.audit()
        bad = [i for i in issues if i["page"].startswith("/tr/") and i["severity"] != "notice"]
        self.assertEqual(bad, [])

    def test_transfer_prices_match_english_page(self):
        en = read("/antalya-airport-transfers-group-transport/")
        tr_html = read("/tr/antalya-havalimani-transfer/")
        for price in ("€70", "€90", "€160", "€240", "€320"):
            self.assertIn(price, en)
            self.assertIn(price, tr_html)

    def test_rebuild_is_idempotent(self):
        files = [os.path.join(ROOT, p["path"].strip("/"), "index.html") for p in tr.PAGES]
        files += [os.path.join(ROOT, p["en"].strip("/"), "index.html") for p in tr.PAGES if p.get("en")]

        def content(f):
            with open(f, encoding="utf-8") as handle:
                return handle.read()
        before = {f: content(f) for f in files}
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "tr_pages_build.py")], check=True, capture_output=True)
        for f in files:
            with self.subTest(file=f):
                self.assertEqual(content(f), before[f])


if __name__ == "__main__":
    unittest.main()
