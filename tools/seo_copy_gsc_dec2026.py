#!/usr/bin/env python3
"""On-page copy changes from Google Search Console (Sep–Dec 2026, English site).

The UK is the largest market by impressions (4,378 in three months) but the
core pages sit at positions 50–70. Queries Google already shows us for, with
3-month impressions and average position:

  event production turkey 242 (47), dmc turkey 194 (72), destination management
  company antalya 160 (54), corporate events turkey 152 (64), conference
  organizer turkey 145 (54), destination management company turkey 141 (72),
  dmc cappadocia 130 (37), antalya dmc 123 (52), corporate events antalya 118
  (61), event production antalya 108 (38), corporate event planner turkey 105
  (52), corporate event management turkey 99 (60), corporate event company
  turkey 97 (60), conference organizer antalya 92 (66), corporate event
  management cappadocia 70 (46), event management bodrum 47, conference
  organizer bodrum 50 (40).

Titles, H1s and H2s are aligned with those wordings; the Antalya page gains a
corporate-events section. Same rules as seo_copy_dec2026.py: each change
matches exactly once (titles/descriptions: every occurrence) and an applied
change is skipped. Usage: python3 tools/seo_copy_gsc_dec2026.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ANTALYA_SECTION = """    <section class="page-section" id="corporate-events-antalya">
      <h2>Corporate Events and Event Management in Antalya</h2>
      <p>As a local event management company in Antalya we plan and run corporate events for international agencies and companies: product launches, dealer meetings, award galas, management summits and incentive dinners in the resorts of Lara and Belek, in the old town of Kaleiçi and at private venues along the coast.</p>
      <p>One team covers venue sourcing, <a href="/antalya-event-production/">event production and AV</a>, guest transfers, registration and on-site coordination, so the planner works with one contact instead of separate suppliers. Indicative budgets by format are on <a href="/event-costs/antalya/">Antalya event costs</a>; formats and planning steps are on <a href="/corporate-events-turkey/">corporate events in Turkey</a>.</p>
    </section>

    <!-- project-cards:begin -->"""

# (page, old, new, replace_all)
CHANGES = [
    # ---- Corporate events: planner / management company wording
    ("corporate-events-turkey", "Corporate Event Management Turkey | Planning &amp; Production",
     "Corporate Events Turkey | Event Planner &amp; Management Company", True),
    ("corporate-events-turkey", "Corporate event management in Turkey: planning, venues, production and on-site coordination in Istanbul, Antalya and Belek for launches, galas and retreats.",
     "Corporate event planner and management company in Turkey: venues, production and on-site coordination in Istanbul, Antalya, Bodrum and Cappadocia.", True),
    ("corporate-events-turkey", "<h1>Corporate Event Management in Turkey</h1>",
     "<h1>Corporate Events in Turkey: Event Planning &amp; Management Company</h1>", False),
    ("corporate-events-turkey", ">Turkey Destinations for Corporate Events<",
     ">Corporate Event Management in Antalya, Istanbul, Cappadocia &amp; Bodrum<", True),

    # ---- Event production: "company" wording, city H2
    ("services/event-production", "Event Production Turkey | Stage, AV, LED &amp; Technical Production",
     "Event Production Turkey | Event Production Company, AV &amp; Stage", True),
    ("services/event-production", ">Event Production Across Turkey<",
     ">Event Production in Antalya, Istanbul, Cappadocia &amp; Bodrum<", True),
    ("services/event-production", ">Why Use a Local Event Production Partner in Turkey?<",
     ">Why Use a Local Event Production Company in Turkey?<", True),

    # ---- Meetings & conferences: "conference organizer" (the searched spelling)
    ("services/meetings-conferences", "Meetings &amp; Conferences Turkey | Planning &amp; DMC Support",
     "Conference Organizer Turkey | Meeting &amp; Conference Planning", True),
    ("services/meetings-conferences", "Meeting and conference planning in Turkey for agencies and corporate groups, covering venues, hotels, transport, AV and local DMC execution.",
     "Conference organizer in Turkey for agencies and corporate groups: meeting and conference planning, venues, hotels, transport, AV and on-site execution.", True),
    ("services/meetings-conferences", "<h1>Meeting &amp; Conference Planning in Turkey</h1>",
     "<h1>Conference Organizer in Turkey: Meeting &amp; Conference Planning</h1>", False),
    ("services/meetings-conferences", "-in-turkey\">Meeting &amp; Conference Planning in Turkey</",
     "-in-turkey\">Local Conference Organizer and DMC Support</", True),

    # ---- Antalya: events + conference organiser wording, new section
    ("destinations/antalya", "DMC Antalya | Destination Management Company for MICE",
     "DMC Antalya | Destination Management Company, Events &amp; MICE", True),
    ("destinations/antalya", "<h2>MICE Antalya: Conference and Exhibition Services</h2>",
     "<h2>MICE Antalya: Conference Organizer and Exhibition Services</h2>", False),
    ("destinations/antalya", "    <!-- project-cards:begin -->", ANTALYA_SECTION, False),

    # ---- Cappadocia and Bodrum: corporate event management / conference organiser
    ("destinations/cappadocia", "DMC Cappadocia | Incentive &amp; Group Programmes",
     "DMC Cappadocia | Incentives, Corporate Events &amp; Groups", True),
    ("destinations/cappadocia", "<h2>Corporate Events in Cappadocia: What Fits</h2>",
     "<h2>Corporate Event Management in Cappadocia: What Fits</h2>", False),
    ("destinations/bodrum", "<h2>Corporate Events and Conferences in Bodrum</h2>",
     "<h2>Corporate Event Management and Conference Organizer in Bodrum</h2>", False),
]


def main():
    applied = skipped = 0
    for page, old, new, replace_all in CHANGES:
        path = os.path.join(ROOT, page, "index.html")
        with open(path, encoding="utf-8") as handle:
            html = handle.read()
        marker = new.strip().splitlines()[1] if new is ANTALYA_SECTION else new
        if marker in html:
            skipped += 1
            continue
        count = html.count(old)
        if count == 0 or (count > 1 and not replace_all):
            raise SystemExit("%s: %d matches for %r" % (page, count, old[:70]))
        html = html.replace(old, new)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(html)
        applied += 1
    print("applied %d, already applied %d" % (applied, skipped))


if __name__ == "__main__":
    main()
