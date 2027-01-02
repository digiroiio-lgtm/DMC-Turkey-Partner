#!/usr/bin/env python3
""""Planning Guides" links from service and destination pages to the guides.

Internal-link audit (Sprint 1, November 2026): guides linked to service pages,
but service pages linked back to almost no guide, and several guide pages
(off-season destinations, group hotel offers, trade-show pages, insights) had
only one or two in-content links. Each page below gets one short block of
3–6 relevant guide links, placed directly after its FAQ (or, without one,
before its closing call-to-action).

Marker-delimited and idempotent. Pages rebuilt in full by builders (hotel
offers, transfer prices, off-season, fam trip, market and Czech pages) are
not targets.

Usage: python3 tools/related_guides.py
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hotel_offers_data  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BEGIN, END = "<!-- related-guides:begin -->", "<!-- related-guides:end -->"

G = {
    "mice": ("/guides/mice-in-turkey/", "The Complete Guide to MICE in Turkey"),
    "cost": ("/insights/turkey-mice-cost-guide-2026/", "Turkey Corporate Event Costs 2027"),
    "costs": ("/event-costs/", "Turkey Event Cost Guide"),
    "cost-antalya": ("/event-costs/antalya/", "Antalya Event Costs"),
    "cost-belek": ("/event-costs/belek/", "Belek Event Costs"),
    "cost-istanbul": ("/event-costs/istanbul/", "Istanbul Event Costs"),
    "incentive": ("/insights/incentive-travel-turkey-destination-guide/", "Why Agencies Choose Turkey for Incentive Travel"),
    "offseason": ("/off-season-events-turkey/", "Off-Season Events in Turkey"),
    "os-antalya": ("/off-season-events-turkey/antalya/", "Off-Season Events in Antalya"),
    "os-belek": ("/off-season-events-turkey/belek/", "Off-Season Events in Belek"),
    "os-bodrum": ("/off-season-events-turkey/bodrum/", "Off-Season Events in Bodrum"),
    "os-cappadocia": ("/off-season-events-turkey/cappadocia/", "Off-Season Events in Cappadocia"),
    "os-istanbul": ("/off-season-events-turkey/istanbul/", "Off-Season Events in Istanbul"),
    "why": ("/why-turkey/", "Why Turkey for MICE"),
    "events": ("/events/", "MICE Events Calendar 2026–2027"),
    "wtm": ("/events/wtm-london/", "WTM London 2026"),
    "ibtm": ("/events/ibtm-world/", "IBTM World 2026"),
    "imex": ("/events/imex-frankfurt/", "IMEX Frankfurt"),
    "itb": ("/events/itb-berlin/", "ITB Berlin 2026"),
    "transfers": ("/antalya-transfer-prices/", "Antalya Transfer Prices"),
    "hotels": ("/group-hotel-offers-turkey/", "Group Hotel Offers"),
    "hotels-lara": ("/group-hotel-offers-turkey/lara/", "Lara Group Hotel Offers"),
    "hotels-belek": ("/group-hotel-offers-turkey/belek/", "Belek Group Hotel Offers"),
    "calc": ("/event-cost-calculator/", "Event Cost Calculator"),
    "industries": ("/industries/", "Corporate Events by Industry"),
    "retreats": ("/guides/corporate-retreats-team-building-turkey/", "Corporate Retreats &amp; Team Building"),
    "venues": ("/guides/antalya-conference-venues/", "Antalya Conference Venues"),
}

TARGETS = {
    "services": ["mice", "costs", "why", "offseason"],
    "services/event-production": ["mice", "cost", "costs", "events"],
    "services/ground-handling": ["mice", "transfers", "offseason"],
    "services/group-travel": ["hotels", "offseason", "transfers", "why"],
    "services/hotel-sourcing": ["hotels", "hotels-lara", "hotels-belek", "offseason"],
    "services/incentive-programs": ["incentive", "costs", "offseason", "os-bodrum"],
    "services/meetings-conferences": ["mice", "venues", "cost", "events", "offseason"],
    "services/transportation-logistics": ["transfers", "mice", "offseason"],
    "services/venue-sourcing": ["mice", "costs", "offseason", "why"],
    "mice-turkey": ["mice", "cost", "events", "industries", "wtm", "ibtm"],
    "incentive-travel-turkey": ["incentive", "retreats", "costs", "offseason", "os-cappadocia", "os-bodrum"],
    "corporate-events-turkey": ["cost", "retreats", "costs", "mice", "offseason", "industries"],
    "group-travel-turkey": ["hotels", "retreats", "offseason", "transfers", "why"],
    "dmc-turkey": ["mice", "why", "costs", "incentive", "events"],
    "white-label-dmc-turkey": ["mice", "costs", "events", "itb"],
    "agency-partners": ["events", "wtm", "ibtm", "itb", "incentive"],
    "about": ["why", "mice", "events"],
    "destinations/antalya": ["cost-antalya", "venues", "os-antalya", "hotels-lara", "transfers"],
    "destinations/belek": ["cost-belek", "venues", "os-belek", "hotels-belek", "transfers"],
    "destinations/istanbul": ["cost-istanbul", "os-istanbul", "mice"],
    "destinations/bodrum": ["os-bodrum", "retreats", "incentive", "costs"],
    "destinations/cappadocia": ["os-cappadocia", "retreats", "incentive", "costs"],
    "antalya-event-production": ["cost-antalya", "venues", "mice", "calc"],
    "exhibition-stands-antalya": ["cost-antalya", "events", "mice"],
    "event-staff-antalya": ["cost-antalya", "mice", "calc"],
    "antalya-airport-transfers-group-transport": ["transfers", "hotels-lara", "hotels-belek", "os-antalya"],
    "last-minute-event-services-antalya": ["cost-antalya", "transfers", "mice"],
    "why-turkey": ["mice", "incentive", "offseason", "events"],
}


def block(rel):
    keys = [k for k in TARGETS[rel] if hotel_offers_data.PUBLISHED or not k.startswith("hotels")]
    links = "".join('<a href="%s">%s</a>' % G[k] for k in keys if G[k][0] != "/" + rel + "/")
    return ('    %s\n    <section class="page-section related-guides">\n      <h2>Related Planning Guides</h2>\n'
            '      <div class="cluster-links">%s</div>\n    </section>\n    %s\n') % (BEGIN, links, END)


def place(text, rel):
    text = re.sub(r"[ \t]*" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n", "", text, flags=re.S)
    # tools/related_services.py puts its block directly before this one;
    # keep that order so the two tools never swap the blocks on re-runs.
    services_end = "<!-- related-services:end -->"
    if services_end in text:
        at = text.index("\n", text.index(services_end)) + 1
        return text[:at] + block(rel) + text[at:]
    start = text.index('<main id="main-content"')
    end = text.index("</main>", start)
    main = text[start:end]
    sections = [m.start() for m in re.finditer(r"[ \t]*<section\b", main)]
    at = None
    for i, pos in enumerate(sections):
        head = main[pos:pos + 600]
        if re.search(r"<h2[^>]*>[^<]*(FAQ|Frequently Asked Questions)[^<]*</h2>", head):
            close = main.index("</section>", pos) + len("</section>")
            at = start + close + (1 if main[close:close + 1] == "\n" else 0)
            # Step past another tool's end marker that closes the FAQ block
            # (aeo_faqs.py), so its strip never removes these links.
            m_end = re.match(r"[ \t]*<!-- [a-z0-9-]+:end -->\n", main[at - start:])
            if m_end:
                at += m_end.end()
    if at is None:
        banners = [pos for pos in sections if 'class="cta-banner' in main[pos:pos + 300]]
        at = start + (banners[-1] if banners else len(main))
        # Step back over another tool's begin marker (see aeo_faqs.apply_hub).
        prev = text.rfind("\n", 0, at - 1) + 1
        while re.match(r"[ \t]*<!-- [a-z0-9-]+:begin -->\s*$", text[prev:at]):
            at = prev
            prev = text.rfind("\n", 0, at - 1) + 1
    return text[:at] + block(rel) + text[at:]


def main():
    changed = 0
    for rel in TARGETS:
        path = os.path.join(ROOT, rel, "index.html")
        with open(path, encoding="utf-8") as handle:
            original = handle.read()
        text = place(original, rel)
        if text != original:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            changed += 1
    print("planning-guide links on %d pages (%d changed)" % (len(TARGETS), changed))


if __name__ == "__main__":
    main()
