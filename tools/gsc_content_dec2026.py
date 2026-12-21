#!/usr/bin/env python3
"""Content for queries already ranking 6–30 (Search Console export of 21 December 2026).

Search Console, last 3 months to 20 Dec 2026 (position in brackets):
  sound and lighting rental antalya (6), stage production antalya (12), conference av antalya (18),
  av rental antalya (22), technical event production antalya (24), conference equipment rental
  antalya (27), event technology rental antalya (27)          -> /antalya-event-production/
  antalya incentive travel (18), turkey incentive travel (21), istanbul incentive trip (21),
  cappadocia incentive travel (22), incentive events turkey (23) -> /incentive-travel-turkey/
  dmc bodrum (16), bodrum incentive travel (12), bodrum conference organizer (26),
  mice services bodrum (27)                                    -> /destinations/bodrum/
  event production cappadocia (11), dmc cappadocia (44)        -> /destinations/cappadocia/

Titles were tuned in Sprint 1 (tools/gsc_quickwins.py); this adds depth. No new claims: every
price, capacity and time below is already published on the site (the AV hire table on
/antalya-event-production/, /event-costs/, the destination pages) and each block links to it.

Each page gets one section (between <!-- gsc-content-dec2026:begin/end -->) and FAQ items
(between <!-- gsc-faq-dec2026:begin/end --> inside the visible FAQ list, plus the same questions
in the page's FAQPage JSON-LD). Re-running is a no-op.

Usage: python3 tools/gsc_content_dec2026.py
"""

import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BEGIN, END = "<!-- gsc-content-dec2026:begin -->", "<!-- gsc-content-dec2026:end -->"
FBEGIN, FEND = "<!-- gsc-faq-dec2026:begin -->", "<!-- gsc-faq-dec2026:end -->"
ENRICH_END = "<!-- destination-enrich:end -->"


def section(sid, heading, body):
    return ('    <section class="page-section" id="%s">\n      <h2>%s</h2>\n%s\n    </section>\n'
            % (sid, heading, body))


AV = section("sound-lighting-stage-antalya", "Sound and Lighting Rental, Stage Production and Event Technology in Antalya", """\
      <p>Most requests we receive in Antalya fall into one of four groups. The day rates below come from the AV hire rate guide above; multi-day conference hire is quoted as a period rate.</p>
      <h3>Sound and lighting rental</h3>
      <p>A PA for a small room (up to 50 guests) is about €150–€300 a day, a medium room (50–200 guests) €300–€600 with mixing and microphone inputs. Wireless handheld or lapel microphones are €60–€120 each, and a basic lighting rig for a stage or stand wash €200–€400. Atmospheric and architectural lighting for a gala is quoted on a plan of the room.</p>
      <h3>Stage production</h3>
      <p>Stages, risers, backdrops, lecterns and panel setups are sized to the room, then combined with sound, screens and lighting under one production plan, with crew for build, rehearsal, the live event and derig. See <a href="/services/event-production/">event production</a> for larger shows.</p>
      <h3>Conference AV packages by room size</h3>
      <div class="table-scroll"><table class="data-table"><thead><tr><th>Room</th><th>Typical kit</th><th>Day-rate items from the rate guide</th></tr></thead><tbody>
      <tr><td>Meeting room or breakout</td><td>Projector and screen or a 65–75″ monitor, small PA, wireless microphones</td><td>Projector + screen €150–€350; monitor €120–€220; small PA €150–€300</td></tr>
      <tr><td>Session for 50–200 guests</td><td>LED wall or projection, medium PA, panel table microphones, operator</td><td>Medium PA €300–€600; panel microphones €180–€320; technician €250–€450</td></tr>
      <tr><td>Gala dinner or awards night</td><td>Stage, LED wall, PA, lighting rig, technicians</td><td>LED wall €180–€350 per m²; lighting rig €200–€400; technician €250–€450</td></tr>
      </tbody></table></div>
      <h3>Technical event production and event technology rental</h3>
      <p>For equipment-only hire we deliver, install, test and collect within the Antalya hotel and venue area (Aksu, Lara, Kundu, Belek and the city centre). When the event needs a running order, cue calling and speaker handling, the same kit is run as technical production with our crew.</p>""")

AV_FAQ = [
    ("How much does conference AV rental cost in Antalya?",
     "From the day rates on this page: a projector with screen is about €150–€350, a medium-room PA €300–€600, "
     "panel table microphones €180–€320 and a technician €250–€450 a day. Equipment that stays in place for a "
     "multi-day conference is quoted at a lower period rate."),
    ("Can you rent sound and lighting for a gala dinner in Antalya?",
     "Yes. PA systems, wireless microphones and lighting rigs are available as rental with technicians; gala "
     "lighting beyond a basic rig (€200–€400 a day) is quoted on a plan of the room."),
    ("Do you provide stage production in Antalya?",
     "Yes: stages, risers, backdrops and lecterns sized to the room, combined with sound, screens, lighting and "
     "crew for build, rehearsal, the live event and derig."),
]

INCENTIVE = section("incentive-istanbul-cappadocia-bodrum", "Incentive Trips in Istanbul, Cappadocia and Bodrum", """\
      <p>Antalya and Belek cover most large incentive groups (see above). The other three destinations suit a different kind of reward trip:</p>
      <h3>Istanbul incentive trips</h3>
      <p>A city reward: Bosphorus dinners, historic-peninsula visits and a business day in one programme. Best in April–June and September–October; city hotels suit groups of about 30–300. For a 100-person, 3-night programme in a 5-star city hotel, the <a href="/event-costs/istanbul/">Istanbul event cost guide</a> gives about €150,000–€210,000. See <a href="/destinations/istanbul/">DMC Istanbul</a>.</p>
      <h3>Cappadocia incentive travel</h3>
      <p>An experience reward for 15–100 guests (up to about 150 across several cave hotels): balloon flights (about €180–250 per person), valley walks and private cave dinners. A 3-night cave-hotel incentive is about €800–1,200 per person in April–June and September–October. See <a href="/destinations/cappadocia/">DMC Cappadocia</a>.</p>
      <h3>Bodrum incentive travel</h3>
      <p>A premium, small-group reward for 15–80 guests: gulet days, Bodrum Castle evenings and boutique or luxury resorts. A 4-night shoulder-season incentive is about €700–1,200 per person. See <a href="/destinations/bodrum/">DMC Bodrum</a>.</p>""")

INCENTIVE_FAQ = [
    ("Which Turkish destination suits which incentive trip?",
     "Antalya and Belek for large resort groups, Istanbul for a city reward with a business day, Cappadocia for "
     "an experience-led trip for 15–100 guests, and Bodrum for premium small groups of 15–80."),
    ("How much does an incentive trip to Turkey cost per person?",
     "Indicative ranges on this site: Antalya €500–750 and Belek €600–950 for 4 nights all-inclusive, Cappadocia "
     "€800–1,200 for 3 nights, Bodrum €700–1,200 for 4 nights; flights excluded."),
]

BODRUM = section("bodrum-incentive-mice", "Bodrum Incentive Travel and MICE Services", """\
      <p>Bodrum is a destination for premium incentives and executive meetings rather than large congresses. What we organise there:</p>
      <ul>
        <li><strong>Incentive programmes:</strong> gulet charters (8–40 guests per vessel, flotillas up to 80), Aegean island days, a private Bodrum Castle evening and boutique or luxury resorts on the peninsula.</li>
        <li><strong>Meetings and conferences:</strong> boardroom and executive sessions in hotel meeting rooms, with branded staging and AV scoped to the room.</li>
        <li><strong>Gala and hosted evenings:</strong> castle, terrace and beachfront venues with décor, AV and live entertainment.</li>
        <li><strong>Ground handling:</strong> arrivals at Milas-Bodrum Airport (BJV, 30–45 minutes), group transfers and daily logistics across the peninsula.</li>
      </ul>
      <p>Group size: 15–80 guests, up to about 120 across several properties. For plenary conferences beyond that, Antalya or Istanbul fit better, with Bodrum as a post-conference incentive. See <a href="/incentive-travel-turkey/">incentive travel in Turkey</a> and the <a href="/event-costs/">event cost guide</a>.</p>""")

BODRUM_FAQ = [
    ("Do you offer MICE services in Bodrum?",
     "Yes: incentive programmes, executive meetings, gala evenings and ground handling for groups of 15–80 "
     "guests (up to about 120 across several properties). Larger plenary conferences fit Antalya or Istanbul better."),
]

CAPPADOCIA = section("event-production-cappadocia", "Event Production in Cappadocia", """\
      <p>Events in Cappadocia are small and atmospheric rather than large-scale, and production is planned around the venue:</p>
      <ul>
        <li><strong>Cave restaurant galas</strong> for 40–100 guests, with lighting, ambient sound and décor fitted to the cave.</li>
        <li><strong>Open-air valley evenings</strong> and sunset dinners, and terrace receptions at boutique hotels.</li>
        <li><strong>Meetings</strong> for 10–30 people in cave-hotel meeting rooms, with branded backdrops and presentation AV.</li>
      </ul>
      <p>Plan for the setting: there is no convention centre for plenaries of 100+, narrow valley roads limit large coaches and kit sizes, and outdoor programmes need a weather back-up. Staging, sound and lighting are scoped to each venue by the same team that runs <a href="/antalya-event-production/">event production and AV rental in Antalya</a>.</p>""")

CAPPADOCIA_FAQ = [
    ("Can you produce events in Cappadocia?",
     "Yes: cave restaurant galas for 40–100 guests, open-air valley dinners and small meetings in cave hotels, "
     "with lighting, sound, décor and branded backdrops scoped to each venue."),
]

PAGES = {
    "antalya-event-production": (AV, AV_FAQ, "<h2>Productions We Have Delivered in Antalya</h2>"),
    "incentive-travel-turkey": (INCENTIVE, INCENTIVE_FAQ, None),
    "destinations/bodrum": (BODRUM, BODRUM_FAQ, None),
    "destinations/cappadocia": (CAPPADOCIA, CAPPADOCIA_FAQ, None),
}


# The guide competed with /incentive-travel-turkey/ for "turkey incentive travel" (guide at 21, service page
# at 60): its title now leads with the cost comparison, and its lede links the service page.
GUIDE = "insights/incentive-travel-turkey-destination-guide"
GUIDE_LEDE_END = "includes the seasonal guide agencies need to brief clients."
GUIDE_EDITS = [
    ("<title>Turkey Incentive Travel 2026: Costs vs Spain, Portugal &amp; UAE</title>",
     "<title>Incentive Destination Costs 2026: Turkey vs Spain, Portugal &amp; UAE</title>"),
    (GUIDE_LEDE_END + "</p>",
     GUIDE_LEDE_END + ' To plan and run a programme, see <a href="/incentive-travel-turkey/">incentive travel in '
     "Turkey</a>.</p>"),
]


def strip(text, begin, end):
    return re.sub(r"[ \t]*" + re.escape(begin) + r".*?" + re.escape(end) + r"\n?", "", text, flags=re.S)


def place_section(text, block, anchor):
    """After the destination-enrich block when there is one, else before the section holding anchor."""
    if anchor is None:
        at = text.index(ENRICH_END) + len(ENRICH_END) + 1
    else:
        idx = text.index(anchor)
        at = text.rfind("\n", 0, text.rfind("<section", 0, idx)) + 1
    return text[:at] + "    " + BEGIN + "\n" + block + "    " + END + "\n" + text[at:]


def place_faq(text, faqs):
    """Append visible FAQ items at the end of the page's FAQ list."""
    start = text.index('<div class="faq-list">')
    depth, i = 0, start
    for m in re.finditer(r"<div\b|</div>", text[start:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            i = start + m.start()
            break
    items = "".join('<div class="faq-item"><h3>%s</h3><p>%s</p></div>' % (html.escape(q, False), html.escape(a, False))
                    for q, a in faqs)
    return text[:i] + FBEGIN + items + FEND + text[i:]


def patch_schema(text, faqs):
    names = {q for q, _ in faqs}

    def fix(m):
        raw = m.group(2)
        if '"FAQPage"' not in raw:
            return m.group(0)
        data = json.loads(raw)
        data["mainEntity"] = [q for q in data["mainEntity"] if q.get("name") not in names] + [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
        out = json.dumps(data, ensure_ascii=False, separators=(", ", ": "))
        return m.group(1) + out + m.group(3)

    return re.sub(r'(<script type="application/ld\+json">\s*)(.*?)(\s*</script>)', fix, text, flags=re.S)


def main():
    changed = 0
    for rel, (block, faqs, anchor) in PAGES.items():
        path = os.path.join(ROOT, rel, "index.html")
        with open(path, encoding="utf-8") as handle:
            original = handle.read()
        text = strip(strip(original, BEGIN, END), FBEGIN, FEND)
        text = place_section(text, block, anchor)
        text = place_faq(text, faqs)
        text = patch_schema(text, faqs)
        if text != original:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            changed += 1
    path = os.path.join(ROOT, GUIDE, "index.html")
    with open(path, encoding="utf-8") as handle:
        original = handle.read()
    text = original
    for old, new in GUIDE_EDITS:
        text = text.replace(old, new)
    if text != original:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        changed += 1
    print("gsc content: %d pages + guide (%d changed)" % (len(PAGES), changed))


if __name__ == "__main__":
    main()
