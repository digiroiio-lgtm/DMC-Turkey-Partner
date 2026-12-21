#!/usr/bin/env python3
"""Build the Business & Trade Travel pilot pages and add them to the English header (December 2026).

Pages (content in tools/business_travel_data.py):
  /business-travel/                              category hub
  /business-travel/olive-oil-sourcing-visits/    buyer trips for importers and distributors
  /experiences/aegean-olive-oil-tours/           premium olive-oil experiences for groups
  /destinations/izmir/                           Izmir DMC

Also:
  - a "Business & Trade" menu group and an Izmir link under Destinations on every English page
    (between <!-- business-nav:begin/end --> and <!-- izmir-nav --> markers);
  - an Izmir card on /destinations/.

Pages are written in full; the menu and card edits are marker-delimited. Re-running is a no-op.

Usage: python3 tools/business_travel_build.py
"""

import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import business_travel_data as data  # noqa: E402
import site_seo  # noqa: E402
from cop31_common import SITE, esc  # noqa: E402
from cop31_render import ROOT, cards, plain_list, steps  # noqa: E402

CALENDLY = "https://calendly.com/digiroiio/dmc-turkey-partner-30-min-partner-call"

NAV_BEGIN, NAV_END = "<!-- business-nav:begin -->", "<!-- business-nav:end -->"
IZMIR_NAV = '<li><a href="/destinations/izmir/">Izmir</a></li><!-- izmir-nav -->'
CARD_BEGIN, CARD_END = "<!-- izmir-card:begin -->", "<!-- izmir-card:end -->"


# --- navigation ------------------------------------------------------------------

def nav_block():
    links = "\n".join('              <li><a href="%s">%s</a></li>' % (href, label) for label, href in data.NAV_GROUP)
    return (NAV_BEGIN + "\n"
            '          <li class="nav-group">\n'
            '            <button type="button" class="nav-group__trigger" aria-expanded="false" '
            'aria-controls="nav-business">Business &amp; Trade</button>\n'
            '            <ul class="nav-group__menu" id="nav-business">\n'
            + links + "\n"
            "            </ul>\n"
            "          </li>\n"
            "          " + NAV_END)


NAV_RE = re.compile(re.escape(NAV_BEGIN) + ".*?" + re.escape(NAV_END), re.S)
DEST_MENU_RE = re.compile(r'(<ul class="nav-group__menu" id="nav-destinations">.*?)(\n\s*</ul>)', re.S)
SERVICES_GROUP_RE = re.compile(r'(<ul class="nav-group__menu" id="nav-services">.*?</ul>\s*</li>)', re.S)


def patch_nav(text):
    """Insert or refresh the Business & Trade group and the Izmir destination link."""
    if 'id="nav-services"' not in text or 'id="nav-destinations"' not in text:
        return text
    if NAV_BEGIN in text:
        text = NAV_RE.sub(lambda m: nav_block(), text)
    else:
        text = SERVICES_GROUP_RE.sub(lambda m: m.group(1) + "\n          " + nav_block(), text, count=1)
    if "<!-- izmir-nav -->" not in text:
        text = DEST_MENU_RE.sub(lambda m: m.group(1) + "\n              " + IZMIR_NAV + m.group(2), text, count=1)
    return text


IZMIR_NAV_RE = re.compile(r"\n\s*" + re.escape(IZMIR_NAV))
NAV_STRIP_RE = re.compile(r"\n\s*" + re.escape(NAV_BEGIN) + ".*?" + re.escape(NAV_END), re.S)


def strip_nav(fragment):
    """Remove the English-only Business & Trade group and Izmir link from chrome reused by other languages."""
    return IZMIR_NAV_RE.sub("", NAV_STRIP_RE.sub("", fragment))


def english_pages():
    for path in sorted(glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(path, ROOT)
        if rel.startswith((".git", "node_modules")):
            continue
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        if '<html lang="en"' in text:
            yield path, text


def update_nav():
    changed = 0
    for path, text in english_pages():
        new = patch_nav(text)
        if new != text:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(new)
            changed += 1
    return changed


def chrome():
    """Header and footer from the reference page, after the menu patch."""
    with open(os.path.join(ROOT, "services", "event-production", "index.html"), encoding="utf-8") as handle:
        html = patch_nav(handle.read())
    header = html[html.index("<body>"):html.index('<main id="main-content">')]
    footer = html[html.index("</main>") + len("</main>"):]
    return header, footer


# --- pages -------------------------------------------------------------------------

def plain(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).replace("&amp;", "&").strip()


def head(spec, url, schema_blocks):
    return "\n".join([
        "<!DOCTYPE html>", '<html lang="en">', "<head>",
        '  <meta charset="UTF-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        '  <link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '  <link rel="icon" href="/favicon.ico" sizes="any">',
        '  <link rel="icon" href="/favicon-32x32.png" type="image/png" sizes="32x32">',
        '  <link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">',
        '  <link rel="manifest" href="/site.webmanifest">',
        "  <title>%s</title>" % spec["title"],
        '  <meta name="description" content="%s">' % esc(spec["description"]),
        '  <link rel="canonical" href="%s">' % url,
        '  <meta name="robots" content="index, follow">',
        '  <meta property="og:type" content="website">',
        '  <meta property="og:title" content="%s">' % spec["title"],
        '  <meta property="og:description" content="%s">' % esc(spec["description"]),
        '  <meta property="og:url" content="%s">' % url,
        '  <meta property="og:site_name" content="DMC Turkey Partner">',
        '  <meta property="og:image" content="%s/assets/img/social-preview.png">' % SITE,
        '  <meta name="twitter:card" content="summary_large_image">',
        '  <meta name="twitter:image" content="%s/assets/img/social-preview.png">' % SITE,
        '  <meta name="dmc:lead-source" content="Website">',
        '  <meta name="dmc:page-type" content="%s">' % spec["page_type"],
        '  <link rel="stylesheet" href="/assets/css/main.css">',
        # Site identity: Organization/WebSite graph and the consent-gated GA4 loader (tools/site_seo.py).
        schema_blocks + "\n" + site_seo.identity_block() + "</head>",
    ])


def crumbs_for(key):
    spec = data.PAGES[key]
    items = [("Home", "/")]
    if key == "izmir":
        items.append(("Destinations", "/destinations/"))
    elif key != "hub":
        items.append((data.PAGES["hub"]["crumb"], "/%s/" % data.HUB))
    items.append((spec["crumb"], "/%s/" % spec["path"]))
    return items


def schema(spec, url, crumbs):
    page_type = "CollectionPage" if spec["path"] == data.HUB else "WebPage"
    blocks = [
        {"@context": "https://schema.org", "@type": page_type, "name": plain(spec["h1"]), "url": url,
         "description": plain(spec["description"]), "inLanguage": "en", "dateModified": data.UPDATED_ISO,
         "isPartOf": {"@id": SITE + "/#website"}, "publisher": {"@id": SITE + "/#organization"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": plain(n), "item": SITE + p}
                             for i, (n, p) in enumerate(crumbs)]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
            for q, a in spec["faq"]]},
    ]
    return "\n".join('  <script type="application/ld+json">\n  %s\n  </script>'
                     % json.dumps(b, ensure_ascii=False, separators=(",", ":")) for b in blocks)


def block(kind, content):
    if kind == "cards":
        return cards(content)
    if kind == "list":
        return plain_list(content)
    if kind == "steps":
        return steps(content)
    return content


def page(key, header, footer):
    spec = data.PAGES[key]
    url = "%s/%s/" % (SITE, spec["path"])
    crumbs = crumbs_for(key)
    crumb_html = "".join('<li><a href="%s">%s</a></li>' % (p, n) for n, p in crumbs[:-1])
    body = [
        '    <section class="page-section">',
        '      <nav class="breadcrumbs" aria-label="Breadcrumb"><ol>%s<li aria-current="page">%s</li></ol></nav>'
        % (crumb_html, crumbs[-1][0]),
        "      <h1>%s</h1>" % spec["h1"],
        '      <p class="page-section__lede">%s</p>' % spec["answer"],
        '      <div class="hero-actions" data-cta-location="hero"><a class="btn btn--primary" href="/request-proposal/">'
        'Request a Proposal</a><a class="btn btn--ghost" href="%s" target="_blank" rel="noopener" data-partner-call>'
        "Book a Partner Call</a></div>" % CALENDLY,
        '      <p class="reviewed-note">Last updated: <time datetime="%s">%s</time></p>'
        % (data.UPDATED_ISO, data.UPDATED_LABEL),
        "    </section>",
    ]
    for heading, kind, content in spec["sections"]:
        body += ['    <section class="page-section">', "      <h2>%s</h2>" % heading,
                 "      " + block(kind, content), "    </section>"]
    faq = "".join('<div class="faq-item"><h3>%s</h3><p>%s</p></div>' % (esc(q), esc(a)) for q, a in spec["faq"])
    body += ['    <section class="page-section" id="faq">', "      <h2>Frequently Asked Questions</h2>",
             '      <div class="faq-list">%s</div>' % faq, "    </section>"]
    if spec.get("sources"):
        items = "".join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (data.SOURCES[s][1], data.SOURCES[s][0])
                        for s in spec["sources"])
        body += ['    <section class="page-section" id="sources">', "      <h2>Sources</h2>",
                 "      <ul>%s</ul>" % items, "    </section>"]
    body += ['    <section class="page-section">', "      <h2>Related Pages</h2>",
             '      <div class="cluster-links">%s</div>' % "".join(
                 '<a href="%s">%s</a>' % (href, esc(label)) for label, href in spec["related"]),
             "    </section>"]
    body += ['    <section class="page-section">\n      <div class="cta-banner">\n        <h2>%s</h2>\n'
             "        <p>Send the dates, who travels and what you want to see. %s</p>\n"
             '        <div class="cta-banner__actions"><a class="btn btn--primary" href="/request-proposal/">'
             'Request a Proposal</a><a class="btn btn--ghost" href="%s" target="_blank" rel="noopener" '
             "data-partner-call>Book a Partner Call</a></div>\n      </div>\n    </section>"
             % (spec["cta"], data.REPLY, CALENDLY)]
    return (head(spec, url, schema(spec, url, crumbs)) + "\n" + header + '<main id="main-content">\n'
            + "\n".join(body) + "\n  </main>" + footer)


# --- destinations hub card ---------------------------------------------------------

def izmir_card():
    return (CARD_BEGIN + '<article class="card"><svg class="card-icon" aria-hidden="true" focusable="false" '
            'width="24" height="24"><use href="/assets/img/icons.svg#pin"></use></svg>'
            '<h3><a href="/destinations/izmir/">Izmir</a></h3>'
            "<p>Aegean business city: trade and buyer visits, olive-oil producers, corporate meetings and "
            "gastronomy experiences.</p></article>" + CARD_END)


def update_destinations_hub():
    path = os.path.join(ROOT, "destinations", "index.html")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    if CARD_BEGIN in text:
        new = re.sub(re.escape(CARD_BEGIN) + ".*?" + re.escape(CARD_END), lambda m: izmir_card(), text, flags=re.S)
    else:
        # After the Bodrum card, the last card of the first grid.
        anchor = text.index("</article>", text.index('<a href="/destinations/bodrum/">Bodrum</a></h3>')) + len("</article>")
        new = text[:anchor] + "\n        " + izmir_card() + text[anchor:]
    if new != text:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(new)


def write(rel, html):
    path = os.path.join(ROOT, rel, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(html + "\n")


def main():
    header, footer = chrome()
    for key, spec in data.PAGES.items():
        write(spec["path"], page(key, header, footer))
    changed = update_nav()
    update_destinations_hub()
    print("business travel: %d pages, menu updated on %d English files" % (len(data.PAGES), changed))


if __name__ == "__main__":
    main()
