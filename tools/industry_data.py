# -*- coding: utf-8 -*-
"""Sector of every Selected Works project, and the four sector pages (Sprint 3, Dec 2026).

Single source for tools/industry_pages_build.py, tools/works_sector_filter.py
and tools/selected_works_enrich.py. Copy on the sector pages uses only
facts published elsewhere on the site: the project pages, destination
capacities and the /event-costs/ ranges. No new client or service claims.
"""

UPDATED_ISO, UPDATED_LABEL = "2026-12-07", "7 December 2026"

# Filter labels for /selected-works/ (all sectors, including those without a page).
SECTOR_LABELS = {
    "banking-insurance": "Banking & Insurance",
    "automotive-industry": "Automotive, Energy & Industry",
    "healthcare-pharma": "Healthcare & Pharma",
    "technology-telecom": "Technology & Telecom",
    "aviation-tourism": "Aviation & Tourism",
    "retail-luxury": "Retail & Luxury",
    "education": "Education",
    "culture-entertainment": "Culture & Entertainment",
}

PROJECT_SECTOR = {
    "anadolu-sigorta-100th-anniversary": "banking-insurance",
    "mapfre-sigorta-corporate-event": "banking-insurance",
    "turkiye-is-bankasi-aktob-conference": "banking-insurance",
    "turkiye-is-bankasi-corporate-hospitality": "banking-insurance",
    "vakifbank-management-summit-2021": "banking-insurance",
    "vakifbank-management-summit-titanic-belek": "banking-insurance",
    "bellona-dealer-meeting": "automotive-industry",
    "cw-enerji-dealer-sales-meeting": "automotive-industry",
    "dinamik-otomotiv-employee-event": "automotive-industry",
    "temsa-corporate-event-calista-belek": "automotive-industry",
    "tusas-management-summit-fayrap-2026": "automotive-industry",
    "eksim-holding-management-summit": "automotive-industry",
    "23rd-national-surgery-congress": "healthcare-pharma",
    "pierre-fabre-titanic-belek": "healthcare-pharma",
    "turk-telekom-business-partners-meeting": "technology-telecom",
    "5g-technology-event-sueno-belek": "technology-telecom",
    "sunexpress-corporate-meeting-antalya": "aviation-tourism",
    "sunexpress-sunny-future-turkish-tourism": "aviation-tourism",
    "ets-holiday-concerts-rixos-sungate": "aviation-tourism",
    "dosso-dossi-fashion-show": "retail-luxury",
    "swarovski-meeting-akra-antalya": "retail-luxury",
    "istek-schools-graduation-ceremony-2025": "education",
    "projist-fest-25-istek-schools": "education",
    "555th-year-interactive-museum": "culture-entertainment",
    "altin-kiraz-festival-press-launch": "culture-entertainment",
    "barikat-2-0-xanadu-belek": "culture-entertainment",
    "international-artist-celebration-performance-staffing": "culture-entertainment",
    "private-wedding-production-antalya": "culture-entertainment",
}

HUB = "industries"

DEST = {
    "antalya": ('<a href="/destinations/antalya/">Antalya</a>', "Antalya EXPO Center takes 2,500+ delegates; "
                "resort ballrooms such as Titanic Mardan Palace (1,600 pax) and Barut Lara (1,000 pax)"),
    "belek": ('<a href="/destinations/belek/">Belek</a>', "resort meeting wings of 500–1,200 pax, 30–45 minutes "
              "from Antalya Airport"),
    "istanbul": ('<a href="/destinations/istanbul/">Istanbul</a>', "city hotels such as Hilton Istanbul Bomonti "
                 "(2,000+ delegates); best suited to groups of 30–300"),
    "cappadocia": ('<a href="/destinations/cappadocia/">Cappadocia</a>', "cave-hotel retreats for 15–100 guests"),
    "bodrum": ('<a href="/destinations/bodrum/">Bodrum</a>', "executive meetings and hospitality for 15–80 guests"),
}

COSTS = ("Indicative all-in budgets from the <a href=\"/event-costs/\">Turkey event cost guide</a>: about €400–600 "
         "per person for a 3-night resort conference in Antalya, €500–650 for an Istanbul city conference, "
         "€700–1,200 in Bodrum and €800–1,200 in Cappadocia; flights excluded.")

PAGES = {
    "banking-insurance": dict(
        slug="banking-insurance-events-turkey",
        title="Banking &amp; Insurance Events Turkey | Summits &amp; Galas",
        cta="Planning a Banking or Insurance Event in Turkey?",
        nav="Banking &amp; Insurance",
        h1="Banking and Insurance Events in Turkey",
        description=("Management summits, anniversary galas, conferences and hospitality for banks and insurers in "
                     "Antalya and Belek, with six delivered projects."),
        answer=("We plan and run management summits, anniversary galas, conferences and client hospitality for banks "
                "and insurance companies in Türkiye — six delivered projects so far, for VakıfBank, Türkiye İş "
                "Bankası, Anadolu Sigorta and MAPFRE Sigorta, mostly in Antalya and Belek."),
        formats=[
            ("Management summits", "Leadership meetings with a plenary, breakouts and an evening programme — the "
             "VakıfBank management summits in Antalya and Belek are examples."),
            ("Anniversary and milestone galas", "Branded galas with stage production and décor, such as the "
             "Anadolu Sigorta 100th anniversary at Kremlin Palace."),
            ("Conferences", "Single-day or multi-day conferences with AV and registration, such as the Türkiye İş "
             "Bankası AKTOB Conference."),
            ("Corporate hospitality", "Hosted programmes for clients and partners, such as Türkiye İş Bankası's "
             "corporate hospitality and the MAPFRE Sigorta corporate event."),
        ],
        considerations=[
            "<strong>Plenary size decides the destination.</strong> %s." % DEST["antalya"][1].capitalize(),
            "<strong>Branding carries the event.</strong> Summits and anniversaries lean on LED stages, entrance "
            "tunnels and venue branding — see the <a href=\"/production-showcase/\">production showcase</a>.",
            "<strong>Plan approvals early.</strong> Tell us in the brief who signs off content, branding and "
            "hospitality, and any internal rules on gifts or hosted guests, so the proposal is built to them.",
            "<strong>Budget.</strong> " + COSTS,
        ],
        dests=["antalya", "belek", "istanbul"],
        faq=[
            ("Have you delivered events for banks and insurers in Turkey?",
             "Yes: six projects listed on this page — VakıfBank management summits, Türkiye İş Bankası's AKTOB "
             "Conference and corporate hospitality, Anadolu Sigorta's 100th anniversary and a MAPFRE Sigorta "
             "corporate event. Each project page lists our scope."),
            ("Where do financial-services summits usually take place?",
             "In the projects above, Antalya and Belek resort hotels. For plenaries beyond resort-ballroom size, "
             "Antalya EXPO Center takes 2,500+ delegates; Istanbul suits city-based meetings."),
            ("How much does a management summit in Turkey cost?", COSTS.replace(
                '<a href="/event-costs/">Turkey event cost guide</a>', "Turkey event cost guide")),
        ],
    ),
    "automotive-industry": dict(
        slug="automotive-industry-events-turkey",
        title="Automotive &amp; Industry Events Turkey | Dealer Meetings",
        cta="Planning a Dealer Meeting or Summit in Turkey?",
        nav="Automotive &amp; Industry",
        h1="Automotive, Energy and Industry Events in Turkey",
        description=("Dealer meetings, sales conferences and management summits for automotive, energy and "
                     "industrial companies in Antalya and Belek."),
        answer=("We deliver dealer meetings, sales conferences, employee events and management summits for "
                "automotive, energy and industrial companies in Türkiye — six projects so far, including TEMSA, "
                "Dinamik Otomotiv, Bellona, CW Enerji, Eksim Holding and TUSAŞ."),
        formats=[
            ("Dealer and sales meetings", "Results, awards and launches for a dealer network, with a gala — such as "
             "the Bellona Dealer Meeting and the CW Enerji 15th Dealer &amp; Sales Meeting."),
            ("Management summits", "Leadership meetings with plenary and breakouts — the Eksim Holding and TUSAŞ "
             "management summits."),
            ("Corporate and employee events", "Company-wide events with stage, entertainment and branding — the "
             "TEMSA corporate event and the Dinamik Otomotiv employee event."),
        ],
        considerations=[
            "<strong>Dealer meetings are incentive and meeting in one.</strong> Allow time for awards, a gala and "
            "leisure, and plan rooming for partners if they travel.",
            "<strong>Large, branded set-ups.</strong> Façade wraps, LED tunnels and product display areas are common "
            "— see the <a href=\"/production-showcase/\">production showcase</a>.",
            "<strong>Belek resorts suit 500+ groups.</strong> %s." % DEST["belek"][1].capitalize(),
            "<strong>Budget.</strong> " + COSTS,
        ],
        dests=["belek", "antalya", "istanbul"],
        faq=[
            ("Do you run dealer meetings in Turkey?",
             "Yes — the Bellona Dealer Meeting in Belek and the CW Enerji 15th Dealer & Sales Meeting in Antalya "
             "are two of the six automotive, energy and industry projects on this page."),
            ("Which destination suits a dealer meeting of several hundred people?",
             "Belek and Antalya resorts: Belek meeting wings take 500–1,200 pax and Antalya resort ballrooms up to "
             "1,600, with Antalya Airport 30–45 minutes from Belek."),
            ("How much does a dealer meeting in Turkey cost?", COSTS.replace(
                '<a href="/event-costs/">Turkey event cost guide</a>', "Turkey event cost guide")),
        ],
    ),
    "healthcare-pharma": dict(
        slug="healthcare-pharma-meetings-turkey",
        title="Healthcare &amp; Pharma Meetings Turkey | Congresses",
        cta="Planning a Healthcare or Pharma Meeting in Turkey?",
        nav="Healthcare &amp; Pharma",
        h1="Healthcare and Pharma Meetings in Turkey",
        description=("Medical congresses and pharma corporate events in Antalya and Belek: delivered projects, "
                     "venue capacities, budgets and what to put in a healthcare event brief."),
        answer=("We have delivered a national medical congress and a pharmaceutical corporate event in Türkiye — "
                "the 23rd National Surgery Congress and a Pierre Fabre event at Titanic Belek — and plan meetings "
                "for healthcare and pharma groups in Antalya, Belek and Istanbul."),
        formats=[
            ("Medical congresses", "Multi-day congresses with plenary and session rooms, registration and "
             "production — such as the 23rd National Surgery Congress."),
            ("Pharma corporate events", "Company meetings and events in resort hotels — such as the Pierre Fabre "
             "event at Titanic Belek."),
        ],
        considerations=[
            "<strong>State your compliance rules in the brief.</strong> Healthcare and pharma companies often "
            "follow internal and industry codes on hospitality, venues and hosted guests; tell us yours so the "
            "proposal is built within them.",
            "<strong>Session rooms matter as much as the plenary.</strong> List parallel sessions and their sizes "
            "— resort conference wings in Belek take 500–1,200 pax.",
            "<strong>Large congresses.</strong> %s." % DEST["antalya"][1].capitalize(),
            "<strong>Budget.</strong> " + COSTS,
        ],
        dests=["antalya", "belek", "istanbul"],
        faq=[
            ("Have you organised medical congresses in Turkey?",
             "Yes — the 23rd National Surgery Congress. Its project page lists the venue and our scope."),
            ("How should a pharma company brief a meeting in Turkey?",
             "Send dates, group size, session structure and venue needs, and state your company's compliance rules "
             "for hospitality and hosted guests so the proposal is built within them."),
            ("Which Turkish destination suits a medical congress?",
             "Antalya for the largest plenaries (Antalya EXPO Center, 2,500+ delegates), Belek for resort-based "
             "congresses (meeting wings of 500–1,200 pax), and Istanbul for city-based meetings."),
        ],
    ),
    "technology-telecom": dict(
        slug="technology-telecom-events-turkey",
        title="Technology &amp; Telecom Events Turkey | Partner Meetings",
        cta="Planning a Technology or Telecom Event in Turkey?",
        nav="Technology &amp; Telecom",
        h1="Technology and Telecom Events in Turkey",
        description=("Partner meetings, technology events and offsites for telecom and tech companies in Antalya "
                     "and Belek: delivered projects, venues, budgets and planning notes."),
        answer=("We have delivered a business partners meeting for Türk Telekom at Rixos Sungate and a 5G technology "
                "event at Sueno Belek, and plan partner meetings, launches and offsites for technology and telecom "
                "companies in Antalya, Belek, Istanbul and Cappadocia."),
        formats=[
            ("Partner and channel meetings", "Meetings for business partners with stage, branding and staffing — "
             "such as the Türk Telekom Business Partners Meeting."),
            ("Technology showcases and launches", "Events built around a product or technology — such as the 5G "
             "technology event in Belek."),
            ("Team offsites and retreats", "Smaller leadership or team programmes; %s, or %s." % (
                DEST["cappadocia"][0] + " for " + DEST["cappadocia"][1], DEST["bodrum"][0] + " for " + DEST["bodrum"][1])),
        ],
        considerations=[
            "<strong>Demos need power and connectivity.</strong> List screens, demo stations and bandwidth needs in "
            "the brief; AV and staging are scoped with our <a href=\"/antalya-event-production/\">event production</a> team.",
            "<strong>Offsites need fewer rooms, more character.</strong> Cappadocia and Bodrum suit groups under "
            "100; Antalya and Belek suit larger partner meetings.",
            "<strong>Budget.</strong> " + COSTS,
        ],
        dests=["antalya", "belek", "cappadocia"],
        faq=[
            ("Have you run events for telecom and technology companies?",
             "Yes — the Türk Telekom Business Partners Meeting at Rixos Sungate and a 5G technology event at Sueno "
             "Belek. Each project page lists our scope."),
            ("Where can a tech company hold a team offsite in Turkey?",
             "Cappadocia for 15–100 guests in cave hotels, Bodrum for 15–80, or an Antalya or Belek resort for "
             "larger groups."),
            ("How much does a corporate offsite in Turkey cost?", COSTS.replace(
                '<a href="/event-costs/">Turkey event cost guide</a>', "Turkey event cost guide")),
        ],
    ),
}
