#!/usr/bin/env python3
""""Related Services" links between commercial pages.

Internal-link audit (December 2026): the pages that own the main commercial
keywords received few in-content links — /dmc-turkey/ 16, /white-label-dmc-turkey/
10, /dmc-turkey-uk-agencies/ 3, /antalya-airport-transfers-group-transport/ 8
(the site's highest-volume keyword in Semrush, "antalya airport transfer"),
/exhibition-stands-antalya/ 7, /event-staff-antalya/ 8. Navigation and footer
links count for little; contextual links tell search engines which page is
the authority for a topic.

Each page below gets one short block of 3–6 links to closely related service
pages, placed directly before its "Planning Guides" block (or after its FAQ).
Anchor text is the target's primary keyword from tools/keyword_map.py.

Marker-delimited and idempotent. Usage: python3 tools/related_services.py
"""

import os
import re

from related_guides import place as _place_after_faq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BEGIN, END = "<!-- related-services:begin -->", "<!-- related-services:end -->"
GUIDES = "<!-- related-guides:begin -->"

S = {
    "dmc": ("/dmc-turkey/", "DMC Turkey"),
    "wl": ("/white-label-dmc-turkey/", "White-Label DMC Turkey"),
    "uk": ("/dmc-turkey-uk-agencies/", "DMC Turkey for UK Agencies"),
    "mice": ("/mice-turkey/", "MICE Turkey"),
    "inc": ("/incentive-travel-turkey/", "Incentive Travel Turkey"),
    "corp": ("/corporate-events-turkey/", "Corporate Event Management Turkey"),
    "grp": ("/group-travel-turkey/", "Group Travel Turkey"),
    "prodtr": ("/services/event-production/", "Event Production Turkey"),
    "antalya": ("/destinations/antalya/", "DMC Antalya"),
    "belek": ("/destinations/belek/", "DMC Belek"),
    "istanbul": ("/destinations/istanbul/", "DMC Istanbul"),
    "prod": ("/antalya-event-production/", "Event Production & AV Rental Antalya"),
    "stands": ("/exhibition-stands-antalya/", "Exhibition Stands Antalya"),
    "staff": ("/event-staff-antalya/", "Event Staff Antalya"),
    "airport": ("/antalya-airport-transfers-group-transport/", "Antalya Airport Transfers"),
    "urgent": ("/last-minute-event-services-antalya/", "Last-Minute Event Services Antalya"),
    "venues": ("/services/venue-sourcing/", "Venue Sourcing Turkey"),
    "hotels": ("/services/hotel-sourcing/", "Hotel Sourcing Turkey"),
    "transport": ("/services/transportation-logistics/", "Group Transportation Turkey"),
}

TARGETS = {
    "services": ["dmc", "wl", "uk", "mice", "antalya"],
    "services/event-production": ["prod", "stands", "corp", "dmc"],
    "services/ground-handling": ["airport", "transport", "dmc", "wl"],
    "services/group-travel": ["grp", "airport", "hotels", "dmc"],
    "services/hotel-sourcing": ["venues", "airport", "dmc", "wl"],
    "services/incentive-programs": ["inc", "dmc", "wl", "antalya"],
    "services/meetings-conferences": ["mice", "venues", "prod", "stands", "staff", "dmc"],
    "services/transportation-logistics": ["airport", "dmc", "grp", "wl"],
    "services/venue-sourcing": ["hotels", "prodtr", "mice", "dmc"],
    "mice-turkey": ["dmc", "corp", "inc", "wl", "uk", "stands"],
    "incentive-travel-turkey": ["dmc", "mice", "wl", "antalya", "uk"],
    "corporate-events-turkey": ["prodtr", "prod", "venues", "dmc", "mice"],
    "group-travel-turkey": ["airport", "transport", "hotels", "dmc", "wl"],
    "dmc-turkey": ["wl", "uk", "mice", "antalya", "airport"],
    "white-label-dmc-turkey": ["dmc", "uk", "mice", "inc"],
    "dmc-turkey-uk-agencies": ["dmc", "wl", "mice", "inc", "antalya"],
    "agency-partners": ["wl", "uk", "dmc", "mice"],
    "about": ["dmc", "wl", "uk", "mice"],
    "why-turkey": ["dmc", "mice", "inc", "uk"],
    "destinations": ["dmc", "antalya", "mice", "wl"],
    "destinations/antalya": ["prod", "stands", "staff", "airport", "urgent", "dmc"],
    "destinations/belek": ["antalya", "airport", "inc", "dmc", "prod"],
    "destinations/istanbul": ["dmc", "mice", "corp", "wl"],
    "destinations/bodrum": ["dmc", "inc", "wl", "uk"],
    "destinations/cappadocia": ["dmc", "inc", "grp", "wl"],
    "antalya-event-production": ["stands", "staff", "airport", "antalya", "prodtr"],
    "exhibition-stands-antalya": ["prod", "staff", "airport", "urgent", "antalya"],
    "event-staff-antalya": ["prod", "stands", "airport", "antalya"],
    "antalya-airport-transfers-group-transport": ["antalya", "belek", "prod", "staff", "transport"],
    "last-minute-event-services-antalya": ["prod", "stands", "staff", "airport", "antalya"],
    "event-costs": ["dmc", "mice", "corp", "inc"],
    "event-costs/antalya": ["antalya", "prod", "stands", "staff", "airport"],
    "events": ["stands", "prod", "staff", "mice", "dmc"],
    "guides/mice-in-turkey": ["dmc", "mice", "wl", "uk", "antalya"],
    "insights/turkey-mice-cost-guide-2026": ["dmc", "corp", "mice", "antalya"],
    "insights/incentive-travel-turkey-destination-guide": ["inc", "dmc", "wl", "uk"],
}


def block(rel):
    links = "".join('<a href="%s">%s</a>' % S[k] for k in TARGETS[rel] if S[k][0] != "/" + rel + "/")
    return ('    %s\n    <section class="page-section related-services">\n      <h2>Related Services</h2>\n'
            '      <div class="cluster-links">%s</div>\n    </section>\n    %s\n') % (BEGIN, links, END)


def place(text, rel):
    text = re.sub(r"[ \t]*" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n", "", text, flags=re.S)
    if GUIDES in text:
        at = text.rindex("\n", 0, text.index(GUIDES)) + 1
        return text[:at] + block(rel) + text[at:]
    # No guides block: use the same placement rule (after FAQ / before CTA).
    import related_guides
    saved = related_guides.block
    related_guides.block = block
    try:
        return _place_after_faq(text, rel)
    finally:
        related_guides.block = saved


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
    print("related-service links on %d pages (%d changed)" % (len(TARGETS), changed))


if __name__ == "__main__":
    main()
