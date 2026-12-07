#!/usr/bin/env python3
"""Sector filter on /selected-works/ (Sprint 3, December 2026).

Adds data-sector="<slug>" to every project card and a second filter row
("By sector") under the category row. Buttons use data-works-filter values
"sector:<slug>", which assets/js/main.js matches against data-sector. Sector
buttons for the four sectors with a page also link to it in the row below.
Sector of each project: tools/industry_data.py. Idempotent.

Usage: python3 tools/works_sector_filter.py
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import industry_data as data  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "selected-works", "index.html")
BEGIN, END = "<!-- works-sector-filter:begin -->", "<!-- works-sector-filter:end -->"


def row():
    used = [k for k in data.SECTOR_LABELS if k in data.PROJECT_SECTOR.values()]
    buttons = "".join(
        '\n        <button type="button" class="works-filters__btn" data-works-filter="sector:%s" aria-pressed="false">%s</button>'
        % (k, data.SECTOR_LABELS[k].replace("&", "&amp;")) for k in used)
    pages = " · ".join('<a href="/%s/%s/">%s</a>' % (data.HUB, p["slug"], p["nav"]) for p in data.PAGES.values())
    return ('      %s\n      <div class="works-filters works-filters--sector" role="group" aria-label="Filter Selected Works by sector">'
            '\n        <span class="works-filters__label">By sector:</span>%s\n      </div>\n'
            '      <p class="section-more">Sector pages: %s · <a href="/%s/">All industries</a></p>\n      %s\n'
            % (BEGIN, buttons, pages, data.HUB, END))


PAGE_BEGIN, PAGE_END = "<!-- work-sector:begin -->", "<!-- work-sector:end -->"


def project_links():
    """One line on each project page in a sector that has its own page."""
    changed = 0
    for slug, sector in data.PROJECT_SECTOR.items():
        path = os.path.join(ROOT, "selected-works", slug, "index.html")
        with open(path, encoding="utf-8") as handle:
            original = handle.read()
        text = re.sub(r"[ \t]*" + re.escape(PAGE_BEGIN) + r".*?" + re.escape(PAGE_END) + r"\n", "", original, flags=re.S)
        if sector in data.PAGES:
            spec = data.PAGES[sector]
            line = ('    %s\n    <section class="page-section">\n      <p class="section-more">Industry: '
                    '<a href="/%s/%s/">%s events in Turkey</a> · <a href="/%s/">All industries</a></p>\n'
                    "    </section>\n    %s\n" % (PAGE_BEGIN, data.HUB, spec["slug"], spec["nav"], data.HUB, PAGE_END))
            anchor = "    <!-- work-enrich:begin -->"
            if anchor not in text:
                raise SystemExit("no work-enrich block on %s" % slug)
            text = text.replace(anchor, line + anchor, 1)
        if text != original:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            changed += 1
    return changed


def main():
    with open(PATH, encoding="utf-8") as handle:
        original = handle.read()
    text = re.sub(r"[ \t]*" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n", "", original, flags=re.S)

    def tag(m):
        card = re.sub(r'\s*data-sector="[^"]*"', "", m.group(0))
        sector = data.PROJECT_SECTOR.get(m.group(1))
        if not sector:
            raise SystemExit("no sector for /selected-works/%s/ (tools/industry_data.py)" % m.group(1))
        return card.replace(" data-works-card", ' data-works-card data-sector="%s"' % sector, 1)
    text = re.sub(r'<a class="work-card[^"]*" href="/selected-works/([^/]+)/"[^>]*>', tag, text)
    anchor = '      <p class="reviewed-note" data-works-empty hidden>'
    if anchor not in text:
        raise SystemExit("filter anchor not found")
    text = text.replace(anchor, row() + anchor, 1)
    if text != original:
        with open(PATH, "w", encoding="utf-8") as handle:
            handle.write(text)
    print("sector filter: %d cards tagged; %d project pages linked to their industry page"
          % (len(re.findall(r"data-sector=", text)), project_links()))


if __name__ == "__main__":
    main()
