# -*- coding: utf-8 -*-
"""Business & Trade Travel pilot: Izmir and the Aegean olive-oil sector (December 2026).

Single source for tools/business_travel_build.py and tests/test_business_travel_pages.py.

Rules for this copy:
- No claimed partnerships, agreements, clients or delivered trade projects: the
  category is new. Producer and institution names appear only as public places
  or as cited public examples, never as "our partners".
- No prices or capacities that are not published elsewhere on the site.
- Every outside fact (dates, places) is cited in SOURCES and was read on the
  source page itself. The GoTürkiye olive-route page could not be read, so it is
  not cited.
"""

UPDATED_ISO, UPDATED_LABEL = "2026-12-09", "9 December 2026"

HUB = "business-travel"

SOURCES = {
    "oasis": ("CIHEAM Bari, “CIHEAM Bari Participated in the Third OASIS Study Visit in Izmir”",
              "https://www.iamb.ciheam.org/news-events/ciheam-bari-participated-in-the-third-oasis-study-visit-in-izmir"),
    "olivtech": ("Olivtech – Olive, Olive Oil, Dairy Products, Wine and Technologies Expo (İZFAŞ)",
                 "https://olivtech.izfas.com.tr/en"),
    "kostem": ("Visit İzmir, “Köstem Olive Oil Museum”", "https://www.visitizmir.org/en/destinasyon/13402"),
}

OASIS = ("In April 2026 the Izmir Commodity Exchange and the Izmir Agricultural Technology Center hosted a study "
         "visit of the EU-funded OASIS project for olive and olive-oil companies from Italy, Spain and Türkiye. "
         "Over four days the group saw the Olive Research Institute and its gene bank, an olive-oil extraction "
         "technology company, producers in Izmir and Aydın, the Köstem Olive Oil Museum and a winery, and ended at "
         "the Olivtech fair.")

OLIVTECH = ("Olivtech, the international olive, olive oil, dairy, wine and technologies expo, is organised by "
            "İZFAŞ at the Fuar İzmir exhibition centre; the 2026 edition ran from 30 April to 2 May.")

KOSTEM = ("The Köstem Olive Oil Museum near Urla, open since November 2017, combines a museum of olive-oil "
          "technology and soap making with a working olive-oil factory and a collection of Anatolian olive "
          "varieties.")

REPLY = "We reply within 1 business day."

PAGES = {
    "hub": dict(
        path="business-travel",
        nav="Business &amp; Trade Travel",
        crumb="Business &amp; Trade Travel",
        page_type="business-travel",
        title="Business &amp; Trade Travel Turkey | Buyer &amp; Sourcing Visits",
        description=("Buyer visits, producer meetings, B2B days and technical study tours in Türkiye for "
                     "importers, distributors and trade delegations. Pilot: Aegean olive oil."),
        h1="Business and Trade Travel in Türkiye",
        answer=("We organise the travel side of doing business in Türkiye: buyer and sourcing visits, producer and "
                "factory visits, B2B meeting days, technical study tours and trade-delegation programmes. The first "
                "sector we are building this around is Aegean olive and olive oil, based in Izmir."),
        sections=[
            ("Who It Is For", "cards", [
                ("Importers and distributors", "Buyers who want to meet producers in person, see production and "
                 "taste before they order."),
                ("Purchasing and category managers", "Retail and food-service teams comparing suppliers and "
                 "checking quality and capacity on site."),
                ("Trade delegations", "Chambers of commerce, sector associations and trade-promotion bodies bringing "
                 "a group of companies to Türkiye."),
                ("Study tours", "Universities, research groups and professional bodies on technical visits."),
            ]),
            ("What We Organise", "list", [
                "<strong>Programme design:</strong> a day-by-day plan built around the visits you need, with travel "
                "times between production areas worked out in advance.",
                "<strong>Visit requests:</strong> we contact producers, plants and institutions on your behalf and "
                "confirm what each visit includes. Hosts decide whether and when they receive a group.",
                "<strong>B2B meeting days:</strong> meeting rooms in the hotel or a business venue, a schedule of "
                "appointments and interpreters.",
                "<strong>Logistics:</strong> airport transfers, vehicles with drivers for producer days, hotels and "
                "meals — the same <a href=\"/services/ground-handling/\">ground handling</a> and "
                "<a href=\"/services/transportation-logistics/\">transport</a> we run for corporate groups.",
                "<strong>Hosting:</strong> a welcome dinner, a cultural afternoon or a tasting for the group or for "
                "the suppliers you invite.",
            ]),
            ("How It Works", "steps", [
                ("Brief", "Who travels, the products or suppliers you want to see, dates and what a successful "
                 "trip looks like."),
                ("Proposal", "A programme with visit types, a route and a budget, showing which visits still need "
                 "the host's confirmation."),
                ("Confirmation", "We request and confirm the visits, book travel and meetings, and send the final "
                 "programme."),
                ("On the ground", "A coordinator travels with the group; afterwards we can arrange follow-up "
                 "visits."),
            ]),
            ("Pilot Sector: Aegean Olive and Olive Oil", "html",
             "<p>The Aegean region around Izmir is one of Türkiye's main olive-growing areas, with producers, mills, "
             "research institutes and an annual sector fair within reach of one airport. Two programmes start "
             "here:</p><ul><li><a href=\"/business-travel/olive-oil-sourcing-visits/\">Olive Oil Sourcing Visits</a>"
             " — buying trips for importers and distributors.</li><li><a href=\"/experiences/aegean-olive-oil-tours/\">"
             "Aegean Olive Oil Experiences</a> — premium tastings, harvest days and gastronomy for incentive and VIP "
             "groups.</li></ul><p>For other sectors we plan trade and sourcing visits on request: tell us the "
             "sector and the region in the brief.</p>"),
        ],
        faq=[
            ("Do you sell products or act as a sourcing agent?",
             "No. We organise the trip: programme, visit requests, meetings, transport, hotels and hosting. "
             "Commercial terms are agreed directly between you and the suppliers you meet."),
            ("Can you arrange meetings with specific producers?",
             "Yes, we request them on your behalf. Each host decides whether and when it receives a visit, so the "
             "proposal shows which visits are confirmed and which are still requests."),
            ("Which sectors do you cover?",
             "Olive and olive oil in the Aegean region is the first programme. Other sectors are planned on request "
             "after we have checked who can host the visits."),
        ],
        related=[("Izmir DMC", "/destinations/izmir/"), ("Corporate Events Turkey", "/corporate-events-turkey/"),
                 ("Group Travel Turkey", "/group-travel-turkey/"), ("Ground Handling", "/services/ground-handling/")],
        cta="Planning a Buyer Visit or Trade Delegation?",
    ),
    "sourcing": dict(
        path="business-travel/olive-oil-sourcing-visits",
        nav="Olive Oil Sourcing Visits",
        crumb="Olive Oil Sourcing Visits",
        page_type="business-travel",
        title="Olive Oil Sourcing Visits Turkey | Aegean Buyer Trips",
        description=("Buyer trips to Aegean olive-oil producers for importers and distributors: producer and mill "
                     "visits, tastings, B2B meetings and interpreters from Izmir."),
        h1="Olive Oil Sourcing Visits in the Aegean",
        answer=("For importers, distributors and buyers looking for Turkish olive oil, we organise sourcing trips "
                "around Izmir: visits to producers and mills, tastings, B2B meetings with the suppliers you "
                "shortlist, interpreters, transport and hotels. You choose who you meet; we make the trip work."),
        sections=[
            ("What a Sourcing Visit Includes", "cards", [
                ("Producer and mill visits", "Groves, harvest and pressing, bottling and storage — the visits are "
                 "requested from each host and confirmed before you travel."),
                ("Tasting sessions", "Comparative tastings at producers or in a hotel meeting room, with samples you "
                 "ask suppliers to bring."),
                ("B2B meeting day", "A room, a timed schedule of supplier meetings and an interpreter, so you see "
                 "several suppliers in one day."),
                ("Institutions and the fair", "Where useful, a visit to a research institute or museum, or a day at "
                 "the Olivtech fair if your dates match."),
            ]),
            ("Sample Three-Day Programme", "list", [
                "<strong>Day 1 — Izmir:</strong> arrival at Izmir Adnan Menderes Airport (ADB), transfer, briefing "
                "with your coordinator and interpreter, welcome dinner.",
                "<strong>Day 2 — Producers:</strong> two or three producer or mill visits in one production area, "
                "tasting at the last stop, evening free for notes.",
                "<strong>Day 3 — Meetings:</strong> B2B meeting day in Izmir with the suppliers you shortlisted, or a "
                "second producer area; departure or an extra day.",
                "The route depends on which hosts confirm; we keep driving time between visits realistic and send "
                "the final programme before you book flights.",
            ]),
            ("When to Go", "html",
             "<p>Olive harvest and pressing in the Aegean usually run from autumn into winter, which is the time to "
             "see production. Spring suits meetings and the fair: " + OLIVTECH + " Tell us your dates and we will "
             "say what can be seen then.</p>"),
            ("A Public Example from Izmir", "html",
             "<p>" + OASIS + " It shows the kind of programme the region can host for a sector group. We were not "
             "involved in it; we cite it as an example.</p>"),
            ("What to Put in the Brief", "list", [
                "Who travels and their roles (buyer, quality, management).",
                "Product type and volumes you are looking for, and any certificates or packaging you need.",
                "Suppliers you already know and want to meet, and whether we should request others.",
                "Dates, languages and whether you want a tasting set up with samples.",
            ]),
        ],
        faq=[
            ("Do you recommend or select suppliers?",
             "No. You decide which suppliers to meet. We request the visits and meetings you ask for and tell you "
             "which hosts have confirmed. Commercial terms are agreed directly between you and the supplier."),
            ("How long should an olive-oil sourcing trip be?",
             "Three days in the region is a practical minimum: one day to arrive and brief, one producer day and one "
             "meeting day. Add a day per extra production area."),
            ("When is the best time to visit olive-oil producers in Türkiye?",
             "Autumn into winter to see harvest and pressing; spring for meetings and the Olivtech fair in Izmir."),
            ("Can you provide interpreters?",
             "Yes. We arrange interpreters for producer visits and meeting days in the languages you need."),
        ],
        related=[("Business & Trade Travel", "/business-travel/"), ("Izmir DMC", "/destinations/izmir/"),
                 ("Aegean Olive Oil Experiences", "/experiences/aegean-olive-oil-tours/"),
                 ("Transportation & Logistics", "/services/transportation-logistics/")],
        sources=["oasis", "olivtech"],
        cta="Planning an Olive Oil Buying Trip?",
    ),
    "experiences": dict(
        path="experiences/aegean-olive-oil-tours",
        nav="Aegean Olive Oil Experiences",
        crumb="Aegean Olive Oil Experiences",
        page_type="experience",
        title="Aegean Olive Oil Experiences | Private Tastings, Izmir",
        description=("Private olive-oil tastings, harvest days and chef-led Aegean dinners around Izmir for "
                     "incentive groups, VIP guests and corporate hospitality."),
        h1="Aegean Olive Oil Experiences for Groups",
        answer=("Private olive-oil experiences around Izmir for incentive groups, VIP guests and corporate "
                "hospitality: meeting small producers, guided tastings, a harvest morning in the groves and "
                "chef-led Aegean dinners. Built into a wider programme, not sold as a standard tour."),
        sections=[
            ("Experiences We Can Build In", "cards", [
                ("Meet the producer", "A small family or boutique producer shows the grove and the mill and talks "
                 "about how the oil is made."),
                ("Guided tasting", "A comparative tasting led by an expert, at a producer or as a private session in "
                 "your hotel."),
                ("Harvest morning", "In season, guests pick olives with the producer and follow the fruit to the "
                 "press."),
                ("Chef-led Aegean dinner", "A dinner built around olive oil and Aegean produce, at a vineyard, a "
                 "village house or a private venue."),
                ("Museum visit", KOSTEM),
            ]),
            ("Where It Fits", "list", [
                "<strong>Incentive trips:</strong> one experience day in an Izmir or Aegean programme — see "
                "<a href=\"/incentive-travel-turkey/\">incentive travel in Turkey</a>.",
                "<strong>VIP and client hospitality:</strong> a private tasting or dinner for a small group.",
                "<strong>Conference partner programmes:</strong> a half-day for accompanying persons or speakers.",
                "<strong>Food and retail teams:</strong> combined with an "
                "<a href=\"/business-travel/olive-oil-sourcing-visits/\">olive oil sourcing visit</a>.",
            ]),
            ("Season and Group Size", "html",
             "<p>Harvest experiences depend on the season, usually autumn into winter; tastings, producer visits and "
             "dinners work year-round. Small producers suit small groups; for larger groups we split guests across "
             "hosts or bring the tasting to the hotel. Each host confirms what it can offer for your dates.</p>"),
        ],
        faq=[
            ("Is this a standard olive-oil tour?",
             "No. Each experience is arranged privately for your group and built into your programme; we confirm "
             "the hosts and content for your dates."),
            ("Can large incentive groups do an olive-oil experience?",
             "Yes, by splitting the group across several hosts or by holding the tasting and dinner at the hotel "
             "with producers invited."),
            ("When can guests join the olive harvest?",
             "Harvest usually runs from autumn into winter; outside the season we plan tastings, producer visits and "
             "dinners instead."),
        ],
        related=[("Izmir DMC", "/destinations/izmir/"), ("Incentive Travel Turkey", "/incentive-travel-turkey/"),
                 ("Olive Oil Sourcing Visits", "/business-travel/olive-oil-sourcing-visits/"),
                 ("Incentive Programs", "/services/incentive-programs/")],
        sources=["kostem"],
        cta="Planning an Aegean Incentive or VIP Programme?",
    ),
    "izmir": dict(
        path="destinations/izmir",
        nav="Izmir",
        crumb="Izmir",
        page_type="destination",
        title="DMC Izmir | Business Travel, MICE &amp; Aegean Programmes",
        description=("DMC Izmir: trade and buyer visits, producer meetings, corporate groups, incentives and "
                     "gastronomy on the Aegean coast, with ground handling from Izmir Airport."),
        h1="Izmir DMC: Business Travel, MICE and Aegean Programmes",
        answer=("Izmir is Türkiye's main Aegean city and a business and trade destination as much as a leisure "
                "one. We plan trade and buyer visits, producer and technical visits, corporate meetings, incentive "
                "programmes and Aegean gastronomy experiences, with ground handling from Izmir Adnan Menderes "
                "Airport (ADB)."),
        sections=[
            ("Why Izmir", "list", [
                "<strong>A business city:</strong> Izmir is a port and trade centre with an exhibition centre, Fuar "
                "İzmir, that hosts sector fairs such as Olivtech.",
                "<strong>Production on the doorstep:</strong> olive, olive-oil, wine and food producers in the "
                "surrounding Aegean region can be visited on day trips.",
                "<strong>Culture and coast:</strong> Ephesus and the Urla, Çeşme and Alaçatı peninsula for cultural "
                "and leisure days in the same programme.",
                "<strong>A different profile:</strong> Antalya is the place for large resort conferences; Izmir "
                "suits trade visits, technical tours and smaller corporate and incentive groups.",
            ]),
            ("What We Organise in Izmir", "cards", [
                ("Trade and buyer visits", "Producer and factory visits, B2B meeting days and interpreters — see "
                 "<a href=\"/business-travel/\">Business &amp; Trade Travel</a>."),
                ("Olive oil sourcing visits", "Buying trips for importers and distributors — see "
                 "<a href=\"/business-travel/olive-oil-sourcing-visits/\">Olive Oil Sourcing Visits</a>."),
                ("Gastronomy experiences", "Tastings, harvest days and chef-led dinners — see "
                 "<a href=\"/experiences/aegean-olive-oil-tours/\">Aegean Olive Oil Experiences</a>."),
                ("Corporate meetings and incentives", "Hotel meetings, incentive days and hosted dinners — see "
                 "<a href=\"/mice-turkey/\">MICE Turkey</a>."),
                ("Ground handling", "Airport meet-and-greet, transfers, coaches and guides — see "
                 "<a href=\"/services/ground-handling/\">ground handling</a>."),
            ]),
            ("Olive and Olive Oil Around Izmir", "html",
             "<p>" + OASIS + "</p><p>" + KOSTEM + "</p><p>" + OLIVTECH + "</p>"),
            ("Planning Notes", "list", [
                "Producer visits are requested from each host and confirmed before travel; harvest and pressing are "
                "usually seen from autumn into winter.",
                "Trade-fair dates fill central hotels; check the Fuar İzmir calendar against your dates.",
                "For groups that also want a large resort programme, combine Izmir with "
                "<a href=\"/destinations/bodrum/\">Bodrum</a> or <a href=\"/destinations/antalya/\">Antalya</a>.",
            ]),
        ],
        faq=[
            ("Do you offer DMC services in Izmir?",
             "Yes: programme design, visit requests, meetings, hotels, transfers, guides and hosting for trade, "
             "corporate and incentive groups, with ground handling from Izmir Adnan Menderes Airport (ADB)."),
            ("Is Izmir a good destination for business and trade visits?",
             "Yes. Izmir combines an exhibition centre and port economy with Aegean producers within day-trip "
             "range, which suits buyer visits, technical tours and trade delegations."),
            ("Can you combine Izmir with other destinations?",
             "Yes. Ephesus and the Urla–Çeşme peninsula fit into an Izmir programme, and groups can continue to "
             "Bodrum, Antalya or Istanbul."),
        ],
        related=[("Business & Trade Travel", "/business-travel/"), ("Destinations", "/destinations/"),
                 ("MICE Turkey", "/mice-turkey/"), ("Incentive Travel Turkey", "/incentive-travel-turkey/")],
        sources=["oasis", "kostem", "olivtech"],
        cta="Planning a Programme in Izmir?",
    ),
}

# Header navigation (English pages): new group plus Izmir under Destinations.
NAV_GROUP = [("Business &amp; Trade Overview", "/business-travel/"),
             ("Olive Oil Sourcing Visits", "/business-travel/olive-oil-sourcing-visits/"),
             ("Aegean Olive Oil Experiences", "/experiences/aegean-olive-oil-tours/"),
             ("Izmir", "/destinations/izmir/")]
