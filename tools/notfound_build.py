#!/usr/bin/env python3
"""Build /404.html — the page Vercel serves for any unknown URL.

Without it visitors (and crawlers following an old link) got Vercel's bare
default page with no way back into the site. This one is noindex, keeps the
site header/footer, and points to the main sections.

Usage: python3 tools/notfound_build.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cop31_render import FOOTER, HEADER, ROOT  # noqa: E402

LINKS = [
    ("/dmc-turkey/", "DMC Turkey"),
    ("/services/", "Services"),
    ("/destinations/", "Destinations"),
    ("/destinations/antalya/", "DMC Antalya"),
    ("/selected-works/", "Selected Works"),
    ("/event-costs/", "Event Costs"),
    ("/insights/", "Insights"),
    ("/contact/", "Contact"),
]

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <title>Page Not Found | DMC Turkey Partner</title>
  <meta name="robots" content="noindex, follow">
  <link rel="stylesheet" href="/assets/css/main.css">
</head>"""


def render():
    links = "".join('<a href="%s">%s</a>' % l for l in LINKS)
    body = "\n".join([
        '    <section class="page-section">',
        "      <h1>Page Not Found</h1>",
        '      <p class="page-section__lede">The page you were looking for has moved or no longer exists. '
        "Our COP31 2026 guides were retired after the conference; Antalya event services continue on the pages below.</p>",
        '      <div class="cluster-links">%s</div>' % links,
        '      <div class="hero-actions"><a class="btn btn--primary" href="/request-proposal/">Request a Proposal</a>'
        '<a class="btn btn--ghost" href="/">Back to Home</a></div>',
        "    </section>",
    ])
    return HEAD + "\n" + HEADER + '<main id="main-content">\n' + body + "\n  </main>" + FOOTER + "\n"


if __name__ == "__main__":
    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8") as f:
        f.write(render())
    print("wrote /404.html")
