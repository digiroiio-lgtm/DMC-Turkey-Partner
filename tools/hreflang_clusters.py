#!/usr/bin/env python3
"""One registry of translated pages, and the hreflang tags every member carries.

Usage: python3 tools/hreflang_clusters.py [--check]

Each cluster lists the same page in several languages. Every member gets the
full set (all languages + x-default = English) between <!-- hreflang:begin/end -->
markers right after its canonical tag; older unmarked alternate tags in the head
are removed. The language builders (market_pages_build, de_pages_build,
cs_pages_build, pl_pages_build, tr_pages_build) call tags() so a rebuild writes the same block,
and this script brings every member in line after any builder ran. News-hub
articles (tools/insights_build.py) pair their own translations and are not
listed here. Every member also gets a visible line linking to its translations
(<!-- lang-links:begin/end -->, last block in <main>). Idempotent.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://dmcturkeypartner.com"
HB, HE = "<!-- hreflang:begin -->", "<!-- hreflang:end -->"
LB, LE = "<!-- lang-links:begin -->", "<!-- lang-links:end -->"
NAMES = {"en": "English", "de": "Deutsch", "pl": "Polski", "tr": "Türkçe", "cs": "Čeština"}
INTRO = {"en": "This page in other languages:", "de": "Diese Seite in anderen Sprachen:",
         "pl": "Ta strona w innych językach:", "tr": "Bu sayfa diğer dillerde:", "cs": "Tato stránka v dalších jazycích:"}
ORDER = ("en", "de", "pl", "tr", "cs")

CLUSTERS = [
    {"en": "/dmc-turkey/", "de": "/de/dmc-tuerkei/", "pl": "/pl/dmc-turcja/", "tr": "/tr/dmc-turkiye/",
     "cs": "/cs/dmc-turecko/"},
    {"en": "/antalya-airport-transfers-group-transport/", "de": "/de/antalya-flughafen-transfer/",
     "pl": "/pl/transfer-lotnisko-antalya/", "tr": "/tr/antalya-havalimani-transfer/"},
    {"en": "/destinations/antalya/", "de": "/de/dmc-antalya/", "pl": "/pl/dmc-antalya/",
     "tr": "/tr/antalya-organizasyon-firmasi/"},
    {"en": "/mice-turkey/", "de": "/de/mice-tuerkei/", "pl": "/pl/mice-turcja/",
     "tr": "/tr/kongre-ve-toplanti-organizasyonu/"},
    {"en": "/incentive-travel-turkey/", "de": "/de/incentive-reisen-tuerkei/", "pl": "/pl/wyjazdy-motywacyjne-turcja/",
     "tr": "/tr/incentive-odul-gezisi/"},
    {"en": "/group-travel-turkey/", "de": "/de/gruppenreisen-tuerkei/", "pl": "/pl/wyjazdy-grupowe-turcja/"},
    {"en": "/corporate-events-turkey/", "de": "/de/firmenevents-tuerkei/", "pl": "/pl/eventy-firmowe-turcja/",
     "tr": "/tr/kurumsal-etkinlik-organizasyonu/"},
    {"en": "/destinations/belek/", "de": "/de/dmc-belek/"},
    {"en": "/white-label-dmc-turkey/", "de": "/de/white-label-dmc-tuerkei/", "pl": "/pl/white-label-dmc-turcja/"},
    {"en": "/event-costs/antalya/", "de": "/de/eventkosten-antalya/", "pl": "/pl/koszty-eventow-antalya/",
     "tr": "/tr/antalya-etkinlik-maliyetleri/"},
    {"en": "/destinations/cappadocia/", "de": "/de/dmc-kappadokien/", "pl": "/pl/dmc-kapadocja/",
     "tr": "/tr/kapadokya-kurumsal-gezi/"},
    {"en": "/destinations/bodrum/", "de": "/de/dmc-bodrum/", "pl": "/pl/dmc-bodrum/",
     "tr": "/tr/bodrum-kurumsal-etkinlik/"},
    {"en": "/destinations/istanbul/", "de": "/de/dmc-istanbul/", "tr": "/tr/istanbul-kongre-organizasyonu/"},
    {"en": "/services/event-production/", "de": "/de/eventproduktion-tuerkei/", "tr": "/tr/etkinlik-produksiyonu/"},
    {"en": "/guides/corporate-retreats-team-building-turkey/", "pl": "/pl/wyjazdy-integracyjne-turcja/"},
]


def cluster_of(path):
    for c in CLUSTERS:
        if path in c.values():
            return c
    return None


def tags(path):
    """The hreflang <link> lines (no markers) for a page; empty if it has no translations."""
    c = cluster_of(path)
    if not c:
        return ""
    lines = ['  <link rel="alternate" hreflang="%s" href="%s%s">' % (lang, SITE, c[lang]) for lang in ORDER if lang in c]
    lines.append('  <link rel="alternate" hreflang="x-default" href="%s%s">' % (SITE, c["en"]))
    return "\n".join(lines)


def block(path):
    t = tags(path)
    return "  %s\n%s\n  %s\n" % (HB, t, HE) if t else ""


def lang_links(path):
    """Visible links to the same page in the other languages, placed at the end of <main>."""
    c = cluster_of(path)
    if not c:
        return ""
    me = next(lang for lang, p in c.items() if p == path)
    links = " · ".join('<a href="%s" hreflang="%s" lang="%s">%s</a>' % (c[lang], lang, lang, NAMES[lang])
                       for lang in ORDER if lang in c and lang != me)
    return ('    %s\n    <aside class="page-section lang-links" aria-label="%s">\n      <p>%s %s</p>\n'
            '    </aside>\n    %s\n') % (LB, INTRO[me].rstrip(":"), INTRO[me], links, LE)


def apply(html, path):
    html = re.sub(r"[ \t]*" + re.escape(LB) + r".*?" + re.escape(LE) + r"\n", "", html, flags=re.S)
    main_end = html.rindex("  </main>")
    html = html[:main_end] + lang_links(path) + html[main_end:]
    head_end = html.index("</head>")
    head, rest = html[:head_end], html[head_end:]
    head = re.sub(r"[ \t]*" + re.escape(HB) + r".*?" + re.escape(HE) + r"\n", "", head, flags=re.S)
    head = re.sub(r'[ \t]*<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', "", head)
    m = re.search(r'[ \t]*<link rel="canonical"[^>]*>\n', head)
    head = head[: m.end()] + block(path) + head[m.end():]
    return head + rest


def file_of(path):
    return os.path.join(ROOT, path.strip("/"), "index.html")


def run(check=False):
    stale = []
    for c in CLUSTERS:
        for path in c.values():
            f = file_of(path)
            if not os.path.exists(f):
                raise SystemExit("missing page %s" % path)
            with open(f, encoding="utf-8") as handle:
                html = handle.read()
            new = apply(html, path)
            if new != html:
                stale.append(path)
                if not check:
                    with open(f, "w", encoding="utf-8") as handle:
                        handle.write(new)
    print("%d of %d pages %s" % (len(stale), sum(len(c) for c in CLUSTERS), "out of date" if check else "updated"))
    return stale


if __name__ == "__main__":
    sys.exit(1 if run("--check" in sys.argv) and "--check" in sys.argv else 0)
