#!/usr/bin/env python3
"""Sprint 2: conference-organizer and corporate-events page upgrades (Nov 2026).

Search Console, 24 Aug – 22 Nov 2026:
  conference organizer turkey 139 impressions (pos 53); conference organizer
  antalya 92, bodrum 50, cappadocia 35, istanbul 17 -> /services/meetings-conferences/
  corporate events turkey 152 (pos 64), corporate events antalya 118,
  corporate event management cappadocia 70 / istanbul 62; the page had
  1,687 impressions at position 61 -> /corporate-events-turkey/

Adds, on each page, destination sections built only from capacities and
budgets already published on the destination and event-cost pages, links to
delivered projects, and two FAQ items (visible list + FAQPage JSON-LD).
Retitles the meetings page for "conference organizer turkey" (keyword_map.py
owner). Marker-delimited and idempotent.

Usage: python3 tools/sprint2_pages.py
"""

import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BEGIN, END = "<!-- sprint2-section:begin -->", "<!-- sprint2-section:end -->"


def sw(slug, label):
    return '<a href="/selected-works/%s/">%s</a>' % (slug, label)


def section(heading, body, sid):
    return ('    <section class="page-section" id="%s">\n      <h2>%s</h2>\n%s\n    </section>\n' % (sid, heading, body))


MEETINGS_SECTIONS = section("Conference Organizer by Destination", (
    '      <div class="card-grid">'
    '<article class="card"><h3><a href="/destinations/antalya/">Antalya</a></h3><p>The largest plenaries: '
    "Antalya EXPO Center takes 2,500+ delegates, and resort ballrooms such as Titanic Mardan Palace (1,600 pax) "
    'and Barut Lara (1,000 pax) host residential conferences. <a href="/event-costs/antalya/">Antalya event costs</a>.</p></article>'
    '<article class="card"><h3><a href="/destinations/belek/">Belek</a></h3><p>Resort conferences with meeting '
    "wings of 500–1,200 pax — Rixos Premium Belek (1,200), Cornelia Diamond (1,000), Regnum Carya (800) — "
    '30–45 minutes from Antalya Airport. <a href="/event-costs/belek/">Belek event costs</a>.</p></article>'
    '<article class="card"><h3><a href="/destinations/istanbul/">Istanbul</a></h3><p>City congresses and '
    "corporate conferences: Hilton Istanbul Bomonti takes 2,000+ delegates; best suited to groups of 30–300. "
    '<a href="/event-costs/istanbul/">Istanbul event costs</a>.</p></article>'
    '<article class="card"><h3><a href="/destinations/bodrum/">Bodrum</a></h3><p>Executive meetings and '
    "board-level conferences for 15–80 guests, up to about 120 across several properties; larger plenaries "
    "fit Antalya or Istanbul better.</p></article>"
    '<article class="card"><h3><a href="/destinations/cappadocia/">Cappadocia</a></h3><p>Boardroom sessions for '
    "10–30 people in cave-hotel meeting rooms, often as an incentive after a conference elsewhere; there is "
    "no convention centre for plenaries of 100+.</p></article>"
    "</div>\n"
    "      <p>Conferences and summits we have delivered: "
    + ", ".join([sw("23rd-national-surgery-congress", "23rd National Surgery Congress"),
                 sw("turkiye-is-bankasi-aktob-conference", "Türkiye İş Bankası AKTOB Conference"),
                 sw("vakifbank-management-summit-titanic-belek", "VakıfBank Management Summit"),
                 sw("eksim-holding-management-summit", "Eksim Holding Management Summit")])
    + " and " + sw("tusas-management-summit-fayrap-2026", "TUSAŞ Management Summit") + ".</p>"),
    "conference-organizer-by-destination")

MEETINGS_FAQ = [
    ("What does a conference organizer in Turkey handle?",
     "Venue and hotel sourcing, delegate room blocks, airport transfers and shuttles, plenary and breakout "
     "production, registration desks, staffing, interpreters and on-site coordination — planned from your "
     "brief and run locally by one team."),
    ("Which Turkish city suits a conference of 500 or more delegates?",
     "Antalya, where Antalya EXPO Center takes 2,500+ delegates and resort ballrooms take up to 1,600, or "
     "Belek, with resort meeting wings of 500–1,200. In Istanbul, Hilton Istanbul Bomonti takes 2,000+."),
]

CORPORATE_SECTIONS = section("Corporate Events by Destination", (
    "      <ul>"
    '<li><strong><a href="/destinations/antalya/">Antalya</a>:</strong> resort conferences, dealer meetings and '
    "galas; about €400–600 per person for a 3-night 5-star all-inclusive programme. "
    '<a href="/event-costs/antalya/">Antalya event costs</a>.</li>'
    '<li><strong><a href="/destinations/istanbul/">Istanbul</a>:</strong> city conferences, launches and '
    "executive dinners for groups of 30–300; city conferences from about €500–650 per person. "
    '<a href="/event-costs/istanbul/">Istanbul event costs</a>.</li>'
    '<li><strong><a href="/destinations/cappadocia/">Cappadocia</a>:</strong> leadership retreats and incentives '
    "for 15–100 guests in cave hotels; about €800–1,200 per person for 3 nights.</li>"
    '<li><strong><a href="/destinations/bodrum/">Bodrum</a>:</strong> executive meetings and corporate '
    "hospitality for 15–80 guests; about €700–1,200 per person for a 4-night shoulder-season programme.</li>"
    "</ul>\n"
    '      <p>Ranges are indicative per person, flights excluded — see the <a href="/event-costs/">Turkey event '
    'cost guide</a> or <a href="/event-cost-calculator/">estimate your own programme</a>.</p>'),
    "corporate-events-by-destination") + section("Corporate Events by Sector", (
    "      <ul>"
    "<li><strong><a href=\"/industries/banking-insurance-events-turkey/\">Banking and insurance</a>:</strong> "
    + ", ".join([sw("vakifbank-management-summit-titanic-belek", "VakıfBank Management Summit"),
                 sw("turkiye-is-bankasi-corporate-hospitality", "Türkiye İş Bankası corporate hospitality"),
                 sw("anadolu-sigorta-100th-anniversary", "Anadolu Sigorta 100th Anniversary"),
                 sw("mapfre-sigorta-corporate-event", "MAPFRE Sigorta corporate event")]) + ".</li>"
    "<li><strong><a href=\"/industries/technology-telecom-events-turkey/\">Telecom and technology</a>:</strong> "
    + sw("turk-telekom-business-partners-meeting", "Türk Telekom Business Partners Meeting") + ", "
    + sw("5g-technology-event-sueno-belek", "5G technology event") + ".</li>"
    "<li><strong><a href=\"/industries/automotive-industry-events-turkey/\">Automotive, energy and industry</a>:</strong> "
    + ", ".join([sw("temsa-corporate-event-calista-belek", "TEMSA corporate event"),
                 sw("dinamik-otomotiv-employee-event", "Dinamik Otomotiv employee event"),
                 sw("bellona-dealer-meeting", "Bellona Dealer Meeting"),
                 sw("cw-enerji-dealer-sales-meeting", "CW Enerji Dealer &amp; Sales Meeting")]) + ".</li>"
    "<li><strong><a href=\"/industries/healthcare-pharma-meetings-turkey/\">Healthcare and pharma</a>:</strong> "
    + sw("pierre-fabre-titanic-belek", "Pierre Fabre meeting") + ", "
    + sw("23rd-national-surgery-congress", "23rd National Surgery Congress") + ".</li>"
    "<li><strong>Aviation and tourism:</strong> "
    + sw("sunexpress-corporate-meeting-antalya", "SunExpress corporate meeting") + ".</li>"
    "</ul>\n"
    '      <p><a href="/industries/">All industries we serve</a>.</p>'), "corporate-events-by-sector")

CORPORATE_FAQ = [
    ("How much does a corporate event in Turkey cost per person?",
     "Indicative all-in budgets run from about €400–600 per person for a 3-night resort conference in Antalya "
     "and €500–650 for an Istanbul city conference, to €700–1,200 in Bodrum and €800–1,200 in Cappadocia; "
     "flights excluded."),
    ("Can you run a corporate event in Cappadocia?",
     "Yes, for 15–100 guests in cave hotels in Göreme, Ürgüp and Uçhisar: leadership retreats, boardroom "
     "sessions for 10–30 and hosted dinners. For plenaries of 100+, Istanbul or Antalya fit better."),
]

PAGES = {
    "services/meetings-conferences": dict(
        sections=MEETINGS_SECTIONS, faq=MEETINGS_FAQ,
        replace=[
            ("Meetings &amp; Conferences Turkey | Planning &amp; DMC Support",
             "Conference Organizer Turkey | Meetings, Congresses &amp; DMC Support"),
            ("<h1>Meeting &amp; Conference Planning in Turkey", "<h1>Conference Organizer and Meeting Planning in Turkey"),
            ("Meeting and conference planning in Turkey for agencies and corporate groups, covering venues, hotels, "
             "transport, AV and local DMC execution.",
             "Conference organizer in Turkey for agencies and corporate groups: venues, delegate hotels, transport, "
             "AV and on-site execution in Antalya, Belek, Istanbul, Bodrum and Cappadocia."),
        ]),
    "corporate-events-turkey": dict(
        sections=CORPORATE_SECTIONS, faq=CORPORATE_FAQ,
        replace=[
            ("Corporate event management in Turkey: planning, venues, production and on-site coordination in "
             "Istanbul, Antalya and Belek for launches, galas and retreats.",
             "Corporate event company in Turkey: event management, venues, production and on-site coordination in "
             "Antalya, Istanbul, Belek, Bodrum and Cappadocia for launches, galas, dealer meetings and retreats."),
        ]),
}


def add_faq(text, faqs):
    m = re.search(r'(<section class="page-section">\s*<h2>[^<]*FAQ</h2>\s*<div class="faq-list">)', text)
    if not m:
        raise SystemExit("FAQ list not found")
    items = "".join('<div class="faq-item"><h3>%s</h3><p>%s</p></div>' % (html.escape(q), html.escape(a))
                    for q, a in faqs if html.escape(q) not in text)
    text = text[:m.end()] + items + text[m.end():]
    ld = re.search(r'(<script type="application/ld\+json">)(\{"@context": "https://schema.org", "@type": "FAQPage".*?\})(</script>)', text, re.S)
    data = json.loads(ld.group(2))
    have = {q["name"] for q in data["mainEntity"]}
    data["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                          for q, a in faqs if q not in have] + data["mainEntity"]
    return text[:ld.start(2)] + json.dumps(data, ensure_ascii=False) + text[ld.end(2):]


def main():
    for rel, spec in PAGES.items():
        path = os.path.join(ROOT, rel, "index.html")
        with open(path, encoding="utf-8") as handle:
            original = handle.read()
        text = re.sub(r"[ \t]*" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n", "", original, flags=re.S)
        for old, new in spec["replace"]:
            text = text.replace(old, new)
        at = text.index('    <section class="page-section" id="recent-projects">')
        text = text[:at] + "    " + BEGIN + "\n" + spec["sections"] + "    " + END + "\n" + text[at:]
        text = add_faq(text, spec["faq"])
        if text != original:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            print("updated", rel)


if __name__ == "__main__":
    main()
