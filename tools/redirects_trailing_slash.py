#!/usr/bin/env python3
"""Give every redirect in vercel.json a trailing-slash twin.

Vercel matched "/cop31-antalya-dates" and "/cop31-antalya-dates/:path*" but not
"/cop31-antalya-dates/" — the form Google had indexed — so retired URLs answered 404
(checked on the live site, January 2027) and their rankings were not passed on.
For each slash-less source without ":" this adds the same rule for "source/",
unless that URL is a real page (e.g. "/agency-fam-trip-2027" -> its own page).

Usage: python3 tools/redirects_trailing_slash.py   Idempotent.
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    path = os.path.join(ROOT, "vercel.json")
    with open(path, encoding="utf-8") as handle:
        cfg = json.load(handle)
    rules = cfg["redirects"]
    have = {r["source"] for r in rules}
    added = []
    for i, r in enumerate(list(rules)):
        src = r["source"]
        twin = src + "/"
        if ":" in src or src.endswith("/") or twin in have:
            continue
        if os.path.isfile(os.path.join(ROOT, twin.strip("/"), "index.html")):
            continue  # the slash form is the real page
        if r["destination"] == twin:
            continue
        added.append((i, dict(r, source=twin)))
        have.add(twin)
    for offset, (i, rule) in enumerate(added):  # keep each twin next to its original
        rules.insert(i + 1 + offset, rule)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
    print("added %d trailing-slash redirects" % len(added))


if __name__ == "__main__":
    main()
