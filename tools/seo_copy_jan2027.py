#!/usr/bin/env python3
"""January 2027: the two budget guides move their year from 2026 to 2027.

The owner confirmed on 2 January 2027 that the published per-person ranges still
apply to 2027, so only the year in titles, headings, descriptions and link labels
changes; every figure stays as it is. Dated facts (projects, news, "Published
26 September 2026") are not touched. The URL /insights/turkey-mice-cost-guide-2026/
stays, so existing links and rankings are kept.

Each (old, new) is replaced on every page that has it; a change already applied is
skipped. Usage: python3 tools/seo_copy_jan2027.py
"""

import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY_ISO, TODAY = "2027-01-02", "2 January 2027"
GUIDES = ["insights/turkey-mice-cost-guide-2026/index.html",
          "insights/incentive-travel-turkey-destination-guide/index.html"]

# Replaced site-wide (titles also appear as link labels on other pages).
SITEWIDE = [
    ("Turkey Corporate Event Costs 2026", "Turkey Corporate Event Costs 2027"),
    ("How Much Does a Corporate Event Cost in Turkey? 2026 Budget Guide",
     "How Much Does a Corporate Event Cost in Turkey? 2027 Budget Guide"),
    ("Why Agencies Choose Turkey for Incentive Travel in 2026", "Why Agencies Choose Turkey for Incentive Travel in 2027"),
    ("Incentive Destination Costs 2026: Turkey vs Spain, Portugal &amp; UAE",
     "Incentive Destination Costs 2027: Turkey vs Spain, Portugal &amp; UAE"),
]
# Only on the two guides.
ON_GUIDES = [
    ("What does a corporate event or incentive trip in Turkey cost in 2026?",
     "What does a corporate event or incentive trip in Turkey cost in 2027?"),
    ("incentive travel in 2026:", "incentive travel in 2027:"),
    ("Cost Comparison 2026</h2>", "Cost Comparison 2027</h2>"),
    ('"incentive trip Turkey 2026"', '"incentive trip Turkey 2027"'),
]


def main():
    changed = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "**", "index.html"), recursive=True)) + \
            [os.path.join(ROOT, "llms.txt"), os.path.join(ROOT, "tools", "related_guides.py")]:
        if "/node_modules/" in f or "/tests/" in f:
            continue
        with open(f, encoding="utf-8") as handle:
            text = original = handle.read()
        rel = os.path.relpath(f, ROOT)
        for old, new in SITEWIDE + (ON_GUIDES if rel in GUIDES else []):
            text = text.replace(old, new)
        if rel in GUIDES and text != original:
            text = re.sub(r'"dateModified":"2026-\d\d-\d\d"', '"dateModified":"%s"' % TODAY_ISO, text)
            text = re.sub(r'<meta name="revised" content="2026-\d\d-\d\d">', '<meta name="revised" content="%s">' % TODAY_ISO, text)
            text = re.sub(r"(· Published 26 September 2026)(</p>)", r"\1 · Updated %s\2" % TODAY, text, count=1)
        if text != original:
            with open(f, "w", encoding="utf-8") as handle:
                handle.write(text)
            changed += 1
    print("updated %d files" % changed)


if __name__ == "__main__":
    main()
