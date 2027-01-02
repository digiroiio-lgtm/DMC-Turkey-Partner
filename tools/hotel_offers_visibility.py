#!/usr/bin/env python3
"""Hide or show the group hotel offers cluster, following hotel_offers_data.PUBLISHED.

When PUBLISHED is False (no current offer windows):
  * the hub and the Lara / Belek pages carry <meta name="robots" content="noindex, follow">,
    so Google drops them while visitors with an old link still see the page;
  * the "Limited group hotel offers" link blocks are removed from the other pages;
  * their lines are removed from llms.txt.
The footer link (site_footer.py) and the Related Planning Guides links (related_guides.py)
follow the same flag; run those tools and sitemaps.py afterwards. When PUBLISHED is True,
this script restores "index, follow"; hotel_offers_build.py puts the link blocks back.

Usage: python3 tools/hotel_offers_visibility.py   Idempotent.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hotel_offers_data as data  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = [data.HUB] + [data.HUB + a["slug"] + "/" for a in data.AREAS.values()]
BEGIN, END = "<!-- hotel-offers:begin -->", "<!-- hotel-offers:end -->"
LINKED = ["index.html", "services/hotel-sourcing/index.html", "mice-turkey/index.html",
          "incentive-travel-turkey/index.html", "off-season-events-turkey/index.html",
          "destinations/antalya/index.html", "destinations/belek/index.html"]


def rewrite(rel, change):
    path = os.path.join(ROOT, rel)
    with open(path, encoding="utf-8") as handle:
        original = handle.read()
    text = change(original)
    if text != original:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return 1
    return 0


def main():
    robots = "index, follow" if data.PUBLISHED else "noindex, follow"
    changed = 0
    for url in PAGES:
        changed += rewrite(url.strip("/") + "/index.html",
                           lambda t: re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="%s">' % robots, t, count=1))
    if not data.PUBLISHED:
        for rel in LINKED:
            changed += rewrite(rel, lambda t: re.sub(r"[ \t]*" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", "", t, flags=re.S))
        changed += rewrite("llms.txt", lambda t: "".join(
            line for line in t.splitlines(True) if "/group-hotel-offers-turkey/" not in line))
    print("hotel offers %s: %d files changed" % ("published" if data.PUBLISHED else "hidden", changed))


if __name__ == "__main__":
    main()
