"""News hub (Tavily) articles built by tools/insights_build.py.

Guards the editorial rules the scheduled runs must follow: figures are
fact-locked to cited sources, sources come from allowed domains, site-owned
figures really are published on the site, translations are paired with
hreflang, and the output is listed on the hubs, the sitemap and llms.txt.
"""

import glob
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import insights_build as ib  # noqa: E402
import seo_audit  # noqa: E402

SITE = "https://dmcturkeypartner.com"


def read_page(path):
    with open(os.path.join(ROOT, path.strip("/"), "index.html"), encoding="utf-8") as handle:
        return handle.read()


def site_text():
    """Text of every page that is not a news-hub article (own figures must come from here)."""
    out = []
    for f in glob.glob(os.path.join(ROOT, "**", "index.html"), recursive=True):
        rel = os.path.relpath(f, ROOT)
        if rel.startswith(("insights/", "de/einblicke/", "pl/analizy/", "tr/analizler/", "tests", "tools", "node_modules")):
            continue
        with open(f, encoding="utf-8") as handle:
            out.append(handle.read())
    return "\n".join(out)


class InsightsHub(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.allowed, cls.blocked = ib.load_sources()
        cls.specs = ib.load_specs()

    def test_there_is_at_least_one_article(self):
        self.assertTrue(self.specs)

    def test_every_spec_passes_the_fact_lock(self):
        for s in self.specs:
            with self.subTest(spec=s["_file"]):
                self.assertEqual(ib.validate(s, self.allowed, self.blocked), [])

    def test_check_mode_succeeds(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "insights_build.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_fact_lock_rejects_bad_input(self):
        good = self.specs[0]
        bad = json.loads(json.dumps(good))
        bad["sections"][0].setdefault("paragraphs", []).append("Hotels sold 42 rooms.")
        self.assertTrue(any("unsourced digit" in p for p in ib.validate(bad, self.allowed, self.blocked)))
        bad = json.loads(json.dumps(good))
        bad["sources"][0]["url"] = "https://www.facebook.com/some/post"
        self.assertTrue(any("allowed domain" in p for p in ib.validate(bad, self.allowed, self.blocked)))
        bad = json.loads(json.dumps(good))
        bad["lede"] += " {{not_a_fact}}"
        self.assertTrue(any("unknown fact" in p for p in ib.validate(bad, self.allowed, self.blocked)))

    def test_own_figures_are_published_on_the_site(self):
        text = site_text().replace("&nbsp;", " ")
        for s in self.specs:
            for figure in s.get("own_figures", []):
                with self.subTest(spec=s["_file"], figure=figure):
                    self.assertIn(figure, text)

    def test_pages_show_fact_values_and_numbered_sources(self):
        for s in self.specs:
            with self.subTest(spec=s["_file"]):
                html = read_page(ib.path_of(s))
                self.assertIn('<html lang="%s">' % s["lang"], html)
                for i, src in enumerate(s["sources"]):
                    self.assertIn('id="source-%d"' % (i + 1), html)
                    self.assertIn(src["url"].replace("&", "&amp;"), html)
                for f in s["facts"].values():
                    self.assertIn(f["value"].replace("&", "&amp;"), html)
                blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)]
                article = next(b for b in blocks if b.get("@type") == "Article")
                self.assertEqual(article["datePublished"], s["published"])
                self.assertEqual(article["citation"], [x["url"] for x in s["sources"]])

    def test_translations_have_reciprocal_hreflang(self):
        keys = {}
        for s in self.specs:
            keys.setdefault(s["key"], []).append(s)
        for key, group in keys.items():
            if len(group) < 2:
                continue
            paths = {s["lang"]: ib.path_of(s) for s in group}
            for s in group:
                with self.subTest(page=paths[s["lang"]]):
                    html = read_page(paths[s["lang"]])
                    for lang, p in paths.items():
                        self.assertIn('hreflang="%s" href="%s%s"' % (lang, SITE, p), html)
                    if "en" in paths:
                        self.assertIn('hreflang="x-default" href="%s%s"' % (SITE, paths["en"]), html)

    def test_listed_on_hub_sitemap_and_llms(self):
        with open(os.path.join(ROOT, "llms.txt"), encoding="utf-8") as handle:
            llms = handle.read()
        urls = seo_audit.sitemap_urls()
        for s in self.specs:
            path = ib.path_of(s)
            with self.subTest(page=path):
                self.assertIn(path, urls)
                self.assertIn(SITE + path, llms)
                self.assertIn('href="%s"' % path, read_page(ib.LANGS[s["lang"]]["hub_file"].replace("index.html", "")))

    def test_audit_clean_for_articles(self):
        _, issues = seo_audit.audit()
        paths = {ib.path_of(s) for s in self.specs}
        bad = [i for i in issues if i["page"] in paths and i["severity"] != "notice"]
        self.assertEqual(bad, [])

    def test_sources_config_is_sane(self):
        with open(ib.SOURCES, encoding="utf-8") as handle:
            cfg = json.load(handle)
        allowed = [d for g in cfg["allowed"].values() for d in g]
        self.assertFalse(set(allowed) & set(cfg["blocked"]))
        self.assertIn("facebook.com", cfg["blocked"])
        self.assertTrue(all(t["queries"] for t in cfg["themes"]))

    def test_rebuild_is_idempotent(self):
        files = [os.path.join(ROOT, ib.path_of(s).strip("/"), "index.html") for s in self.specs]
        files += [os.path.join(ROOT, f) for f in ("llms.txt", "sitemap-insights.xml", "insights/index.html",
                                                   "de/dmc-tuerkei/index.html", "pl/dmc-turcja/index.html",
                                                   "tr/dmc-turkiye/index.html")]

        def content(f):
            with open(f, encoding="utf-8") as handle:
                return handle.read()
        before = {f: content(f) for f in files}
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "insights_build.py")], check=True, capture_output=True)
        for f in files:
            with self.subTest(file=f):
                self.assertEqual(content(f), before[f])


if __name__ == "__main__":
    unittest.main()
