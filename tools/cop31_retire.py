#!/usr/bin/env python3
"""Retire the COP31 cluster (December 2026).

COP31 ran 9-20 November 2026. Every page about it is taken offline and its URL
301-redirected to the closest permanent Antalya page, so links and any ranking
signals pass to pages that keep selling.

What this does (idempotent: a second run changes nothing):
  1. Deletes the COP31 page directories.
  2. Points every COP31 URL (and every older redirect that ended on one) at its
     permanent target in vercel.json and _redirects.
  3. Replaces the "Antalya / COP31" mega menu with a plain Antalya dropdown,
     drops COP31 items from footers, and repoints any remaining in-text link.
  4. Removes sitemap-cop31.xml from the sitemap index and robots.txt.

Usage: python3 tools/cop31_retire.py
"""

import glob
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Retired URL -> permanent page. Most specific first.
REDIRECTS = [
    ("/cop31-news/cop31-antalya-expo-preparations/", "/exhibition-stands-antalya/"),
    ("/cop31-news/cop31-blue-zone-green-zone-exhibitor-guide/", "/exhibition-stands-antalya/"),
    ("/cop31-news/cop31-antalya-hotels-accommodation-update/", "/group-hotel-offers-turkey/"),
    ("/cop31-news/cop31-antalya-transport-infrastructure-update/", "/antalya-airport-transfers-group-transport/"),
    ("/cop31-news/cop31-thematic-days-programme/", "/destinations/antalya/"),
    ("/cop31-news/", "/insights/"),
    ("/insights/cop31-exhibitor-guide-2026/", "/exhibition-stands-antalya/"),
    ("/cop31-antalya-hotels/", "/group-hotel-offers-turkey/"),
    ("/cop31-antalya-participant-guide/", "/destinations/antalya/"),
    ("/cop31-antalya-venue/", "/destinations/antalya/"),
    ("/cop31-event-services/", "/antalya-event-production/"),
    ("/cop31-antalya-services/", "/destinations/antalya/"),
    ("/cop31-antalya/", "/destinations/antalya/"),
]
TARGET = dict(REDIRECTS)
RETIRED_DIRS = [p.strip("/") for p, _ in REDIRECTS]


def target_for(path):
    """Final destination for a path under a retired URL, else None."""
    clean = path.split("#")[0].split("?")[0]
    if not clean.endswith("/"):
        clean += "/"
    for old, new in REDIRECTS:
        if clean == old or clean.startswith(old):
            return new
    return None


# ---------------------------------------------------------------- 1. pages
def delete_pages():
    for d in RETIRED_DIRS:
        full = os.path.join(ROOT, d)
        if os.path.isdir(full):
            shutil.rmtree(full)
    sm = os.path.join(ROOT, "sitemap-cop31.xml")
    if os.path.exists(sm):
        os.remove(sm)


# ------------------------------------------------------------ 2. redirects
def update_vercel():
    path = os.path.join(ROOT, "vercel.json")
    data = json.load(open(path, encoding="utf-8"))
    rules = data["redirects"]
    for r in rules:  # collapse chains that end on a retired page
        t = target_for(r["destination"])
        if t:
            r["destination"] = t
    have = {r["source"] for r in rules}
    for old, new in REDIRECTS:
        for src in (old.rstrip("/"), old, old + ":path*"):
            if src not in have:
                rules.append({"source": src, "destination": new, "statusCode": 301})
                have.add(src)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def update_netlify():
    path = os.path.join(ROOT, "_redirects")
    lines = open(path, encoding="utf-8").read().splitlines()
    out = []
    for line in lines:
        parts = line.split()
        if len(parts) >= 2 and not line.startswith("#"):
            t = target_for(parts[1]) if parts[1].startswith("/cop31") or "cop31" in parts[1] else None
            if t:
                parts[1] = t
                line = " ".join(parts)
        out.append(line)
    text = "\n".join(out)
    block = ["", "# COP31 (9-20 Nov 2026) is over: the whole cluster is retired to permanent Antalya pages."]
    for old, new in REDIRECTS:
        for src in (old + "*", old.rstrip("/")):
            rule = f"{src} {new} 301!"
            if rule not in text:
                block.append(rule)
    if len(block) > 2:
        text = text.rstrip("\n") + "\n" + "\n".join(block)
    open(path, "w", encoding="utf-8").write(text.rstrip("\n") + "\n")


# ----------------------------------------------------------------- 3. HTML
NAV_LABELS = {
    "en": ("Antalya", [
        ("/destinations/antalya/", "Antalya DMC"),
        ("/antalya-event-production/", "Event Production &amp; AV"),
        ("/exhibition-stands-antalya/", "Exhibition Stands"),
        ("/event-staff-antalya/", "Event Staff"),
        ("/antalya-airport-transfers-group-transport/", "Airport Transfers &amp; Transport"),
        ("/antalya-transfer-prices/", "Transfer Prices"),
        ("/last-minute-event-services-antalya/", "Last-Minute Support"),
    ]),
    "de": ("Antalya", [
        ("/destinations/antalya/", "Antalya DMC"),
        ("/antalya-event-production/", "Eventproduktion"),
        ("/exhibition-stands-antalya/", "Messeservices"),
        ("/event-staff-antalya/", "Eventpersonal"),
        ("/antalya-airport-transfers-group-transport/", "Transfers &amp; Transport"),
        ("/last-minute-event-services-antalya/", "Last-Minute-Unterstützung"),
    ]),
    "cs": ("Antalya", [
        ("/destinations/antalya/", "Antalya DMC"),
        ("/antalya-event-production/", "Produkce akcí"),
        ("/exhibition-stands-antalya/", "Výstavní služby"),
        ("/event-staff-antalya/", "Personál akcí"),
        ("/antalya-airport-transfers-group-transport/", "Transfery a doprava"),
        ("/last-minute-event-services-antalya/", "Podpora na poslední chvíli"),
    ]),
}


def nav_block(lang):
    label, links = NAV_LABELS.get(lang, NAV_LABELS["en"])
    items = "\n".join(f'              <li><a href="{h}">{t}</a></li>' for h, t in links)
    return ("<!-- antalya-nav:begin -->\n"
            '          <li class="nav-group">\n'
            f'            <button type="button" class="nav-group__trigger" aria-expanded="false" aria-controls="nav-antalya">{label}</button>\n'
            '            <ul class="nav-group__menu" id="nav-antalya">\n'
            f"{items}\n"
            "            </ul>\n"
            "          </li>\n"
            "          <!-- antalya-nav:end -->")


NAV_RE = re.compile(r"<!-- cop31-nav:begin -->.*?<!-- cop31-nav:end -->", re.S)
COP_LI_RE = re.compile(r'[ \t]*<li[^>]*>\s*<a href="/(?:cop31[^"]*|insights/cop31-exhibitor-guide-2026/)"[^>]*>.*?</a>\s*</li>\n?', re.S)
HREF_RE = re.compile(r'href="(/(?:cop31[^"]*|insights/cop31-exhibitor-guide-2026/[^"]*))"')


def patch_html(text):
    lang = (re.search(r'<html lang="([a-z]+)', text) or [None, "en"])[1]
    text = NAV_RE.sub(lambda m: nav_block(lang), text)
    text = COP_LI_RE.sub("", text)
    text = text.replace('<p class="site-footer__heading">COP31 Antalya</p>',
                        '<p class="site-footer__heading">Antalya</p>')
    text = HREF_RE.sub(lambda m: f'href="{target_for(m.group(1)) or m.group(1)}"', text)
    return text


def patch_site():
    changed = 0
    for path in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
        if "/.git/" in path or "/node_modules/" in path:
            continue
        old = open(path, encoding="utf-8").read()
        new = patch_html(old)
        if new != old:
            open(path, "w", encoding="utf-8").write(new)
            changed += 1
    return changed


# --------------------------------------------------------------- 4. sitemap
def patch_sitemaps():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<sitemap>\s*<loc>[^<]*sitemap-cop31\.xml</loc>.*?</sitemap>", "", s, flags=re.S)
    open(p, "w", encoding="utf-8").write(s)
    p = os.path.join(ROOT, "robots.txt")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"Sitemap: \S*sitemap-cop31\.xml\n", "", s)
    open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    delete_pages()
    update_vercel()
    update_netlify()
    n = patch_site()
    patch_sitemaps()
    print(f"COP31 retired; {n} HTML files patched")
