# -*- coding: utf-8 -*-
"""Copy for the two Sprint 4 planning guides (December 2026) and the verified 2027 trade-show dates.

Every figure is already published on the site: destination capacities and
airport times (destinations/*), budgets (/event-costs/, /incentive-travel-turkey/),
off-season windows (tools/off_season_data.py) and activities on the destination
pages. 2027 show dates were checked on the organisers' own sites on 7 December 2026.
"""

UPDATED_ISO, UPDATED_LABEL = "2026-12-07", "7 December 2026"

# Checked on the organiser's site (url) on 7 December 2026. None = not yet announced there.
SHOWS_2027 = [
    dict(name="ITB Berlin 2027", start="2027-03-16", end="2027-03-18", label="16 – 18 March 2027",
         city="Berlin, Germany", venue="Berlin Exhibition Grounds (Messe Berlin)", page="/events/itb-berlin-2026/",
         source="https://www.itb.com/en/", category="conferences", city_key="Berlin"),
    dict(name="IMEX Frankfurt 2027", start="2027-05-11", end="2027-05-13", label="11 – 13 May 2027",
         city="Frankfurt, Germany", venue="Messe Frankfurt", page="/events/imex-frankfurt/",
         source="https://www.imex-frankfurt.com/", category="mice", city_key="Frankfurt"),
    dict(name="World Travel Market (WTM) London 2027", start="2027-11-02", end="2027-11-04", label="2 – 4 November 2027",
         city="London, United Kingdom", venue="ExCeL London", page="/events/wtm-london-2026/",
         source="https://www.wtm.com/london/en-gb/visit.html", category="business-travel", city_key="London"),
    dict(name="IBTM World 2027", start=None, end=None, label="Dates not yet announced by the organiser",
         city="Barcelona, Spain", venue="Fira Barcelona Gran Via", page="/events/ibtm-world-2026/",
         source="https://www.ibtmworld.com/", category="mice", city_key="Barcelona"),
]

BUDGETS = [
    ("Antalya, 5-star all-inclusive resort", "4", "€500–750"),
    ("Antalya, with a gala dinner", "4", "€600–900"),
    ("Belek, 5-star all-inclusive resort", "4", "€600–950"),
    ("Cappadocia, cave hotel, balloon flight, valley dinner", "3", "€800–1,200"),
    ("Bodrum, boutique hotel, gulet day, gala", "4", "€700–1,200"),
]

RETREATS = dict(
    slug="corporate-retreats-team-building-turkey",
    title="Corporate Retreats &amp; Team Building in Turkey | Planning Guide",
    description=("Plan a corporate retreat or team-building trip in Turkey: where to go for your group size, "
                 "activities, per-person budgets and the best months."),
    h1="Corporate Retreats and Team Building in Turkey",
    crumb="Corporate Retreats &amp; Team Building",
    answer=("Turkey suits corporate retreats and team-building trips because short flights from Europe, "
            "all-inclusive resorts and distinctive destinations keep budgets predictable. Antalya and Belek take "
            "large company groups; Cappadocia suits 15–100 guests and Bodrum 15–80. Budgets run from about "
            "€500–750 per person for 4 nights in an Antalya resort, flights excluded."),
    destinations=[
        ("Antalya and Belek", "All-inclusive 5-star resorts with beaches and conference rooms; Belek resort meeting "
         "wings take 500–1,200 pax, 30–45 minutes from Antalya Airport.", "/destinations/antalya/"),
        ("Cappadocia", "Dawn balloon flights, cave hotels and valley treks — best for 15–100 guests.",
         "/destinations/cappadocia/"),
        ("Bodrum", "Gulet days on the Aegean and boutique hotels for 15–80 guests.", "/destinations/bodrum/"),
        ("Istanbul", "City, culture and dining — good for a short retreat combined with a meeting.",
         "/destinations/istanbul/"),
    ],
    formats=[
        ("Leadership offsite", "A small group, a meeting room and time away from the office — Cappadocia or Bodrum suit it."),
        ("Team-building trip", "A company or department with shared activities, dinners and free time — Antalya and Belek scale best."),
        ("Retreat with a meeting", "Workshops or a plenary in the morning and activities in the afternoon; room, AV and programme in one plan."),
        ("Celebration or gala night", "A company evening with stage, sound and catering, run by our event production team."),
    ],
    activities=[
        "<strong>Cappadocia:</strong> balloon flights at dawn (8–16 passengers per balloon, booked months ahead, with a "
        "backup morning for weather), guided valley treks, private cave dinners, pottery workshops and wine tasting in Göreme.",
        "<strong>Bodrum:</strong> a gulet day on the Aegean and boutique-hotel hospitality.",
        "<strong>Belek:</strong> golf incentives alongside resort conference wings.",
        "<strong>Anywhere:</strong> a gala or company evening with staging, sound and lighting — see the "
        "<a href=\"/production-showcase/\">production showcase</a>.",
    ],
    seasons=("The best months are April–June and September–November: warm, not hot, with better group availability "
             "than July and August, when published rates carry a 15–25% premium. In Cappadocia, balloon flights are "
             "most reliable in April–June and September–October; in winter we always plan a backup morning. For lower "
             "rates, see the <a href=\"/off-season-events-turkey/\">off-season windows</a> (December–February in "
             "Antalya, Belek and Cappadocia; October–April in Bodrum)."),
    faq=[
        ("How much does a corporate retreat in Turkey cost?",
         "About €500–750 per person for 4 nights in a 5-star all-inclusive Antalya resort, €600–900 with a gala "
         "dinner, €800–1,200 for 3 nights in Cappadocia and €700–1,200 for 4 nights in Bodrum — flights excluded, "
         "groups of 50–150 in shoulder season."),
        ("Where in Turkey suits a team-building trip for a large company?",
         "Antalya and Belek: all-inclusive resorts take large groups, Belek meeting wings hold 500–1,200 pax, and "
         "Antalya Airport has direct flights from across Europe."),
        ("Can a retreat include a meeting or workshop?",
         "Yes. We coordinate the meeting room, AV and the team-building programme in one plan."),
        ("Where can a tech company hold an offsite in Turkey?",
         "Cappadocia for 15–100 guests in cave hotels or Bodrum for 15–80; larger teams fit an Antalya or Belek resort."),
    ],
    related=[("/industries/technology-telecom-events-turkey/", "Technology &amp; Telecom Events"),
             ("/incentive-travel-turkey/", "Incentive Travel Turkey"),
             ("/corporate-events-turkey/", "Corporate Event Management Turkey"),
             ("/event-cost-calculator/", "Event Cost Calculator"),
             ("/off-season-events-turkey/", "Off-Season Events in Turkey")],
)

VENUES = dict(
    slug="antalya-conference-venues",
    title="Antalya Conference Venues | Capacities &amp; How to Choose",
    description=("Antalya and Belek conference venues by capacity — Antalya EXPO Center, resort ballrooms and "
                 "meeting wings — with airport times, budgets and how to choose."),
    h1="Antalya Conference Venues: Capacities and How to Choose",
    crumb="Antalya Conference Venues",
    answer=("Antalya's largest conference venue is the Antalya EXPO Center, which takes 2,500+ delegates in "
            "plenary. Resort ballrooms handle most corporate conferences: Titanic Mardan Palace up to 1,600 pax, "
            "Barut Lara 1,000 and Rixos Premium Antalya 800, with Belek resorts adding 700–1,200 each."),
    venues=[
        ("Antalya EXPO Center", "Antalya", "2,500+ (plenary)", "Congresses and the largest plenaries; hosted COP31 in November 2026"),
        ("Titanic Mardan Palace", "Antalya (Lara)", "1,600", "Resort conferences and galas"),
        ("Barut Lara", "Antalya (Lara)", "1,000", "Resort conferences"),
        ("Rixos Premium Antalya", "Antalya", "800", "Resort conferences"),
        ("Rixos Premium Belek", "Belek", "1,200", "Residential conferences, dealer meetings"),
        ("Cornelia Diamond Golf Resort", "Belek", "1,000", "Conferences with golf"),
        ("Regnum Carya Golf &amp; Spa", "Belek", "800", "Conferences with golf"),
        ("Gloria Golf Resort", "Belek", "700", "Conferences with golf"),
    ],
    choose=[
        "<strong>Over 1,600 delegates:</strong> Antalya EXPO Center, with delegates in several hotels and scheduled transfers.",
        "<strong>500–1,600 delegates:</strong> one resort ballroom in Lara or Belek keeps rooms, meals and sessions under one roof.",
        "<strong>Under 500:</strong> most 5-star resorts and city hotels fit; choose for breakout rooms and airport time.",
        "<strong>Airport time:</strong> Antalya city hotels are 15–30 minutes from Antalya Airport (AYT); Belek resorts 30–45 minutes.",
    ],
    projects=[("23rd-national-surgery-congress", "23rd National Surgery Congress"),
              ("vakifbank-management-summit-titanic-belek", "VakıfBank Management Summit"),
              ("eksim-holding-management-summit", "Eksim Holding Management Summit"),
              ("turkiye-is-bankasi-aktob-conference", "Türkiye İş Bankası AKTOB Conference"),
              ("cw-enerji-dealer-sales-meeting", "CW Enerji Dealer &amp; Sales Meeting")],
    faq=[
        ("What is the largest conference venue in Antalya?",
         "Antalya EXPO Center, with 2,500+ delegates in plenary configuration. It hosted COP31 in November 2026."),
        ("Which Antalya hotels have the largest conference rooms?",
         "Titanic Mardan Palace (1,600 pax), Barut Lara (1,000) and Rixos Premium Antalya (800); in Belek, Rixos "
         "Premium Belek (1,200), Cornelia Diamond (1,000), Regnum Carya (800) and Gloria Golf Resort (700)."),
        ("How far are Antalya conference hotels from the airport?",
         "Antalya city hotels are 15–30 minutes from Antalya Airport (AYT) and Belek resorts 30–45 minutes."),
        ("How much does a conference in Antalya cost?",
         "About €400–600 per person for a 3-night resort conference at a 5-star all-inclusive resort, flights "
         "excluded — see the Antalya event cost guide for line items."),
    ],
    related=[("/services/meetings-conferences/", "Conference Organizer Turkey"),
             ("/antalya-event-production/", "Event Production &amp; AV Rental Antalya"),
             ("/antalya-airport-transfers-group-transport/", "Antalya Airport Transfers"),
             ("/event-costs/antalya/", "Antalya Event Costs"),
             ("/destinations/belek/", "DMC Belek")],
)
