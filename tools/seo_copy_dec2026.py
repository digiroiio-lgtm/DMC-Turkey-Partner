#!/usr/bin/env python3
"""On-page copy changes from the December 2026 Semrush review (English site).

Semrush UK volumes behind the choices: destination management company antalya
110, mice antalya 90, corporate events turkey 90, event production turkey 90,
corporate event management turkey 70, antalya dmc 70, destination management
company turkey 50, mice turkey 50, bodrum dmc 40, istanbul dmc / cappadocia dmc
30, antalya airport transfer 1,600 (+ "transfers" 1,000).

Each replacement must match exactly once (titles and descriptions: every
occurrence, so og:/twitter: tags stay in step). Idempotent: an already-applied
change is skipped. Usage: python3 tools/seo_copy_dec2026.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (page, old, new, replace_all)
CHANGES = [
    # ---- meta descriptions over 160 characters
    ("antalya-event-production", "Event production and conference AV equipment rental in Antalya: staging, LED screens, sound and lighting rental, event technology and technicians, with day-rate hire ranges.",
     "Event production and AV rental in Antalya: staging, LED screens, sound, lighting and technicians for conferences and corporate events, with day-rate ranges.", True),
    ("event-staff-antalya", "Event staff in Antalya for conferences, exhibitions and corporate events: crew, hostesses, registration desks and interpreters, with staffing ratios and day rates.",
     "Event staff in Antalya for conferences, exhibitions and events: crew, hostesses, registration desks and interpreters, with staffing ratios and day rates.", True),
    ("exhibition-stands-antalya", "Exhibition stands and exhibitor services in Antalya: modular and custom stands, pavilions, furniture, coffee stations, branding, signage and print, built locally.",
     "Exhibition stands and exhibitor services in Antalya: modular and custom stands, pavilions, furniture, branding, signage and print, built and installed locally.", True),
    ("group-hotel-offers-turkey", "13 limited group hotel offer windows in Lara and Belek, Antalya, October to December 2026. Compare dates by hotel and request group rates for meetings and incentives.",
     "13 limited group hotel windows in Lara and Belek, Antalya, Oct–Dec 2026. Compare dates by hotel and request group rates for meetings and incentives.", True),

    # ---- destinations hub: weak 34-char title, short description
    ("destinations", "Destinations | Turkey DMC Coverage", "Turkey MICE Destinations | Istanbul, Antalya, Belek &amp; More", True),
    ("destinations", "Destinations covered by DmcTurkeyPartner.com across Turkey, including Istanbul, Antalya, Belek, Cappadocia and Bodrum.",
     "Compare Turkey MICE destinations for meetings, incentives and events: Istanbul, Antalya, Belek, Bodrum and Cappadocia, with airports, venues and best seasons.", True),

    # ---- destination pages: H1 leads with the "DMC <city>" keyword
    ("destinations/antalya", "DMC Antalya services for international agencies and planners, covering hotels, venues, group transport, MICE, events and local programme execution.",
     "Destination management company in Antalya since 2006: MICE, conferences at the EXPO Center, resort incentives, hotels, venues and group transfers for agencies.", True),
    ("destinations/antalya", "<h2>What DMC Turkey Partner Handles in Antalya</h2>", "<h2>What Our Destination Management Company Handles in Antalya</h2>", False),
    ("destinations/antalya", "<h2>Conference and Exhibition Services in Antalya</h2>", "<h2>MICE Antalya: Conference and Exhibition Services</h2>", False),
    ("destinations/antalya", "<h2>Frequently Asked Questions</h2>", "<h2>DMC Antalya FAQ</h2>", False),
    ("destinations/belek", "<h1>Belek Golf &amp; Resort Destination — MICE, Conference Hotels &amp; Incentive Programmes</h1>",
     "<h1>DMC Belek: Golf Resort MICE, Conference Hotels &amp; Incentives</h1>", False),
    ("destinations/cappadocia", "<h1>DMC Cappadocia — Incentives, Corporate Groups &amp; What Works for Groups</h1>",
     "<h1>DMC Cappadocia: Incentives, Balloon Programmes &amp; Corporate Groups</h1>", False),
    ("destinations/istanbul", "<h1>Istanbul MICE Destination — DMC Services &amp; Group Operations</h1>",
     "<h1>DMC Istanbul: MICE, Conferences &amp; Group Operations</h1>", False),
    ("destinations/istanbul", "Istanbul DMC Services | Meetings, Hotels &amp; Group Operations", "DMC Istanbul | MICE, Conferences &amp; Group Operations", True),
    ("destinations/istanbul", "DMC Istanbul services from DmcTurkeyPartner.com, covering hotel sourcing, transportation, venues and program execution in Istanbul.",
     "DMC Istanbul support for agencies and planners: conference venues, hotels, group transfers, MICE programmes and on-site execution across the city.", True),

    # ---- MICE Turkey: description names all five destinations
    ("mice-turkey", "MICE Turkey partner supporting corporate meetings, incentive programs, conferences and exhibitions across Istanbul, Antalya and Belek.",
     "MICE Turkey partner for meetings, incentives, conferences and exhibitions in Istanbul, Antalya, Belek, Bodrum and Cappadocia: venues, hotels and transport.", True),

    # ---- thin H1s
    ("selected-works", "<h1>Selected Works</h1>", "<h1>Selected Works: Events Delivered in Turkey</h1>", False),
    ("production-showcase", "<h1>Event Production Showcase</h1>", "<h1>Event Production Showcase: Stages, LED &amp; Branding in Türkiye</h1>", False),
    ("events/ibtm-world-2026", "<h1>IBTM World 2026</h1>", "<h1>IBTM World 2026 in Barcelona: Dates, Venue &amp; Who Attends</h1>", False),
    ("events/itb-berlin-2026", "<h1>ITB Berlin 2026</h1>", "<h1>ITB Berlin 2026: Dates, Venue &amp; Who Attends</h1>", False),
    ("events/imex-frankfurt", "<h1>IMEX Frankfurt</h1>", "<h1>IMEX Frankfurt: Dates, Venue &amp; Every Edition</h1>", False),

    # ---- title identical to H1: give the title the comparison query
    ("insights/incentive-travel-turkey-destination-guide", "<title>Why Agencies Choose Turkey for Incentive Travel in 2026</title>",
     "<title>Turkey Incentive Travel 2026: Costs vs Spain, Portugal &amp; UAE</title>", False),

    # ---- breadcrumb schema names match the visible trail
    ("corporate-events-turkey", '"name":"Corporate Events","item":"https://dmcturkeypartner.com/corporate-events-turkey/"',
     '"name":"Corporate Events Turkey","item":"https://dmcturkeypartner.com/corporate-events-turkey/"', False),
    ("group-travel-turkey", '"name":"Group Travel","item":"https://dmcturkeypartner.com/group-travel-turkey/"',
     '"name":"Group Travel Turkey","item":"https://dmcturkeypartner.com/group-travel-turkey/"', False),
    ("incentive-travel-turkey", '"name":"Incentive Travel","item":"https://dmcturkeypartner.com/incentive-travel-turkey/"',
     '"name":"Incentive Travel Turkey","item":"https://dmcturkeypartner.com/incentive-travel-turkey/"', False),
    ("white-label-dmc-turkey", '"name":"White-Label DMC","item":"https://dmcturkeypartner.com/white-label-dmc-turkey/"',
     '"name":"White-Label DMC Turkey","item":"https://dmcturkeypartner.com/white-label-dmc-turkey/"', False),
    ("privacy-policy", '  <script type="application/ld+json">\n  {"@context":"https://schema.org","@graph":[{"@type":"Organization"',
     '  <script type="application/ld+json">\n  {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://dmcturkeypartner.com/"},{"@type":"ListItem","position":2,"name":"Privacy Policy","item":"https://dmcturkeypartner.com/privacy-policy/"}]}\n  </script>\n'
     '  <script type="application/ld+json">\n  {"@context":"https://schema.org","@graph":[{"@type":"Organization"', False),
    # ---- trade-show pages: generic H2s -> the keywords they rank for (Semrush UK/US, Dec 2026)
    ('events/wtm-london-2026', '<h2>Event Overview</h2>', '<h2>WTM London 2026 at ExCeL London: Event Overview</h2>', False),
    ('events/wtm-london-2026', '<h2>Who Attends</h2>', '<h2>Who Attends World Travel Market London</h2>', False),
    ('events/wtm-london-2026', '<h2>Why This Event Matters</h2>', '<h2>Why WTM London Matters for MICE and Travel Buyers</h2>', False),
    ('events/wtm-london-2026', '<h2>What MICE Professionals Should Know</h2>', '<h2>WTM London Tips for MICE Professionals</h2>', False),
    ('events/wtm-london-2026', '<h2>Frequently Asked Questions</h2>', '<h2>WTM London FAQ</h2>', False),
    ('events/ibtm-world-2026', '<h2>Event Overview</h2>', '<h2>IBTM World Barcelona 2026: Event Overview</h2>', False),
    ('events/ibtm-world-2026', '<h2>Who Attends</h2>', '<h2>Who Attends IBTM World</h2>', False),
    ('events/ibtm-world-2026', '<h2>Why This Event Matters</h2>', '<h2>Why IBTM World Matters for MICE Buyers</h2>', False),
    ('events/ibtm-world-2026', '<h2>What MICE Professionals Should Know</h2>', '<h2>IBTM World Tips for MICE Professionals</h2>', False),
    ('events/ibtm-world-2026', '<h2>Frequently Asked Questions</h2>', '<h2>IBTM World FAQ</h2>', False),
    ('events/itb-berlin-2026', '<h2>Event Overview</h2>', '<h2>ITB Berlin 2026: Official Dates and Event Overview</h2>', False),
    ('events/itb-berlin-2026', '<h2>Who Attends</h2>', '<h2>Who Attends ITB Berlin</h2>', False),
    ('events/itb-berlin-2026', '<h2>Why This Event Matters</h2>', '<h2>Why ITB Berlin Matters for MICE Buyers</h2>', False),
    ('events/itb-berlin-2026', '<h2>What MICE Professionals Should Know</h2>', '<h2>ITB Berlin Tips for MICE Professionals</h2>', False),
    ('events/itb-berlin-2026', '<h2>Frequently Asked Questions</h2>', '<h2>ITB Berlin FAQ</h2>', False),
    ('events/imex-frankfurt', '<h2>Frequently Asked Questions</h2>', '<h2>IMEX Frankfurt FAQ</h2>', False),
]


def main():
    applied = skipped = 0
    for page, old, new, every in CHANGES:
        path = os.path.join(ROOT, page, "index.html")
        if not os.path.exists(path):  # page moved later (e.g. events_2027_migrate.py): nothing to redo
            skipped += 1
            continue
        text = open(path, encoding="utf-8").read()
        if new in text:
            skipped += 1
            continue
        n = text.count(old)
        if n == 0:  # superseded by a later copy change (e.g. seo_copy_jan2027.py): leave it
            skipped += 1
            continue
        if n > 1 and not every:
            raise SystemExit("%d matches on /%s/: %s" % (n, page, old[:70]))
        text = text.replace(old, new)
        open(path, "w", encoding="utf-8").write(text)
        applied += 1
    print("%d changes applied, %d already in place" % (applied, skipped))


if __name__ == "__main__":
    main()
