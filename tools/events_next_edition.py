#!/usr/bin/env python3
"""2027 editions on the MICE calendar (Sprint 4, December 2026).

Dates come from tools/guides_data.py SHOWS_2027, each checked on the
organiser's own site. A show whose organiser has not announced 2027 dates
is listed as "Dates not yet announced by the organiser" — never estimated.

  * /events/: a 2027 card per show (data-year="2027") and a 2027 year option.
  * /events/itb-berlin-2026/, /events/wtm-london-2026/, /events/ibtm-world-2026/:
    a "Next edition" line under the event facts, linking the organiser's site.

Marker-delimited and idempotent. Usage: python3 tools/events_next_edition.py
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import guides_data as data  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CB, CE = "<!-- events-2027:begin -->", "<!-- events-2027:end -->"
NB, NE = "<!-- next-edition:begin -->", "<!-- next-edition:end -->"
CATEGORY = {"conferences": "Major International Conferences", "mice": "MICE Trade Shows",
            "business-travel": "Business Travel"}


def strip(text, b, e):
    return re.sub(r"[ \t]*" + re.escape(b) + r".*?" + re.escape(e) + r"\n", "", text, flags=re.S)


def card(show):
    status = ('<span class="event-status event-status--upcoming">Upcoming</span>' if show["start"]
              else '<span class="event-status">To be announced</span>')
    return (
        '      <li class="event-card" data-event-card data-year="2027" data-country="%s" data-city="%s" data-category="%s">\n'
        "        %s\n        <span class=\"event-card__date\">%s</span>\n"
        '        <h3 class="event-card__name"><a href="%s">%s</a></h3>\n'
        '        <p class="event-card__meta">%s &middot; %s</p>\n'
        '        <span class="event-card__category">%s</span>\n'
        '        <p class="event-card__desc">Next edition. Dates are checked on the <a href="%s" target="_blank" rel="noopener">organiser\'s site</a>.</p>\n'
        '        <a class="event-card__link" href="%s">View event details →</a>\n      </li>\n'
        % (show["city"], show["city_key"], show["category"], status, show["label"], show["page"], show["name"],
           show["city"], show["venue"], CATEGORY[show["category"]], show["source"], show["page"]))


def hub():
    path = os.path.join(ROOT, "events", "index.html")
    original = open(path, encoding="utf-8").read()
    text = strip(original, CB, CE)
    end = text.index("</ul>", text.index("data-event-grid"))
    at = text.rfind("\n", 0, end) + 1
    text = text[:at] + "      %s\n%s      %s\n" % (CB, "".join(card(s) for s in data.SHOWS_2027), CE) + text[at:]
    text = text.replace('          <option value="2026">2026</option>\n',
                        '          <option value="2026">2026</option>\n          <option value="2027">2027</option>\n', 1) \
        if '<option value="2027">' not in text else text
    if text != original:
        open(path, "w", encoding="utf-8").write(text)
        return 1
    return 0


def pages():
    changed = 0
    for show in data.SHOWS_2027:
        if "imex" in show["page"]:
            continue  # the evergreen IMEX page already lists each edition
        path = os.path.join(ROOT, show["page"].strip("/"), "index.html")
        original = open(path, encoding="utf-8").read()
        text = strip(original, NB, NE)
        line = ("Next edition: <strong>%s</strong>, %s." % (show["label"], show["venue"]) if show["start"]
                else "Next edition: 2027 dates not yet announced by the organiser.")
        note = ('      %s\n      <p class="reviewed-note">%s Source: <a href="%s" target="_blank" rel="noopener">organiser\'s '
                "official site</a>, checked %s. See the <a href=\"/events/\">MICE events calendar</a>.</p>\n      %s\n"
                % (NB, line, show["source"], data.UPDATED_LABEL, NE))
        m = re.search(r"</dl>\n", text)
        text = text[:m.end()] + note + text[m.end():]
        if text != original:
            open(path, "w", encoding="utf-8").write(text)
            changed += 1
    return changed


def main():
    print("2027 calendar: hub %d, event pages %d changed" % (hub(), pages()))


if __name__ == "__main__":
    main()
