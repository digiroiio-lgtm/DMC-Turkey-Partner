#!/usr/bin/env python3
"""Move the three trade-show pages to year-free URLs and the 2027 edition (January 2027).

  /events/itb-berlin-2026/  -> /events/itb-berlin/   ITB Berlin 2027, 16–18 March 2027
  /events/wtm-london-2026/  -> /events/wtm-london/   WTM London 2027, 2–4 November 2027
  /events/ibtm-world-2026/  -> /events/ibtm-world/   IBTM World 2027, dates not yet announced

Dates, venues and sources come from tools/guides_data.py SHOWS_2027 (checked on the
organisers' sites); nothing is estimated. IBTM has no dates yet, so its Event schema is
removed until they are announced. Year-free URLs (like /events/imex-frankfurt/) keep the
ranking when the next edition comes: only the names and dates change. The old URLs get
301 redirects in vercel.json and every internal link is rewritten.

Usage: python3 tools/events_2027_migrate.py   (then sitemaps.py, llms_full_build.py)
Idempotent: a page already moved is not touched again; links and redirects are re-checked.
"""

import glob
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://dmcturkeypartner.com"
TODAY_ISO, TODAY = "2027-01-02", "2 January 2027"

MOVES = {"/events/itb-berlin-2026/": "/events/itb-berlin/",
         "/events/wtm-london-2026/": "/events/wtm-london/",
         "/events/ibtm-world-2026/": "/events/ibtm-world/"}

# Applied to all three pages (each page lists the other two under Related Events).
TEXT = [
    # names
    ("World Travel Market (WTM) London 2026", "World Travel Market (WTM) London 2027"),
    ("WTM London 2026", "WTM London 2027"), ("ITB Berlin 2026", "ITB Berlin 2027"),
    ("IBTM World Barcelona 2026", "IBTM World Barcelona 2027"), ("IBTM World 2026", "IBTM World 2027"),
    # ITB: dates, venue, schema, source
    ("3 March 2026 – 5 March 2026", "16 March 2027 – 18 March 2027"),
    ("3 March 2026 to 5 March 2026", "16 March 2027 to 18 March 2027"),
    ('"2026-03-03"', '"2027-03-16"'), ('"2026-03-05"', '"2027-03-18"'),
    ("Berlin ExpoCenter City (Messe Berlin)", "Berlin Exhibition Grounds (Messe Berlin)"),
    ("https://www.itb-berlin.com/", "https://www.itb.com/en/"),
    # WTM
    ("3 November 2026 – 5 November 2026", "2 November 2027 – 4 November 2027"),
    ("3 November 2026 to 5 November 2026", "2 November 2027 to 4 November 2027"),
    ('"2026-11-03"', '"2027-11-02"'), ('"2026-11-05"', '"2027-11-04"'),
    ("https://london.wtm.com/", "https://www.wtm.com/london/en-gb/visit.html"),
    # IBTM: no 2027 dates yet
    ("IBTM World 2027 in Barcelona runs 17 November 2026 to 19 November 2026.",
     "The organiser has not yet announced the dates of IBTM World 2027 in Barcelona."),
    ("17 November 2026 – 19 November 2026", "Dates not yet announced by the organiser"),
    # "Related Events" lines on each page
    ("London, United Kingdom (3 November 2026)", "London, United Kingdom (2 November 2027)"),
    ("Barcelona, Spain (17 November 2026)", "Barcelona, Spain (dates to be announced)"),
    ("Berlin, Germany (3 March 2026)", "Berlin, Germany (16 March 2027)"),
    # campaign tags on the meeting links
    ("utm_campaign=itb-berlin-2026", "utm_campaign=itb-berlin-2027"),
    ("utm_campaign=wtm-london-2026", "utm_campaign=wtm-london-2027"),
    ("utm_campaign=ibtm-world-2026", "utm_campaign=ibtm-world-2027"),
]
UPCOMING = '<span class="event-status event-status--upcoming">Upcoming</span>'
TBA = '<span class="event-status">To be announced</span>'


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def convert(text, new):
    for old, repl in TEXT:
        text = text.replace(old, repl)
    ibtm = new == "/events/ibtm-world/"
    text = text.replace('<span class="event-status event-status--concluded">Concluded</span>', TBA if ibtm else UPCOMING)
    text = text.replace("<dt>Status</dt><dd>Concluded</dd>", "<dt>Status</dt><dd>%s</dd>" % ("To be announced" if ibtm else "Upcoming"))
    text = re.sub(r"[ \t]*<!-- next-edition:begin -->.*?<!-- next-edition:end -->\n", "", text, flags=re.S)
    text = re.sub(r'"dateModified": "2026-\d\d-\d\d"', '"dateModified": "%s"' % TODAY_ISO, text)
    text = re.sub(r'<meta name="revised" content="2026-\d\d-\d\d">', '<meta name="revised" content="%s">' % TODAY_ISO, text)
    text = re.sub(r"Last updated: [0-9]{1,2} [A-Z][a-z]+ 2026", "Last updated: " + TODAY, text)
    text = re.sub(r"Last reviewed and verified: [0-9]{1,2} [A-Z][a-z]+ 2026", "Last reviewed and verified: 7 December 2026", text)
    if ibtm:  # an Event needs a startDate: drop it until IBTM announces 2027 dates
        text = re.sub(r'[ \t]*<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "Event",.*?</script>\n',
                      "", text, flags=re.S)
    return text


def links(text):
    for old, new in MOVES.items():
        text = text.replace(SITE + old, SITE + new).replace('"%s' % old, '"%s' % new)
        text = text.replace(old.replace("/", "%2F"), new.replace("/", "%2F"))
        text = text.replace(old.rstrip("/").replace("/", "%2F") + "%29", new.rstrip("/").replace("/", "%2F") + "%29")
    return text


def redirects():
    path = os.path.join(ROOT, "vercel.json")
    cfg = json.loads(read(path))
    rules = cfg.setdefault("redirects", [])
    for r in rules:  # older redirects that pointed at the old URLs
        if r.get("destination") in MOVES:
            r["destination"] = MOVES[r["destination"]]
    have = {r["source"] for r in rules}
    for old, new in MOVES.items():
        base = old.rstrip("/")
        for source in (base, base + "/:path*", base[:-4] + "2027", base[:-4] + "2027/:path*"):
            if source not in have:  # same shape as the existing /events/imex-frankfurt-2026 rules
                rules.append({"source": source, "destination": new, "statusCode": 301})
    with open(path, encoding="utf-8") as handle:
        indent = 2 if handle.read().startswith('{\n  "') else None
    write(path, json.dumps(cfg, indent=indent, ensure_ascii=False) + "\n")


def main():
    moved = 0
    for old, new in MOVES.items():
        src, dst = os.path.join(ROOT, old.strip("/")), os.path.join(ROOT, new.strip("/"))
        if os.path.isdir(src) and not os.path.isdir(dst):
            subprocess.run(["git", "mv", src, dst], cwd=ROOT, check=True)
            page = os.path.join(dst, "index.html")
            write(page, convert(read(page), new))
            moved += 1
    for new in MOVES.values():  # re-run the (idempotent) text rules on moved pages
        page = os.path.join(ROOT, new.strip("/"), "index.html")
        if os.path.exists(page):
            text = read(page)
            if convert(text, new) != text:
                write(page, convert(text, new))
    changed = 0
    files = [f for f in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True)
             if f.endswith((".html", ".xml", ".txt", ".py", ".json")) and os.path.isfile(f)
             and "/node_modules/" not in f and "/.git/" not in f and not f.endswith(("vercel.json", "events_2027_migrate.py"))
             and "/tests/" not in f and "/content/insights/" not in f]
    for f in files:
        text = read(f)
        new = links(text)
        if new != text:
            write(f, new)
            changed += 1
    redirects()
    print("moved %d pages, rewrote links in %d files" % (moved, changed))


if __name__ == "__main__":
    main()
