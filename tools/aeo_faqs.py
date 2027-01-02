#!/usr/bin/env python3
"""FAQ blocks for the event-cost and event pages (answer-engine readiness).

The internal SEO/GEO/AEO audit (Nov 2026) scored the event-cost pages 32/100
and the event pages 44/100 on answer readiness: no question headings, no
FAQPage schema, no dated content. This adds a visible FAQ plus matching
FAQPage JSON-LD to each page.

Every answer restates figures or facts already published on the same page —
cost ranges from its tables, or the dates, venue and organiser site of an
event — so no new claims are introduced. The FAQ is marker-delimited, the
schema carries a fixed @id, and re-running replaces both.

Usage: python3 tools/aeo_faqs.py
"""

import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://dmcturkeypartner.com"
TODAY = ("2026-11-10", "10 November 2026")
HUB_TODAY = ("2026-11-30", "30 November 2026")
# Event pages moved to the 2027 edition (tools/events_2027_migrate.py) were reviewed later.
PAGE_TODAY = {"events/itb-berlin": ("2027-01-02", "2 January 2027"), "events/wtm-london": ("2027-01-02", "2 January 2027"),
              "events/ibtm-world": ("2027-01-02", "2 January 2027")}
BEGIN, END = "<!-- aeo-faq:begin -->", "<!-- aeo-faq:end -->"
LD_BEGIN, LD_END = "<!-- aeo-faq-schema:begin -->", "<!-- aeo-faq-schema:end -->"

INCL = ("Ranges are all-in per person — hotel, venue, F&B, airport transfers, activities and DMC "
        "management — for groups of 50–150 in shoulder season, flights excluded.")

COSTS = {
    "event-costs": [
        ("How much does a corporate event in Turkey cost per person?",
         "Indicative all-in budgets for a 3–4 night programme run from about €400–600 per person for a "
         "resort conference in Antalya to €800–1,200 for a cave-hotel incentive in Cappadocia. " + INCL),
        ("Which Turkish destination is the most budget-friendly for a group event?",
         "Antalya: a 3-night resort conference at a 5-star all-inclusive resort is about €400–600 per "
         "person, and Istanbul city conferences start around €500–650. Cappadocia (€800–1,200) and Bodrum "
         "(€700–1,200) cost more per person."),
        ("How much more does peak season cost?",
         "Peak July–August typically adds 15–25% to the shoulder-season ranges on this page. April–June "
         "and September–November give better rates and availability for larger groups."),
        ("Are these figures quotations?",
         "No. They are indicative planning ranges to sense-check a budget. Every programme is priced "
         "individually once dates, hotel, group size and scope are confirmed."),
    ],
    "event-costs/antalya": [
        ("How much does a corporate event in Antalya cost per person?",
         "A 3-night corporate conference at a 5-star all-inclusive resort is about €400–600 per person "
         "(€300–450 at 4-star); a 4-night incentive trip is about €500–750, or €600–900 with a gala. " + INCL),
        ("What does a 100-person incentive trip in Antalya cost in total?",
         "About €140,000–€190,000 for 4 nights at an all-inclusive resort, in our example scenario on this page."),
        ("What does a 200-person conference in Antalya cost?",
         "About €220,000–€300,000 for 3 nights with full-day plenary sessions, in our example scenario on this page."),
        ("What is the cheapest time of year for an event in Antalya?",
         "Shoulder season, April–June and September–November. Peak July–August carries a 15–25% premium."),
    ],
    "event-costs/belek": [
        ("How much does a corporate retreat in Belek cost per person?",
         "A 4-night corporate retreat at a 5-star all-inclusive resort is about €500–750 per person; a "
         "4-night incentive trip is about €600–950. " + INCL),
        ("How much does a golf incentive in Belek cost?",
         "About €750–1,100 per person for 4 nights at a 5-star all-inclusive resort with golf, for groups of 30–80."),
        ("What does a 100-person corporate retreat in Belek cost in total?",
         "About €130,000–€175,000 for 4 nights, in our example scenario on this page."),
        ("Is venue hire included in Belek resort rates?",
         "Usually yes. Belek resorts price on all-inclusive packages, so venue hire and F&B are included in the hotel rate."),
    ],
    "event-costs/istanbul": [
        ("How much does a conference in Istanbul cost per person?",
         "A 3-night conference is about €350–500 per person at a 4-star city hotel and €500–650 at a 5-star "
         "Bosphorus hotel. " + INCL),
        ("What does a 100-person corporate event in Istanbul cost in total?",
         "About €150,000–€210,000 for 3 nights at a city hotel, in our example scenario on this page."),
        ("How much is an incentive trip in Istanbul?",
         "About €700–1,000 per person for 4 nights at a 5-star hotel including a Bosphorus cruise, for groups of 30–80."),
        ("Why are Istanbul budgets built line by line?",
         "Istanbul hotels are typically room-only or B&B, so meeting space, F&B and production are priced "
         "separately rather than bundled into an all-inclusive rate."),
    ],
}

EVENTS = ["events/wtm-london", "events/ibtm-world", "events/itb-berlin", "events/imex-frankfurt"]


def read(rel):
    with open(os.path.join(ROOT, rel, "index.html"), encoding="utf-8") as handle:
        return handle.read()


def write(rel, text):
    with open(os.path.join(ROOT, rel, "index.html"), "w", encoding="utf-8") as handle:
        handle.write(text)


def plain(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def event_faqs(text):
    """Questions answered from the event page's own facts."""
    name = plain(re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S).group(1))
    # H1s may carry a subtitle ("ITB Berlin 2026: Dates, Venue & Who Attends").
    name = re.split(r"\s*[:|–—]\s+", name)[0]
    source = re.search(r'Official event source: <a[^>]*href="([^"]+)"', text)
    overview = re.search(r"<h2>[^<]*Event Overview</h2>\s*<p>(.*?)</p>", text, re.S)
    facts = dict((plain(k), plain(v)) for k, v in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", text, re.S))
    faqs = []
    if facts.get("Dates"):
        if re.search(r"\d", facts["Dates"]):
            faqs.append(("When is %s?" % name, "%s runs %s." % (name, facts["Dates"].replace(" – ", " to "))))
        else:  # e.g. "Dates not yet announced by the organiser"
            faqs.append(("When is %s?" % name, "The organiser has not yet announced the dates of %s." % name))
    if facts.get("Venue"):
        venue, city = facts["Venue"], facts.get("City / Country", "")
        parts = [p.strip() for p in city.split(",")]
        if len(parts) > 1 and venue.lower().endswith(parts[0].lower()):  # "ExCeL London" + "London, UK"
            city = ", ".join(parts[1:])
        faqs.append(("Where is %s held?" % name, "At %s, %s." % (venue, city)))
    if overview:
        first = re.split(r"(?<=[.!?])\s", plain(overview.group(1)))[0]
        faqs.append(("What is %s?" % name, first))
    if not facts:  # evergreen IMEX page: editions listed as cards
        editions = re.findall(
            r'<span class="event-card__date">([^<]+)</span>\s*<h3 class="event-card__name">([^<]+)</h3>', text)
        if editions:
            faqs.append(("When is IMEX Frankfurt?", " ".join(
                "%s: %s." % (n.strip(), d.strip().replace(" – ", " to ")) for d, n in editions)))
            faqs.append(("Where is IMEX Frankfurt held?", "At Messe Frankfurt in Frankfurt, Germany, every year."))
    if source:
        faqs.append(("Where can I find official %s information?" % name.split(" 20")[0],
                     "On the organiser's official website, %s. Dates and venue on this page were checked "
                     "against it." % source.group(1)))
    return faqs


def faq_html(faqs, heading="Frequently Asked Questions"):
    items = "".join('<div class="faq-item"><h3>%s</h3><p>%s</p></div>' % (html.escape(q), html.escape(a))
                    for q, a in faqs)
    return ("    %s\n    <section class=\"page-section\" id=\"faq\">\n      <h2>%s</h2>\n"
            "      <div class=\"faq-list\">%s</div>\n"
            "      <p class=\"reviewed-note\">Last updated: <time datetime=\"%s\">%s</time></p>\n"
            "    </section>\n    %s\n") % (BEGIN, heading, items, TODAY[0], TODAY[1], END)


def faq_schema(rel, faqs):
    data = {
        "@context": "https://schema.org", "@type": "FAQPage", "@id": "%s/%s/#faq" % (SITE, rel),
        "dateModified": TODAY[0],
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs],
    }
    return '  %s\n  <script type="application/ld+json">%s</script>\n  %s\n' % (
        LD_BEGIN, json.dumps(data, ensure_ascii=False), LD_END)


# Insert the FAQ before the first of these headings.
BEFORE = ["Related Events", "Source &amp; Verification", "Relevant Selected Works", "Planning Something Similar?",
          "Build a Programme Around My Budget"]


def apply(rel, faqs):
    text = read(rel)
    # Keep a keyword-specific FAQ heading set by seo_copy_dec2026.py (e.g. "WTM London FAQ").
    kept = re.search(re.escape(BEGIN) + r'\s*<section class="page-section" id="faq">\s*<h2>([^<]+)</h2>', text)
    heading_text = kept.group(1) if kept else "Frequently Asked Questions"
    for b, e in ((BEGIN, END), (LD_BEGIN, LD_END)):
        text = re.sub(r"[ \t]*" + re.escape(b) + r".*?" + re.escape(e) + r"\n", "", text, flags=re.S)
    for heading in BEFORE:
        m = re.search(r'[ \t]*<section class="page-section[^"]*">\s*<h2>%s</h2>' % re.escape(heading), text)
        if m:
            break
    else:
        raise SystemExit("No insertion point on %s" % rel)
    at = m.start()
    # The FAQ goes before the related-links blocks, which place themselves after it.
    for name in ("related-guides", "related-services"):
        end = "<!-- %s:end -->" % name
        if text[:at].rstrip().endswith(end):
            at = text.rfind("\n", 0, text.rindex("<!-- %s:begin -->" % name, 0, at)) + 1
    day = PAGE_TODAY.get(rel, TODAY)
    text = text[:at] + faq_html(faqs, heading_text).replace(TODAY[0], day[0]).replace(TODAY[1], day[1]) + text[at:]
    text = text.replace("</head>", faq_schema(rel, faqs).replace('"dateModified": "%s"' % TODAY[0], '"dateModified": "%s"' % day[0]) + "</head>", 1)
    write(rel, text)


# Hub and utility pages (Sprint 2, November 2026). Answers restate what each
# page, the contact page or the terms already say; nothing new is promised.
REPLY = ("We reply within 1 business day, and send an itemised proposal within 3–5 business days. "
         "Once you confirm, a named coordinator is assigned to the programme.")
HUBS = {
    "request-proposal": [
        ("How quickly will you reply to my brief?", REPLY),
        ("What should I include in my brief?",
         "The destination or preferred region, programme dates, expected group size, programme type, hotel "
         "requirements, meeting or venue requirements, transportation needs, production or event requirements "
         "and budget parameters, if available. The clearer the brief, the faster we can define the local scope."),
        ("Is the proposal a binding quote or booking?",
         "No. An acknowledgement confirms that we received your enquiry, not a booking. A booking or service "
         "commitment is confirmed only through a written agreement; the proposal sets out the currency, included "
         "services, exclusions, taxes, validity and assumptions."),
        ("I do not have a budget yet. Can I still send a brief?",
         "Yes. Budget is optional. If you want a starting figure first, the event cost calculator gives an "
         "indicative range by destination, group size, duration and programme level."),
    ],
    "contact": [
        ("Which contact route should I use?",
         "For a live project, send your dates, destination, group size and requirements through Request a "
         "Proposal. For a partnership or white-label conversation, book a partner call. For supplier or general "
         "business enquiries, email hello@dmcturkeypartner.com."),
        ("How does a partner call work?",
         "It is a 30-minute call on Google Meet, booked through Calendly from the Book a Partner Call button. "
         "It suits agencies and planners exploring a Turkey partnership or white-label support."),
        ("How quickly do you reply?", REPLY),
        ("Who operates DMC Turkey Partner?",
         "DMC Turkey Partner is operated by a registered Turkish travel agency, TÜRSAB Agency No. 12434, based "
         "in Muratpaşa, Antalya. The registered details are listed at the bottom of every page."),
    ],
    "event-cost-calculator": [
        ("What does the calculator estimate include?",
         "Accommodation, food and beverage, transfers and local transport, meeting and production requirements, "
         "hosted experiences, gala components where relevant, and local DMC operations — adjusted by "
         "destination, group size, duration and programme level."),
        ("Do I need to give my email to use it?",
         "No. The calculator works without an email address. You can choose to email yourself the estimate or "
         "turn it into a proposal request."),
        ("How accurate is the estimate?",
         "It is an indicative range for early planning, not a binding quote. Final pricing depends on dates, "
         "group size, supplier availability, scope, currency and taxes."),
        ("How do I turn my estimate into a proposal?",
         "Use the proposal button under your result: your assumptions are carried into the request, so you do "
         "not enter the same information twice. " + REPLY),
    ],
    "selected-works": [
        ("What kind of projects are listed?",
         "Meetings and conferences, corporate events, incentives and dealer meetings, brand and experiential "
         "events, entertainment and special projects delivered across Turkey, mostly in Antalya and Belek."),
        ("Do the projects include agency partnerships?",
         "Yes. The list covers direct projects and agency partnerships. Each project page states our local scope "
         "and the services we delivered."),
        ("Can I see a project similar to my brief?",
         "Yes. Filter the list by event type, or send your brief and we will point you to the closest projects "
         "we have delivered."),
    ],
    "events": [
        ("What does the MICE events calendar cover?",
         "Major MICE trade shows, incentive travel events, business travel events and international conferences "
         "that are useful to MICE agencies, incentive buyers and event planners."),
        ("How are the dates checked?",
         "Every event is verified against official or organiser sources, and each event page names its source."),
        ("When will 2027 dates be listed?",
         "As soon as organisers announce them. Where a future edition has not been officially announced, we say "
         "so rather than estimate it."),
    ],
    "guides": [
        ("Who are these guides for?",
         "MICE agencies, incentive travel companies, corporate event planners, meeting planners and conference "
         "organisers who are evaluating or planning a programme in Turkey."),
        ("Where can I find event costs for Turkey?",
         "The Turkey event cost guide publishes indicative per-person budgets by destination, and the event cost "
         "calculator lets you model your own programme."),
        ("What if my question is not covered?",
         "Send us your brief or book a partner call. We reply within 1 business day."),
    ],
    "insights": [
        ("What does the Insights section cover?",
         "Practical planning intelligence for international agencies and event professionals working in Turkey: "
         "costs, destination choice, programme trends and operational considerations."),
        ("Are the figures in the insights current?",
         "Each article shows its publication or update date. Cost figures are indicative and dated; check the "
         "event cost guide for the latest published ranges."),
        ("What if my question is not covered?",
         "Send us your brief or book a partner call. We reply within 1 business day."),
    ],
}


def apply_hub(rel, faqs):
    """FAQ before the page's closing call-to-action (or at the end of <main>)."""
    text = read(rel)
    for b, e in ((BEGIN, END), (LD_BEGIN, LD_END)):
        text = re.sub(r"[ \t]*" + re.escape(b) + r".*?" + re.escape(e) + r"\n", "", text, flags=re.S)
    start = text.index('<main id="main-content"')
    stop = text.index("</main>", start)
    main = text[start:stop]
    banners = [m.start() for m in re.finditer(r"[ \t]*<section\b[^>]*>", main)
               if "cta-banner" in main[m.start():m.start() + 400]]
    at = start + banners[-1] if banners else stop
    # Never land between another tool's begin marker and its section
    # (e.g. site_cta.py's closing block), or that tool's strip would eat us.
    prev = text.rfind("\n", 0, at - 1) + 1
    while re.match(r"[ \t]*<!-- [a-z0-9-]+:begin -->\s*$", text[prev:at]):
        at = prev
        prev = text.rfind("\n", 0, at - 1) + 1
    # The FAQ goes before the related-links blocks, which place themselves after it.
    for name in ("related-guides", "related-services"):
        tail = text[:at].rstrip()
        end = "<!-- %s:end -->" % name
        if tail.endswith(end):
            at = text.rfind("\n", 0, text.rindex("<!-- %s:begin -->" % name, 0, at)) + 1
    faq = faq_html(faqs).replace(TODAY[0], HUB_TODAY[0]).replace(TODAY[1], HUB_TODAY[1])
    text = text[:at] + faq + text[at:]
    schema = faq_schema(rel, faqs).replace('"dateModified": "%s"' % TODAY[0], '"dateModified": "%s"' % HUB_TODAY[0])
    text = text.replace("</head>", schema + "</head>", 1)
    write(rel, text)


def main():
    for rel, faqs in COSTS.items():
        apply(rel, faqs)
    for rel in EVENTS:
        faqs = event_faqs(read(rel))
        if len(faqs) < 3:
            raise SystemExit("Too few facts for an FAQ on %s" % rel)
        apply(rel, faqs)
    for rel, faqs in HUBS.items():
        apply_hub(rel, faqs)
    print("FAQ blocks on %d pages" % (len(COSTS) + len(EVENTS) + len(HUBS)))


if __name__ == "__main__":
    main()
