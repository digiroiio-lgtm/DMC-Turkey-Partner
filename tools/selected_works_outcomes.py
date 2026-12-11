#!/usr/bin/env python3
""""Outcome" sections on Selected Works pages, from content/selected-works-outcomes.csv (Sprint 5, Dec 2026).

The project pages already describe the brief and our work (Overview, Scope,
Execution, What We Delivered). Results — guest numbers, countries, nights, a
short outcome note and a client quote — are not on the site, and are never
estimated. The business fills the CSV from its own records; this tool adds an
"Outcome" section only for rows with at least one filled field. A quote is
printed only when quote_permission is "yes".

Columns: slug, guests, countries, nights, outcome_note, quote, quote_name_role,
quote_permission. Marker-delimited and idempotent; an empty row removes the
section.

Usage: python3 tools/selected_works_outcomes.py [--csv path]
"""

import argparse
import csv
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "content", "selected-works-outcomes.csv")
BEGIN, END = "<!-- work-outcome:begin -->", "<!-- work-outcome:end -->"
ANCHOR = "    <!-- work-sector:begin -->"
FALLBACK = "    <!-- work-enrich:begin -->"


def esc(value):
    return html.escape(value.strip(), quote=False)


def section(row):
    facts = []
    for key, label in (("guests", "Guests"), ("countries", "Countries"), ("nights", "Nights")):
        if row.get(key, "").strip():
            facts.append("<div><dt>%s</dt><dd>%s</dd></div>" % (label, esc(row[key])))
    parts = []
    if facts:
        parts.append('      <dl class="work-info">%s</dl>' % "".join(facts))
    if row.get("outcome_note", "").strip():
        parts.append("      <p>%s</p>" % esc(row["outcome_note"]))
    if row.get("quote", "").strip() and row.get("quote_permission", "").strip().lower() == "yes":
        who = ("<footer>%s</footer>" % esc(row["quote_name_role"])) if row.get("quote_name_role", "").strip() else ""
        parts.append("      <blockquote><p>%s</p>%s</blockquote>" % (esc(row["quote"]), who))
    if not parts:
        return ""
    return ('    %s\n    <section class="page-section" id="outcome">\n      <h2>Outcome</h2>\n%s\n    </section>\n    %s\n'
            % (BEGIN, "\n".join(parts), END))


def apply(text, row):
    text = re.sub(r"[ \t]*" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n", "", text, flags=re.S)
    block = section(row)
    if not block:
        return text
    anchor = ANCHOR if ANCHOR in text else FALLBACK
    if anchor not in text:
        raise SystemExit("no insertion point")
    return text.replace(anchor, block + anchor, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", default=CSV)
    parser.add_argument("--root", default=ROOT)
    args = parser.parse_args()
    changed = filled = 0
    with open(args.csv, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        path = os.path.join(args.root, "selected-works", row["slug"].strip(), "index.html")
        if not os.path.exists(path):
            raise SystemExit("unknown project slug: %s" % row["slug"])
        with open(path, encoding="utf-8") as handle:
            original = handle.read()
        text = apply(original, row)
        filled += BEGIN in text
        if text != original:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            changed += 1
    print("outcomes: %d of %d projects have an Outcome section (%d changed)" % (filled, len(rows), changed))


if __name__ == "__main__":
    main()
