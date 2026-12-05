#!/usr/bin/env python3
"""Site-wide on-page and technical SEO audit for the static HTML.

Checks every page against the rules that Semrush Site Audit and Google
Search Console report on, so problems are caught before deploy:

  titles / meta descriptions  length, missing, duplicated
  headings                    exactly one H1, H1 not duplicated, H2 present
  canonical / robots / lang   present, self-referencing, html lang set
  hreflang                    reciprocal, self-referencing, x-default
  breadcrumbs                 visible trail and BreadcrumbList agree
  structured data             every JSON-LD block parses
  internal links              no broken links, no links to redirected URLs,
                              no orphan pages, every page in a sitemap
  images                      alt text, width/height

Usage:
  python3 tools/seo_audit.py            human-readable report
  python3 tools/seo_audit.py --json     machine-readable (used by the tests)
"""

import glob
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://dmcturkeypartner.com"

TITLE_MAX = 65        # Semrush flags > 70; keep margin for the brand suffix
TITLE_MIN = 25
DESC_MIN = 70
DESC_MAX = 160        # Semrush "too long" threshold is ~160 characters


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.title = ""
        self.desc = None
        self.canonical = None
        self.robots = ""
        self.alternates = []
        self.headings = []
        self.links = []
        self.images = []
        self.jsonld = []
        self.breadcrumb = []
        self._stack = []
        self._buf = None
        self._in_title = False
        self._in_jsonld = False
        self._jsonbuf = ""
        self._in_bc = 0
        self._bc_item = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta" and a.get("name") == "description":
            self.desc = a.get("content", "")
        elif tag == "meta" and a.get("name") == "robots":
            self.robots = a.get("content", "")
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href")
        elif tag == "link" and a.get("rel") == "alternate" and a.get("hreflang"):
            self.alternates.append((a["hreflang"], a.get("href")))
        elif tag in ("h1", "h2", "h3"):
            self._buf = [tag, ""]
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
            if self._in_bc:
                self._bc_item = ""
        elif tag == "img":
            self.images.append(a)
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_jsonld = True
            self._jsonbuf = ""
        elif tag == "nav" and "breadcrumbs" in (a.get("class") or ""):
            self._in_bc = 1
        elif tag == "li" and self._in_bc:
            self._bc_item = ""

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif self._buf and tag == self._buf[0]:
            self.headings.append((tag, re.sub(r"\s+", " ", self._buf[1]).strip()))
            self._buf = None
        elif tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            self.jsonld.append(self._jsonbuf)
        elif tag == "li" and self._in_bc and self._bc_item is not None:
            self.breadcrumb.append(re.sub(r"\s+", " ", self._bc_item).strip())
            self._bc_item = None
        elif tag == "nav" and self._in_bc:
            self._in_bc = 0

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._buf:
            self._buf[1] += data
        if self._in_jsonld:
            self._jsonbuf += data
        if self._in_bc and self._bc_item is not None:
            self._bc_item += data


def url_for(rel):
    rel = rel.replace(os.sep, "/")
    return "/" + rel[: -len("index.html")] if rel.endswith("index.html") else "/" + rel


def load_pages():
    pages = {}
    for path in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
        rel = os.path.relpath(path, ROOT)
        if rel.startswith(("node_modules", ".git", "tests", "tools", "api")) or rel == "404.html":
            continue
        p = Page()
        with open(path, encoding="utf-8") as handle:
            p.feed(handle.read())
        pages[url_for(rel)] = p
    return pages


def redirect_sources():
    with open(os.path.join(ROOT, "vercel.json"), encoding="utf-8") as handle:
        data = json.load(handle)
    exact, prefixes = set(), []
    for r in data.get("redirects", []):
        src = r["source"]
        if r["destination"].rstrip("/") == src.rstrip("/"):
            continue  # trailing-slash normaliser, not a moved page
        if ":path*" in src:
            prefixes.append(src.split(":path*")[0])
        elif ":" not in src:
            exact.add(src.rstrip("/") or "/")
    return exact, prefixes


def sitemap_urls():
    urls = set()
    for f in glob.glob(os.path.join(ROOT, "sitemap-*.xml")):
        with open(f, encoding="utf-8") as handle:
            urls |= set(re.findall(r"<loc>https://dmcturkeypartner\.com([^<]*)</loc>", handle.read()))
    return urls


def breadcrumb_names(blocks):
    """Item names of the first BreadcrumbList found in the JSON-LD blocks."""
    def walk(node):
        if isinstance(node, dict):
            if node.get("@type") == "BreadcrumbList":
                items = sorted(node.get("itemListElement", []), key=lambda i: i.get("position", 0))
                return [i.get("name") or (i.get("item") or {}).get("name", "") for i in items]
            for v in node.values():
                r = walk(v)
                if r:
                    return r
        elif isinstance(node, list):
            for v in node:
                r = walk(v)
                if r:
                    return r
        return None
    for b in blocks:
        try:
            r = walk(json.loads(b))
        except ValueError:
            continue
        if r:
            return r
    return []


def indexable(p):
    return "noindex" not in p.robots


def audit():
    pages = load_pages()
    exact, prefixes = redirect_sources()
    in_sitemap = sitemap_urls()
    issues = []  # (severity, page, check, detail)

    def add(sev, url, check, detail=""):
        issues.append({"severity": sev, "page": url, "check": check, "detail": detail})

    titles, descs, h1s = {}, {}, {}
    inbound = {u: 0 for u in pages}

    for url, p in sorted(pages.items()):
        if not indexable(p):
            continue
        t = p.title.strip()
        titles.setdefault(t, []).append(url)
        if not t:
            add("error", url, "title-missing")
        elif len(t) > TITLE_MAX:
            add("warning", url, "title-too-long", f"{len(t)} chars: {t}")
        elif len(t) < TITLE_MIN:
            add("warning", url, "title-too-short", f"{len(t)} chars: {t}")

        d = (p.desc or "").strip()
        descs.setdefault(d, []).append(url)
        if not d:
            add("error", url, "description-missing")
        elif len(d) > DESC_MAX:
            add("warning", url, "description-too-long", f"{len(d)} chars")
        elif len(d) < DESC_MIN:
            add("warning", url, "description-too-short", f"{len(d)} chars")

        h1 = [h for tag, h in p.headings if tag == "h1"]
        if len(h1) != 1:
            add("error", url, "h1-count", f"{len(h1)} H1s")
        for h in h1:
            h1s.setdefault(h.lower(), []).append(url)
            if h.strip().lower() == t.lower():
                add("notice", url, "h1-equals-title", h)
        if not any(tag == "h2" for tag, _ in p.headings):
            add("warning", url, "h2-missing")

        if not p.lang:
            add("error", url, "html-lang-missing")
        if p.canonical != SITE + url:
            add("error", url, "canonical-not-self", str(p.canonical))
        if url not in in_sitemap:
            add("error", url, "not-in-sitemap")

        for block in p.jsonld:
            try:
                json.loads(block)
            except ValueError as e:
                add("error", url, "jsonld-invalid", str(e)[:80])

        if url != "/":
            if not p.breadcrumb:
                add("warning", url, "breadcrumb-missing")
            if not any('"BreadcrumbList"' in b for b in p.jsonld):
                add("warning", url, "breadcrumb-schema-missing")
            else:
                names = breadcrumb_names(p.jsonld)
                if p.breadcrumb and names and [n.lower() for n in names[-len(p.breadcrumb):]] != [n.lower() for n in p.breadcrumb]:
                    add("notice", url, "breadcrumb-schema-mismatch",
                        f"visible {p.breadcrumb} vs schema {names}")

        langs = [l for l, _ in p.alternates]
        if p.alternates:
            if SITE + url not in [h for _, h in p.alternates]:
                add("error", url, "hreflang-no-self")
            if "x-default" not in langs:
                add("error", url, "hreflang-no-x-default")
            for l, h in p.alternates:
                tu = urlparse(h).path
                if l != "x-default" and tu in pages and SITE + url not in [hh for _, hh in pages[tu].alternates]:
                    add("error", url, "hreflang-not-reciprocal", h)

        for img in p.images:
            if img.get("alt") is None:
                add("warning", url, "img-alt-missing", img.get("src", ""))
            if not (img.get("width") and img.get("height")):
                add("notice", url, "img-size-missing", img.get("src", ""))

    for url, p in pages.items():
        for href in set(p.links):
            if not href.startswith("/") or href.startswith("//"):
                continue
            path = urlparse(href).path
            if path.startswith(("/assets/", "/api/")) or re.search(r"\.(xml|txt|pdf|png|jpe?g|svg|webp|ico|webmanifest)$", path):
                continue
            key = path.rstrip("/") or "/"
            if key in exact or any(path.startswith(pf) for pf in prefixes):
                add("warning", url, "link-to-redirect", href)
                continue
            target = path if path.endswith("/") else path + "/"
            if target in pages:
                if target != url:
                    inbound[target] += 1
            elif not os.path.exists(os.path.join(ROOT, path.lstrip("/"))):
                add("error", url, "broken-internal-link", href)

    for url, n in inbound.items():
        if n == 0 and url != "/" and indexable(pages[url]):
            add("warning", url, "orphan-page")

    for t, urls in titles.items():
        if t and len(urls) > 1:
            for u in urls:
                add("error", u, "title-duplicate", t)
    for d, urls in descs.items():
        if d and len(urls) > 1:
            for u in urls:
                add("error", u, "description-duplicate", ", ".join(urls))
    for h, urls in h1s.items():
        if len(urls) > 1:
            for u in urls:
                add("warning", u, "h1-duplicate", h)

    return pages, issues


def main():
    pages, issues = audit()
    if "--json" in sys.argv:
        json.dump(issues, sys.stdout, indent=1, ensure_ascii=False)
        return
    from collections import Counter
    print(f"{len(pages)} pages, {sum(indexable(p) for p in pages.values())} indexable")
    for (sev, check), n in sorted(Counter((i['severity'], i['check']) for i in issues).items()):
        print(f"  {sev:8} {check:28} {n}")
    if "-v" in sys.argv:
        for i in issues:
            print(f"{i['severity']:8} {i['check']:26} {i['page']}  {i['detail']}")


if __name__ == "__main__":
    main()
