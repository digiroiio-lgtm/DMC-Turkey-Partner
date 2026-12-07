#!/usr/bin/env python3
"""Build the Sprint 4 planning guides (December 2026).

  /guides/corporate-retreats-team-building-turkey/  (English peer of /pl/wyjazdy-integracyjne-turcja/)
  /guides/antalya-conference-venues/

Copy and figures: tools/guides_data.py. Shared page chrome and helpers:
tools/industry_pages_build.py. Full builder: re-running reproduces the pages.

Usage: python3 tools/guides_build.py
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import guides_data as data  # noqa: E402
from cop31_common import SITE, esc  # noqa: E402
from cop31_render import ROOT  # noqa: E402
from industry_pages_build import assemble, closing, crumbs_html, head, hero_actions, plain  # noqa: E402



def schema(spec, url, crumbs):
    blocks = [
        {"@context": "https://schema.org", "@type": "Article", "headline": plain(spec["h1"]), "url": url,
         "description": plain(spec["description"]), "inLanguage": "en", "datePublished": data.UPDATED_ISO,
         "dateModified": data.UPDATED_ISO, "author": {"@id": SITE + "/#organization"},
         "publisher": {"@id": SITE + "/#organization"}, "isPartOf": {"@id": SITE + "/#website"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": plain(n), "item": SITE + p}
                             for i, (n, p) in enumerate(crumbs)]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
            for q, a in spec["faq"]]},
    ]
    return "\n".join('  <script type="application/ld+json">\n  %s\n  </script>'
                     % json.dumps(b, ensure_ascii=False, separators=(",", ":")) for b in blocks)


def updated():
    return ('      <p class="reviewed-note">Last updated: <time datetime="%s">%s</time></p>'
            % (data.UPDATED_ISO, data.UPDATED_LABEL))


def faq_section(faq):
    items = "".join('<div class="faq-item"><h3>%s</h3><p>%s</p></div>' % (esc(q), esc(a)) for q, a in faq)
    return ('    <section class="page-section" id="faq">\n      <h2>Frequently Asked Questions</h2>\n'
            '      <div class="faq-list">%s</div>\n    </section>' % items)


def related(links):
    return ('    <section class="page-section">\n      <h2>Related Pages</h2>\n      <div class="cluster-links">%s</div>\n'
            "    </section>" % "".join('<a href="%s">%s</a>' % pair for pair in links))


def table(caption, headers, rows):
    head_row = "".join('<th scope="col">%s</th>' % h for h in headers)
    body = "".join("<tr><th scope=\"row\">%s</th>%s</tr>" % (r[0], "".join("<td>%s</td>" % c for c in r[1:])) for r in rows)
    return ('<div class="table-scroll"><table class="data-table"><caption>%s</caption><thead><tr>%s</tr></thead>'
            "<tbody>%s</tbody></table></div>" % (caption, head_row, body))


def keep_hreflang(rel, html):
    """Add the hreflang block tools/hreflang_clusters.py would write, so rebuilds stay in sync."""
    import hreflang_clusters
    return hreflang_clusters.apply(html, "/%s/" % rel)


def page(spec, body_sections):
    rel = "guides/" + spec["slug"]
    url = "%s/%s/" % (SITE, rel)
    crumbs = [("Home", "/"), ("Guides", "/guides/"), (spec["crumb"], "/%s/" % rel)]
    body = "\n".join([
        '    <section class="page-section">',
        crumbs_html(crumbs),
        "      <h1>%s</h1>" % spec["h1"],
        '      <p class="page-section__lede">%s</p>' % spec["answer"],
        hero_actions(),
        updated(),
        "    </section>",
    ] + body_sections + [faq_section(spec["faq"]), related(spec["related"]),
                         closing("Planning a Programme in Turkey?")])
    html = assemble(head(spec["title"], spec["description"], url, schema(spec, url, crumbs)), body)
    return rel, keep_hreflang(rel, html)


def retreats():
    s = data.RETREATS
    return page(s, [
        '    <section class="page-section" id="where">\n      <h2>Where to Hold a Corporate Retreat in Turkey</h2>\n'
        '      <div class="card-grid">%s</div>\n    </section>' % "".join(
            '<article class="card"><h3><a href="%s">%s</a></h3><p>%s</p></article>' % (u, n, t) for n, t, u in s["destinations"]),
        '    <section class="page-section" id="formats">\n      <h2>Retreat and Team-Building Formats</h2>\n'
        '      <div class="card-grid">%s</div>\n    </section>' % "".join(
            '<article class="card"><h3>%s</h3><p>%s</p></article>' % f for f in s["formats"]),
        '    <section class="page-section" id="activities">\n      <h2>Team Activities by Destination</h2>\n'
        "      <ul>%s</ul>\n    </section>" % "".join("<li>%s</li>" % a for a in s["activities"]),
        '    <section class="page-section" id="budget">\n      <h2>How Much Does a Corporate Retreat in Turkey Cost?</h2>\n'
        "      %s\n      <p>Indicative per person, flights excluded, groups of 50–150 in shoulder season "
        '(April–June, September–November). See the <a href="/event-costs/">Turkey event cost guide</a> or '
        '<a href="/event-cost-calculator/">estimate your own programme</a>.</p>\n    </section>'
        % table("Indicative retreat budgets per person (EUR)", ["Programme", "Nights", "Per person"], data.BUDGETS),
        '    <section class="page-section" id="when">\n      <h2>When to Go</h2>\n      <p>%s</p>\n    </section>' % s["seasons"],
    ])


def venues():
    s = data.VENUES
    return page(s, [
        '    <section class="page-section" id="venues">\n      <h2>Conference Venues in Antalya and Belek by Capacity</h2>\n'
        "      %s\n      <p>Capacities are the largest published room or plenary configuration; breakout rooms and "
        "theatre versus banquet layouts change them. See <a href=\"/destinations/antalya/\">Antalya</a> and "
        '<a href="/destinations/belek/">Belek</a> for more.</p>\n    </section>'
        % table("Antalya and Belek conference venues", ["Venue", "Area", "Largest room (pax)", "Typical use"], s["venues"]),
        '    <section class="page-section" id="choose">\n      <h2>How to Choose a Conference Venue in Antalya</h2>\n'
        "      <ul>%s</ul>\n    </section>" % "".join("<li>%s</li>" % c for c in s["choose"]),
        '    <section class="page-section" id="budget">\n      <h2>Conference Budgets in Antalya</h2>\n'
        "      <p>About €400–600 per person for a 3-night resort conference at a 5-star all-inclusive resort, flights "
        'excluded. Line items are on <a href="/event-costs/antalya/">Antalya event costs</a>; AV and staging on '
        '<a href="/antalya-event-production/">event production and AV rental</a>.</p>\n    </section>',
        '    <section class="page-section" id="delivered">\n      <h2>Conferences and Summits We Have Delivered in Antalya</h2>\n'
        "      <p>%s.</p>\n    </section>" % ", ".join(
            '<a href="/selected-works/%s/">%s</a>' % p for p in s["projects"]),
    ])


def main():
    for build in (retreats, venues):
        rel, html = build()
        path = os.path.join(ROOT, rel, "index.html")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(html + "\n")
    print("guides: 2 pages")


if __name__ == "__main__":
    main()
