"""Internal SEO regression tests (no browser).

Guards the December 2026 English SEO pass: the COP31 retirement, on-page
metadata limits, headings, breadcrumbs, hreflang, internal links, sitemaps,
keyword ownership and the AI-engine text files. Each test reads the static
files, so the suite runs in seconds.
"""

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import cop31_retire  # noqa: E402
import related_services  # noqa: E402
import seo_audit  # noqa: E402

# Deliberate exceptions, each with a reason.
ALLOWED = {
    # Fam trip title is fixed by the campaign and asserted in test_fam_trip.py.
    ("title-too-long", "/agency-fam-trip-2027/"),
}


class SeoAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages, cls.issues = seo_audit.audit()

    def problems(self, *checks):
        return [i for i in self.issues
                if i["check"] in checks and (i["check"], i["page"]) not in ALLOWED]

    def test_no_audit_errors(self):
        errors = [i for i in self.issues if i["severity"] == "error"]
        self.assertEqual(errors, [])

    def test_no_audit_warnings(self):
        warnings = [i for i in self.issues
                    if i["severity"] == "warning" and (i["check"], i["page"]) not in ALLOWED]
        self.assertEqual(warnings, [])

    def test_titles_and_descriptions_within_serp_limits(self):
        self.assertEqual(self.problems("title-too-long", "title-too-short", "title-missing",
                                       "description-too-long", "description-too-short",
                                       "description-missing", "title-duplicate",
                                       "description-duplicate"), [])

    def test_exactly_one_unique_h1_per_page(self):
        self.assertEqual(self.problems("h1-count", "h1-duplicate"), [])
        self.assertGreater(len(self.pages), 90)

    def test_breadcrumb_trail_and_schema_agree(self):
        self.assertEqual(self.problems("breadcrumb-missing", "breadcrumb-schema-missing",
                                       "breadcrumb-schema-mismatch"), [])

    def test_internal_links_are_direct_and_live(self):
        self.assertEqual(self.problems("broken-internal-link", "link-to-redirect", "orphan-page"), [])

    def test_hreflang_cluster_is_reciprocal(self):
        self.assertEqual(self.problems("hreflang-no-self", "hreflang-no-x-default",
                                       "hreflang-not-reciprocal"), [])
        cluster = {"/dmc-turkey/": "en", "/de/dmc-tuerkei/": "de", "/pl/dmc-turcja/": "pl", "/tr/dmc-turkiye/": "tr",
                   "/cs/dmc-turecko/": "cs"}
        for url, lang in cluster.items():
            alts = dict(self.pages[url].alternates)
            self.assertEqual(self.pages[url].lang, lang, url)
            self.assertEqual(set(alts), {"en", "de", "pl", "tr", "cs", "x-default"}, url)
            self.assertEqual(alts["x-default"], seo_audit.SITE + "/dmc-turkey/", url)

    def test_footer_titles_are_not_headings(self):
        for url in ("/", "/dmc-turkey/", "/services/"):
            h2 = [h for tag, h in self.pages[url].headings if tag == "h2"]
            for label in ("Solutions & Services", "Company", "Planning Guides", "Antalya Event Services"):
                if label == "Planning Guides" and url != "/":
                    continue
                self.assertNotIn(label, h2, url)


class Cop31RetiredTests(unittest.TestCase):
    def test_pages_are_gone(self):
        for old, _ in cop31_retire.REDIRECTS:
            self.assertFalse((ROOT / old.strip("/") / "index.html").exists(), old)
        self.assertFalse((ROOT / "sitemap-cop31.xml").exists())

    def test_every_retired_url_301s_to_a_live_page_without_chains(self):
        rules = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))["redirects"]
        sources = {r["source"] for r in rules}
        by_source = {r["source"]: r for r in rules}
        for old, new in cop31_retire.REDIRECTS:
            for src in (old.rstrip("/"), old + ":path*"):
                self.assertIn(src, sources)
                self.assertEqual(by_source[src]["destination"], new)
                self.assertEqual(by_source[src]["statusCode"], 301)
            self.assertTrue((ROOT / new.strip("/") / "index.html").exists(), new)
        moved = {r["source"].rstrip("/") for r in rules
                 if ":" not in r["source"] and r["destination"].rstrip("/") != r["source"].rstrip("/")}
        for r in rules:
            dest = r["destination"].rstrip("/")
            if dest.startswith("/") and dest != r["source"].rstrip("/"):
                self.assertNotIn(dest, moved, "redirect chain: %s -> %s" % (r["source"], r["destination"]))
        netlify = (ROOT / "_redirects").read_text(encoding="utf-8")
        for old, new in cop31_retire.REDIRECTS:
            self.assertIn("%s %s 301!" % (old.rstrip("/"), new), netlify)

    def test_no_page_links_to_or_promotes_cop31(self):
        for path in ROOT.rglob("*.html"):
            if ".git" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r'href="/cop31', str(path))
            self.assertNotIn("nav-cop31", text, str(path))
            self.assertNotIn("COP31 2026 Archive", text, str(path))
            self.assertNotIn("COP31 Antalya 2026 Guide", text, str(path))

    def test_retirement_script_is_idempotent(self):
        before = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertEqual(cop31_retire.patch_html(before), before)

    def test_sitemaps_and_ai_files_have_no_cop31_urls(self):
        for f in list(ROOT.glob("sitemap*.xml")) + [ROOT / "robots.txt", ROOT / "llms.txt", ROOT / "llms-full.txt"]:
            self.assertNotRegex(f.read_text(encoding="utf-8"), r"dmcturkeypartner\.com/(cop31|insights/cop31)", f.name)


class SiteToolsTests(unittest.TestCase):
    def run_tool(self, *args):
        return subprocess.run([sys.executable] + list(args), cwd=ROOT, capture_output=True, text=True)

    def test_sitemaps_cover_every_indexable_page(self):
        r = self.run_tool("tools/sitemaps.py", "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_one_page_per_primary_keyword(self):
        r = self.run_tool("tools/keyword_map.py")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_every_indexable_page_loads_consent_and_ga4(self):
        """Pages written by a builder must still carry the site-identity block (tools/site_seo.py):
        without it there is no cookie banner, no GA4 and no Organization graph (Industries pages, Dec 2026)."""
        missing = []
        for path in ROOT.rglob("index.html"):
            if ".git" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            if re.search(r'name="robots" content="noindex', text):
                continue
            block = re.search(r"<!-- site-identity:begin -->(.*?)<!-- site-identity:end -->", text, re.S)
            if not block or 'src="/assets/js/privacy.js"' not in block.group(1) or 'data-ga4="G-' not in block.group(1):
                missing.append(str(path.relative_to(ROOT)))
        self.assertEqual(missing, [])

    def test_related_services_blocks_are_current(self):
        for rel in related_services.TARGETS:
            text = (ROOT / rel / "index.html").read_text(encoding="utf-8")
            self.assertEqual(related_services.place(text, rel), text, rel)

    def test_money_pages_get_contextual_links(self):
        """Pages owning the main commercial keywords need in-content links."""
        counts = {}
        for path in ROOT.rglob("index.html"):
            if ".git" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            main = re.search(r"<main\b.*?</main>", text, re.S)
            me = "/" + str(path.parent.relative_to(ROOT)).replace(os.sep, "/") + "/"
            for href in set(re.findall(r'href="(/[^"#?]*)', main.group(0) if main else "")):
                if href != me:
                    counts[href] = counts.get(href, 0) + 1
        for url in ("/dmc-turkey/", "/white-label-dmc-turkey/", "/dmc-turkey-uk-agencies/",
                    "/antalya-airport-transfers-group-transport/", "/exhibition-stands-antalya/",
                    "/event-staff-antalya/", "/destinations/antalya/", "/mice-turkey/"):
            self.assertGreaterEqual(counts.get(url, 0), 10, url)

    def test_llms_full_matches_the_pages(self):
        before = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
        r = self.run_tool("tools/llms_full_build.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((ROOT / "llms-full.txt").read_text(encoding="utf-8"), before,
                         "llms-full.txt is stale: run python3 tools/llms_full_build.py")

    def test_custom_404_page(self):
        text = (ROOT / "404.html").read_text(encoding="utf-8")
        self.assertIn('content="noindex, follow"', text)
        self.assertIn("<h1>Page Not Found</h1>", text)
        self.assertIn('href="/destinations/antalya/"', text)


if __name__ == "__main__":
    unittest.main()
