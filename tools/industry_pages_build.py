#!/usr/bin/env python3
"""Build /industries/ and the four sector pages (Sprint 3, December 2026).

Content comes from tools/industry_data.py; project cards are copied from
/selected-works/ so they stay identical to the hub's cards. Pages are written
in full (builder): re-running reproduces them exactly.

Usage: python3 tools/industry_pages_build.py
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import industry_data as data  # noqa: E402
import site_seo  # noqa: E402
from cop31_common import SITE, esc  # noqa: E402
from cop31_render import FOOTER, HEADER, ROOT  # noqa: E402

CALENDLY = "https://calendly.com/digiroiio/dmc-turkey-partner-30-min-partner-call"


def cards():
    """slug -> the project's card <a> from /selected-works/."""
    with open(os.path.join(ROOT, "selected-works", "index.html"), encoding="utf-8") as handle:
        text = handle.read()
    out = {}
    for m in re.finditer(r'<a class="work-card[^"]*" href="/selected-works/([^/]+)/".*?</a>', text, re.S):
        card = re.sub(r'\s*data-works-card|\s*data-category="[^"]*"|\s*data-destination="[^"]*"|\s*data-sector="[^"]*"',
                      "", m.group(0)).replace("work-card work-card--featured", "work-card")
        out[m.group(1)] = card
    return out


def head(title, description, url, schema_blocks):
    return "\n".join([
        "<!DOCTYPE html>", '<html lang="en">', "<head>",
        '  <meta charset="UTF-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        '  <link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '  <link rel="icon" href="/favicon.ico" sizes="any">',
        '  <link rel="icon" href="/favicon-32x32.png" type="image/png" sizes="32x32">',
        '  <link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">',
        '  <link rel="manifest" href="/site.webmanifest">',
        "  <title>%s</title>" % title,
        '  <meta name="description" content="%s">' % esc(description),
        '  <link rel="canonical" href="%s">' % url,
        '  <meta name="robots" content="index, follow">',
        '  <meta property="og:type" content="website">',
        '  <meta property="og:title" content="%s">' % title,
        '  <meta property="og:description" content="%s">' % esc(description),
        '  <meta property="og:url" content="%s">' % url,
        '  <meta property="og:site_name" content="DMC Turkey Partner">',
        '  <meta property="og:image" content="%s/assets/img/social-preview.png">' % SITE,
        '  <meta name="twitter:card" content="summary_large_image">',
        '  <meta name="twitter:image" content="%s/assets/img/social-preview.png">' % SITE,
        '  <meta name="dmc:lead-source" content="Website">',
        '  <meta name="dmc:page-type" content="industry">',
        '  <link rel="stylesheet" href="/assets/css/main.css">',
        # Site identity: Organization/WebSite graph and the consent-gated GA4 loader (tools/site_seo.py).
        schema_blocks + "\n" + site_seo.identity_block() + "</head>",
    ])


def plain(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).replace("&amp;", "&").strip()


def schema(name, url, description, crumbs, faqs, items):
    blocks = [
        {"@context": "https://schema.org", "@type": "CollectionPage", "name": plain(name), "url": url,
         "description": plain(description), "inLanguage": "en", "dateModified": data.UPDATED_ISO,
         "isPartOf": {"@id": SITE + "/#website"}, "publisher": {"@id": SITE + "/#organization"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": SITE + u} for i, u in enumerate(items)]}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": plain(n), "item": SITE + p}
                             for i, (n, p) in enumerate(crumbs)]},
    ]
    if faqs:
        blocks.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faqs]})
    return "\n".join('  <script type="application/ld+json">\n  %s\n  </script>'
                     % json.dumps(b, ensure_ascii=False, separators=(",", ":")) for b in blocks)


def crumbs_html(items):
    lis = "".join('<li><a href="%s">%s</a></li>' % (p, n) for n, p in items[:-1])
    return ('      <nav class="breadcrumbs" aria-label="Breadcrumb"><ol>%s<li aria-current="page">%s</li></ol></nav>'
            % (lis, items[-1][0]))


def hero_actions():
    return ('      <div class="hero-actions" data-cta-location="hero"><a class="btn btn--primary" href="/request-proposal/">'
            'Request a Proposal</a><a class="btn btn--ghost" href="%s" target="_blank" rel="noopener" data-partner-call>'
            "Book a Partner Call</a></div>" % CALENDLY)


def updated():
    return ('      <p class="reviewed-note">Last updated: <time datetime="%s">%s</time></p>'
            % (data.UPDATED_ISO, data.UPDATED_LABEL))


def closing(heading):
    return ('    <section class="page-section">\n      <div class="cta-banner">\n        <h2>%s</h2>\n'
            "        <p>Send the dates, group size and programme you have in mind. We reply within 1 business day.</p>\n"
            '        <div class="cta-banner__actions"><a class="btn btn--primary" href="/request-proposal/">Request a Proposal</a>'
            '<a class="btn btn--ghost" href="/selected-works/">See All Selected Works</a></div>\n'
            "      </div>\n    </section>" % heading)


def assemble(head_html, body):
    return head_html + "\n" + HEADER + '<main id="main-content">\n' + body + "\n  </main>" + FOOTER


def sector_page(key, spec, all_cards):
    url = "%s/%s/%s/" % (SITE, data.HUB, spec["slug"])
    projects = [s for s, sec in data.PROJECT_SECTOR.items() if sec == key]
    crumbs = [("Home", "/"), ("Industries", "/%s/" % data.HUB), (spec["nav"], "/%s/%s/" % (data.HUB, spec["slug"]))]
    formats = "".join("<article class=\"card\"><h3>%s</h3><p>%s</p></article>" % f for f in spec["formats"])
    dests = "".join("<li><strong>%s:</strong> %s.</li>" % data.DEST[d] for d in spec["dests"])
    faq = "".join('<div class="faq-item"><h3>%s</h3><p>%s</p></div>' % (esc(q), a) for q, a in spec["faq"])
    body = "\n".join([
        '    <section class="page-section">',
        crumbs_html(crumbs),
        "      <h1>%s</h1>" % spec["h1"],
        '      <p class="page-section__lede">%s</p>' % spec["answer"],
        hero_actions(),
        updated(),
        "    </section>",
        '    <section class="page-section" id="formats">',
        "      <h2>Events We Deliver for %s</h2>" % spec["nav"],
        '      <div class="card-grid">%s</div>' % formats,
        "    </section>",
        '    <section class="page-section" id="projects">',
        "      <h2>Projects We Have Delivered</h2>",
        '      <p>Each project page lists the venue, dates and our local scope.</p>',
        '      <div class="works-grid">%s</div>' % "".join(all_cards[s] for s in projects),
        "    </section>",
        '    <section class="page-section" id="planning">',
        "      <h2>Planning Considerations</h2>",
        "      <ul>%s</ul>" % "".join("<li>%s</li>" % c for c in spec["considerations"]),
        "    </section>",
        '    <section class="page-section" id="destinations">',
        "      <h2>Where These Events Work Best</h2>",
        "      <ul>%s</ul>" % dests,
        "    </section>",
        '    <section class="page-section" id="faq">',
        "      <h2>Frequently Asked Questions</h2>",
        '      <div class="faq-list">%s</div>' % faq,
        "    </section>",
        '    <section class="page-section">',
        "      <h2>Other Industries</h2>",
        '      <div class="cluster-links">%s<a href="/corporate-events-turkey/">Corporate Event Management Turkey</a>'
        '<a href="/services/meetings-conferences/">Conference Organizer Turkey</a></div>' % "".join(
            '<a href="/%s/%s/">%s</a>' % (data.HUB, p["slug"], p["nav"]) for k, p in data.PAGES.items() if k != key),
        "    </section>",
        closing(spec["cta"]),
    ])
    return assemble(head(spec["title"], spec["description"], url,
                         schema(spec["h1"], url, spec["description"], crumbs, spec["faq"],
                                ["/selected-works/%s/" % s for s in projects])), body)


def hub_page():
    url = "%s/%s/" % (SITE, data.HUB)
    title = "Industries We Serve | Corporate Events in Turkey by Sector"
    description = ("Corporate events and congresses in Turkey by sector: banking and insurance, automotive "
                   "and industry, healthcare and pharma, technology and telecom.")
    crumbs = [("Home", "/"), ("Industries", "/%s/" % data.HUB)]
    counts = {}
    for sec in data.PROJECT_SECTOR.values():
        counts[sec] = counts.get(sec, 0) + 1
    tiles = "".join(
        '<article class="card"><h3><a href="/%s/%s/">%s</a></h3><p>%s</p><p class="work-card__meta">%d delivered '
        "projects</p></article>" % (data.HUB, p["slug"], p["nav"], p["description"], counts[k])
        for k, p in data.PAGES.items())
    others = ", ".join("%s (%d)" % (data.SECTOR_LABELS[k], counts[k]) for k in data.SECTOR_LABELS if k not in data.PAGES)
    body = "\n".join([
        '    <section class="page-section">',
        crumbs_html(crumbs),
        "      <h1>Industries We Serve in Turkey</h1>",
        '      <p class="page-section__lede">Meetings, summits, dealer events, congresses and corporate hospitality '
        "for companies across sectors — %d delivered projects in Türkiye, grouped by industry.</p>"
        % len(data.PROJECT_SECTOR),
        hero_actions(),
        updated(),
        "    </section>",
        '    <section class="page-section">',
        "      <h2>Sector Pages</h2>",
        '      <div class="card-grid">%s</div>' % tiles,
        "    </section>",
        '    <section class="page-section">',
        "      <h2>Other Sectors</h2>",
        '      <p>We have also delivered projects in %s. Filter them on <a href="/selected-works/">Selected Works</a>.</p>'
        % others,
        "    </section>",
        closing("Planning an Event in Turkey?"),
    ])
    return assemble(head(title, description, url,
                         schema("Industries We Serve in Turkey", url, description, crumbs, [],
                                ["/%s/%s/" % (data.HUB, p["slug"]) for p in data.PAGES.values()])), body)


def write(rel, html):
    path = os.path.join(ROOT, rel, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(html + "\n")


def main():
    all_cards = cards()
    missing = [s for s in data.PROJECT_SECTOR if s not in all_cards]
    if missing:
        raise SystemExit("projects without a card on /selected-works/: %s" % ", ".join(missing))
    write(data.HUB, hub_page())
    for key, spec in data.PAGES.items():
        write("%s/%s" % (data.HUB, spec["slug"]), sector_page(key, spec, all_cards))
    print("industry pages: hub + %d sectors" % len(data.PAGES))


if __name__ == "__main__":
    main()
