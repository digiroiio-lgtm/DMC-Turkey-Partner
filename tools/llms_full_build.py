#!/usr/bin/env python3
"""Rebuild llms-full.txt from the live HTML.

llms-full.txt gives AI answer engines (ChatGPT, Claude, Perplexity, Gemini)
the site's full text in one plain file. It used to be patched by hand and
drifted from the pages (it still described COP31 as upcoming after the event).
This regenerates it from every English page listed in the sitemaps, in
sitemap order, so it always matches what is published.

Per page:  "## <title>", "URL: <url>", then the <main> content with headings
as markdown (#..####), list items as "- ", table rows space-separated.
Navigation, footer, forms, scripts and the "Related Services"/"Planning
Guides" link blocks are left out.

Usage: python3 tools/llms_full_build.py
"""

import glob
import html
import os
import re
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://dmcturkeypartner.com"
SITEMAP_ORDER = ["pages", "services", "destinations", "insights", "event-costs",
                 "offers", "selected-works", "events"]

INTRO = """# DMC Turkey Partner — full content

> DmcTurkeyPartner.com is a Turkey-based destination management company (DMC) and local execution partner for international agencies, MICE planners, incentive houses and group travel buyers. Services cover hotel sourcing, venue sourcing, transportation & logistics, event production, ground handling, incentive programs, meetings & conferences and white-label DMC support, across Istanbul, Antalya, Belek, Bodrum and Cappadocia.

Short index: https://dmcturkeypartner.com/llms.txt
"""

SKIP_TAGS = {"script", "style", "nav", "form", "dialog", "svg", "noscript", "button", "template"}
SKIP_SECTIONS = ("related-services", "related-guides")
BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "tr", "div", "section", "article", "ul", "ol", "table", "dd", "dt", "figcaption", "blockquote"}


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines, self.cur, self.skip, self.prefix = [], "", 0, ""
        self._stack = []

    def flush(self):
        t = re.sub(r"\s+", " ", self.cur).strip()
        t = re.sub(r" ([,.;:!?)])", r"\1", t).replace("( ", "(")
        if t:
            self.lines.append(self.prefix + t)
        self.cur, self.prefix = "", ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hidden = tag in SKIP_TAGS or "hidden" in a or a.get("aria-hidden") == "true" \
            or any(s in (a.get("class") or "") for s in SKIP_SECTIONS)
        if tag in ("br", "img", "hr", "input", "meta", "link", "source", "use", "path", "wbr"):
            return
        self._stack.append((tag, hidden))
        if hidden:
            self.skip += 1
            return
        if self.skip:
            return
        if tag in BLOCK:
            self.flush()
            if tag in ("h1", "h2", "h3", "h4"):
                self.prefix = "#" * (int(tag[1]) + 0) + " " if tag != "h1" else "## "
                if tag == "h2":
                    self.prefix = "### "
                elif tag in ("h3", "h4"):
                    self.prefix = "#### "
            elif tag == "li":
                self.prefix = "- "
        elif tag in ("td", "th", "span", "strong", "a", "em", "small", "b"):
            if self.cur and not self.cur.endswith(" "):
                self.cur += " "

    def handle_endtag(self, tag):
        while self._stack:
            t, hidden = self._stack.pop()
            if hidden:
                self.skip -= 1
            if t == tag:
                break
        if not self.skip and tag in BLOCK:
            self.flush()

    def handle_data(self, data):
        if not self.skip:
            self.cur += data


def page_text(path):
    raw = open(path, encoding="utf-8").read()
    title = html.unescape(re.search(r"<title>(.*?)</title>", raw, re.S).group(1)).strip()
    m = re.search(r"<main\b[^>]*>(.*?)</main>", raw, re.S)
    body = m.group(1) if m else ""
    body = re.sub(r'<nav class="breadcrumbs".*?</nav>', "", body, flags=re.S)
    p = Text()
    p.feed(body)
    p.flush()
    lines = []
    for line in p.lines:
        if lines and line == lines[-1]:
            continue
        lines.append(line)
    return title, "\n".join(lines)


def urls():
    out = []
    for name in SITEMAP_ORDER:
        f = os.path.join(ROOT, "sitemap-%s.xml" % name)
        if os.path.exists(f):
            out += re.findall(r"<loc>%s(/[^<]*)</loc>" % re.escape(SITE), open(f, encoding="utf-8").read())
    for f in sorted(glob.glob(os.path.join(ROOT, "sitemap-*.xml"))):
        for u in re.findall(r"<loc>%s(/[^<]*)</loc>" % re.escape(SITE), open(f, encoding="utf-8").read()):
            if u not in out:
                out.append(u)
    return out


def main():
    blocks = [INTRO]
    for u in urls():
        path = os.path.join(ROOT, u.lstrip("/"), "index.html")
        if not os.path.exists(path):
            continue
        raw = open(path, encoding="utf-8").read(400)
        if not re.search(r'<html lang="en', raw):
            continue
        title, text = page_text(path)
        blocks.append("## %s\nURL: %s%s\n\n%s\n" % (title, SITE, u, text))
    out = "\n---\n\n".join(blocks)
    with open(os.path.join(ROOT, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write(out)
    print("llms-full.txt: %d pages, %d KB" % (len(blocks) - 1, len(out.encode()) // 1024))


if __name__ == "__main__":
    main()
