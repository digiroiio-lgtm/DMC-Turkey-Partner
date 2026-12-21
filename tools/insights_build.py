#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""News hub: build fact-locked Insights articles from JSON specs.

Usage: python3 tools/insights_build.py            build every content/insights/*.json
       python3 tools/insights_build.py --check    validate only, write nothing

Each spec in content/insights/ describes one article in one language (en or
de; more languages are added to LANGS). The scheduled news-hub run
(docs/news-hub.md) researches industry news with Tavily, writes a spec, runs
this tool and opens a draft pull request. Nothing is published until a person
merges that pull request.

Fact lock ("rakamları sabit tut"):
  * Every external figure lives in the spec's "facts" with the source it came
    from. Prose refers to it as {{fact_id}}; the builder prints the value and a
    numbered citation link. The same value is used everywhere it appears.
  * Prose may contain no other digits, except years (2000–2039) and figures
    listed in "own_figures", which must already be published on this site
    (checked by tests/test_insights_hub.py).
  * Every source URL must be on a domain allowed in content/news-hub/sources.json.

Translations share a "key"; pages with the same key get reciprocal hreflang
(x-default = the English page). Output: the article page, a card on the
language hub, the insights sitemap and llms.txt. Idempotent.
"""

import glob
import html as htmllib
import json
import os
import re
import sys
from datetime import date
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cop31_common import SITE, esc  # noqa: E402
import market_pages_build as mp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS = os.path.join(ROOT, "content", "insights")
SOURCES = os.path.join(ROOT, "content", "news-hub", "sources.json")
PLACEHOLDER = re.compile(r"\{\{([a-z0-9_]+)\}\}")
YEAR = re.compile(r"\b20[0-3]\d\b")

MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
           "November", "Dezember"],
    "pl": ["styczeń", "luty", "marzec", "kwiecień", "maj", "czerwiec", "lipiec", "sierpień", "wrzesień",
           "październik", "listopad", "grudzień"],
    "tr": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım",
           "Aralık"],
}
MONTHS_GENITIVE = {
    "pl": ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września",
           "października", "listopada", "grudnia"],
}

LANGS = {
    "en": dict(
        prefix="/insights/", chrome="insights/turkey-mice-cost-guide-2026/index.html",
        crumbs=[("Home", "/"), ("Insights", "/insights/")], hub_file="insights/index.html",
        published="Published", updated="Updated", sources_h="Sources", faq_h="Frequently Asked Questions",
        cta_h="Planning a Group Programme in Turkey?",
        cta_p="Send us your dates, group size and destination. We reply within 1 business day and send a detailed proposal in 3–5 business days.",
        cta_btn=("Request a Proposal", "/request-proposal/"),
        partner=('Agency or incentive house? See <a href="/white-label-dmc-turkey/">white-label DMC support</a> '
                 'or <a href="/agency-partners/">become an agency partner</a>.'),
        note="Figures are quoted from the sources listed below and were checked on the date shown; they are not DMC Turkey Partner data unless stated.",
        lead="News Hub", english_link=None,
    ),
    "de": dict(
        prefix="/de/einblicke/", chrome="de/dmc-tuerkei/index.html",
        crumbs=[("Startseite", "/"), ("DMC Türkei", "/de/dmc-tuerkei/")], hub_file="de/dmc-tuerkei/index.html",
        published="Veröffentlicht", updated="Aktualisiert", sources_h="Quellen", faq_h="Häufige Fragen",
        cta_h="Sie planen ein Gruppenprogramm in der Türkei?",
        cta_p="Nennen Sie uns Termine, Gruppengröße und Zielort. Wir melden uns innerhalb eines Werktags und senden ein detailliertes Angebot innerhalb von 3–5 Werktagen.",
        cta_btn=("Anfrage senden", "/de/dmc-tuerkei/#anfrage"),
        partner=('Agentur oder Incentive-Haus? Siehe <a href="/de/white-label-dmc-tuerkei/">White-Label-DMC Türkei</a>.'),
        note="Die Zahlen stammen aus den unten genannten Quellen und wurden am angegebenen Datum geprüft; sie sind keine Daten von DMC Turkey Partner, sofern nicht anders angegeben.",
        lead="News Hub DE", english_link='<a href="/dmc-turkey/" hreflang="en" lang="en">English</a>',
        hub_h2="Neueste Beiträge", hub_anchor='    <section class="page-section">\n      <h2>Unsere Zielorte</h2>',
    ),
    "pl": dict(
        prefix="/pl/analizy/", chrome="pl/dmc-turcja/index.html",
        crumbs=[("Strona główna", "/"), ("DMC Turcja", "/pl/dmc-turcja/")], hub_file="pl/dmc-turcja/index.html",
        published="Opublikowano", updated="Aktualizacja", sources_h="Źródła", faq_h="Najczęstsze pytania",
        cta_h="Planują Państwo wyjazd firmowy lub event w Turcji?",
        cta_p="Prosimy podać termin, wielkość grupy i destynację. Odpowiadamy w ciągu 1 dnia roboczego, a szczegółową ofertę przesyłamy w ciągu 3–5 dni roboczych.",
        cta_btn=("Wyślij zapytanie", "/pl/dmc-turcja/#zapytanie"),
        partner=('Agencja lub organizator incentive? Zob. <a href="/pl/white-label-dmc-turcja/">white-label DMC w Turcji</a>.'),
        note="Liczby pochodzą z wymienionych niżej źródeł i zostały sprawdzone we wskazanym dniu; nie są danymi DMC Turkey Partner, chyba że zaznaczono inaczej.",
        lead="News Hub PL", english_link='<a href="/dmc-turkey/" hreflang="en" lang="en">English</a>',
        hub_h2="Najnowsze artykuły", hub_anchor='    <section class="page-section">\n      <h2>Najczęstsze pytania</h2>',
    ),
    "tr": dict(
        prefix="/tr/analizler/", chrome="tr/dmc-turkiye/index.html",
        crumbs=[("Ana Sayfa", "/"), ("DMC Türkiye", "/tr/dmc-turkiye/")], hub_file="tr/dmc-turkiye/index.html",
        published="Yayın tarihi", updated="Güncelleme", sources_h="Kaynaklar", faq_h="Sık Sorulan Sorular",
        cta_h="Türkiye'de bir grup programı veya etkinlik mi planlıyorsunuz?",
        cta_p="Tarihleri, kişi sayısını ve destinasyonu paylaşın. 1 iş günü içinde dönüş yapıyor, ayrıntılı teklifi 3–5 iş günü içinde gönderiyoruz.",
        cta_btn=("Teklif İsteyin", "/tr/dmc-turkiye/#teklif"),
        partner=('Ajans veya incentive firması mısınız? Müşteri ilişkisi sizde kalırken Türkiye operasyonunu biz yürütürüz: '
                 '<a href="/tr/kurumsal-etkinlik-organizasyonu/">kurumsal etkinlik organizasyonu</a>.'),
        note="Rakamlar aşağıdaki kaynaklardan alınmış ve belirtilen tarihte kontrol edilmiştir; aksi belirtilmedikçe DMC Turkey Partner verisi değildir.",
        lead="News Hub TR", english_link='<a href="/dmc-turkey/" hreflang="en" lang="en">English</a>',
        hub_h2="Son analizler", hub_anchor='    <section class="page-section">\n      <h2>Sık Sorulan Sorular</h2>',
    ),
}
ACCESSED = {"en": "accessed", "de": "abgerufen", "pl": "dostęp", "tr": "erişim"}

HUB_MARKERS = {"en": ("<!-- news-hub:begin -->", "<!-- news-hub:end -->"),
               "de": ("<!-- news-hub-de:begin -->", "<!-- news-hub-de:end -->"),
               "pl": ("<!-- news-hub-pl:begin -->", "<!-- news-hub-pl:end -->"),
               "tr": ("<!-- news-hub-tr:begin -->", "<!-- news-hub-tr:end -->")}


# --- loading and validation ----------------------------------------------------

def load_sources():
    with open(SOURCES, encoding="utf-8") as handle:
        cfg = json.load(handle)
    allowed = [d for group in cfg["allowed"].values() for d in group]
    return allowed, cfg["blocked"]


def domain_ok(url, allowed, blocked):
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if any(host == b or host.endswith("." + b) for b in blocked):
        return False
    return any(host == a or host.endswith("." + a) for a in allowed)


def load_specs():
    specs = []
    for path in sorted(glob.glob(os.path.join(SPECS, "*.json"))):
        with open(path, encoding="utf-8") as handle:
            spec = json.load(handle)
        spec["_file"] = os.path.relpath(path, ROOT)
        specs.append(spec)
    return specs


def path_of(spec):
    return LANGS[spec["lang"]]["prefix"] + spec["slug"] + "/"


def prose_strings(spec):
    """Every piece of article text a reader sees, except the source list."""
    out = [spec["title"], spec["description"], spec["h1"], spec["lede"], spec["card"]]
    for s in spec["sections"]:
        out.append(s["h2"])
        out.extend(s.get("paragraphs", []))
        out.extend(s.get("list", []))
    for q, a in spec.get("faq", []):
        out.extend([q, a])
    return out


def validate(spec, allowed, blocked):
    """Return a list of problems; empty when the spec may be published."""
    problems = []
    need = ["key", "lang", "slug", "type", "published", "updated", "title", "description", "h1", "crumb", "lede",
            "card", "facts", "sources", "sections"]
    for k in need:
        if k not in spec:
            problems.append("missing field %r" % k)
    if problems:
        return problems
    if spec["lang"] not in LANGS:
        problems.append("unknown lang %r" % spec["lang"])
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", spec["slug"]):
        problems.append("slug must be lowercase-hyphenated: %r" % spec["slug"])
    try:
        title, description = fill(spec["title"], spec, plain=True), fill(spec["description"], spec, plain=True)
    except KeyError as e:
        return ["unknown fact %s in title/description" % e]
    if not 25 <= len(title) <= 65:
        problems.append("title %d chars (25–65)" % len(title))
    if not 70 <= len(description) <= 160:
        problems.append("description %d chars (70–160)" % len(description))
    ids = {s["id"] for s in spec["sources"]}
    for s in spec["sources"]:
        if not domain_ok(s["url"], allowed, blocked):
            problems.append("source not on an allowed domain: %s" % s["url"])
        if not s.get("accessed"):
            problems.append("source %s has no 'accessed' date" % s["id"])
    for fid, f in spec["facts"].items():
        if f.get("source") not in ids:
            problems.append("fact %s cites unknown source %r" % (fid, f.get("source")))
        if not f.get("value") or not f.get("claim"):
            problems.append("fact %s needs value and claim" % fid)
    used = set()
    own = spec.get("own_figures", [])
    for text in prose_strings(spec):
        for fid in PLACEHOLDER.findall(text):
            used.add(fid)
            if fid not in spec["facts"]:
                problems.append("unknown fact {{%s}}" % fid)
        rest = PLACEHOLDER.sub("", text)
        for figure in own:
            rest = rest.replace(figure, "")
        rest = YEAR.sub("", rest)
        if re.search(r"\d", rest):
            problems.append("unsourced digit in: %s" % text[:90])
    for fid in spec["facts"]:
        if fid not in used:
            problems.append("fact %s is never used" % fid)
    return problems


# --- rendering -------------------------------------------------------------------

def human_date(iso, lang):
    d = date.fromisoformat(iso)
    if lang in MONTHS_GENITIVE:
        return "%d %s %d" % (d.day, MONTHS_GENITIVE[lang][d.month - 1], d.year)
    return "%d %s %d" % (d.day, MONTHS[lang][d.month - 1], d.year) if lang in ("en", "tr") else \
        "%d. %s %d" % (d.day, MONTHS[lang][d.month - 1], d.year)


def fill(text, spec, plain=False):
    order = {s["id"]: i + 1 for i, s in enumerate(spec["sources"])}

    def repl(m):
        f = spec["facts"][m.group(1)]
        if plain:
            return f["value"]
        n = order[f["source"]]
        return '%s<sup class="cite"><a href="#source-%d">[%d]</a></sup>' % (esc(f["value"]), n, n)
    return PLACEHOLDER.sub(repl, text)


def chrome(lang):
    with open(os.path.join(ROOT, LANGS[lang]["chrome"]), encoding="utf-8") as handle:
        page = handle.read()
    identity = re.search(r"<!-- site-identity:begin -->.*?<!-- site-identity:end -->", page, re.S).group(0)
    header = page[page.index("<body>"): page.index('<main id="main-content">')]
    footer = page[page.index("</main>") + len("</main>"):]
    return identity, header, footer


def schema(spec, crumbs, alternates):
    url = SITE + path_of(spec)
    article = {
        "@context": "https://schema.org", "@type": "Article", "headline": fill(spec["h1"], spec, plain=True),
        "description": fill(spec["description"], spec, plain=True), "inLanguage": spec["lang"], "url": url, "mainEntityOfPage": url,
        "datePublished": spec["published"], "dateModified": spec["updated"],
        "author": {"@id": SITE + "/#organization"}, "publisher": {"@id": SITE + "/#organization"},
        "isPartOf": {"@id": SITE + "/#website"},
        "citation": [s["url"] for s in spec["sources"]],
    }
    if len(alternates) > 1:
        article["workTranslation" if spec["lang"] == "en" else "translationOfWork"] = [
            {"@id": SITE + p} for l, p in alternates if l != spec["lang"] and (spec["lang"] == "en" or l == "en")]
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p}
                              for i, (n, p) in enumerate(crumbs)]}
    blocks = [article, bc]
    if spec.get("faq"):
        blocks.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": fill(q, spec, plain=True),
             "acceptedAnswer": {"@type": "Answer", "text": fill(a, spec, plain=True)}} for q, a in spec["faq"]]})
    return "\n".join('  <script type="application/ld+json">\n  %s\n  </script>'
                     % json.dumps(b, ensure_ascii=False, separators=(",", ":")) for b in blocks)


def render(spec, alternates):
    L = LANGS[spec["lang"]]
    path = path_of(spec)
    crumbs = L["crumbs"] + [(spec["crumb"], path)]
    hreflang = ""
    if len(alternates) > 1:
        tags = ['  <link rel="alternate" hreflang="%s" href="%s%s">' % (l, SITE, p) for l, p in alternates]
        en = dict(alternates).get("en")
        if en:
            tags.append('  <link rel="alternate" hreflang="x-default" href="%s%s">' % (SITE, en))
        hreflang = "\n".join(tags)
    identity, header, footer = chrome(spec["lang"])
    head = mp.head(spec["lang"], fill(spec["title"], spec, plain=True), fill(spec["description"], spec, plain=True), path, L["lead"], "Insights",
                   schema(spec, crumbs, alternates), hreflang)
    head = head.replace('content="market-landing"', 'content="insight"').replace('property="og:type" content="website"',
                                                                                 'property="og:type" content="article"')
    head = head.replace("</head>", identity + "\n</head>")

    parts = [mp.crumbs_html(crumbs),
             '    <section class="page-section work-detail-hero">',
             '      <p class="work-card__category">%s · %s <time datetime="%s">%s</time></p>'
             % (esc(spec["type"]), L["published"], spec["published"], human_date(spec["published"], spec["lang"])),
             "      <h1>%s</h1>" % fill(spec["h1"], spec, plain=True),
             '      <p class="page-section__lede">%s</p>' % fill(spec["lede"], spec),
             '      <p class="reviewed-note">%s: <time datetime="%s">%s</time>. %s</p>'
             % (L["updated"], spec["updated"], human_date(spec["updated"], spec["lang"]), L["note"]),
             "    </section>"]
    for s in spec["sections"]:
        body = ["    <section class=\"page-section\">", "      <h2>%s</h2>" % fill(s["h2"], spec, plain=True)]
        body += ["      <p>%s</p>" % fill(p, spec) for p in s.get("paragraphs", [])]
        if s.get("list"):
            body.append("      <ul>%s</ul>" % "".join("<li>%s</li>" % fill(i, spec) for i in s["list"]))
        body.append("    </section>")
        parts.append("\n".join(body))
    if spec.get("faq"):
        parts.append(mp.faq_html(L["faq_h"], [(fill(q, spec, plain=True), fill(a, spec, plain=True)) for q, a in spec["faq"]]))
    parts.append('    <section class="page-section" data-cta-location="closing">\n      <h2>%s</h2>\n      <p>%s</p>\n'
                 '      <div class="hero-actions"><a class="btn btn--primary" href="%s">%s</a></div>\n'
                 '      <p class="section-more">%s</p>\n    </section>'
                 % (L["cta_h"], L["cta_p"], L["cta_btn"][1], L["cta_btn"][0], L["partner"]))
    if spec.get("related"):
        parts.append('    <section class="page-section">\n      <p class="cluster-links">%s</p>\n    </section>'
                     % "".join('<a href="%s">%s</a>' % (h, esc(t)) for t, h in spec["related"]))
    items = "".join(
        '<li id="source-%d">%s — <a href="%s" rel="noopener" target="_blank">%s</a>%s (%s %s)</li>'
        % (i + 1, esc(s["name"]), esc(s["url"]), esc(urlparse(s["url"]).hostname),
           (", " + esc(s["published"])) if s.get("published") else "",
           ACCESSED[spec["lang"]], s["accessed"])
        for i, s in enumerate(spec["sources"]))
    parts.append('    <section class="page-section" id="sources">\n      <h2>%s</h2>\n      <ol class="source-list">%s</ol>\n    </section>'
                 % (L["sources_h"], items))

    if L["english_link"]:
        en = dict(alternates).get("en", "/dmc-turkey/")
        footer = footer.replace(L["english_link"], '<a href="%s" hreflang="en" lang="en">English</a>' % en)
    return head + "\n" + header + '<main id="main-content">\n' + "\n".join(parts) + "\n  </main>" + footer


# --- hubs, sitemap, llms.txt ------------------------------------------------------

def card(spec):
    d = date.fromisoformat(spec["published"])
    return ('        <article class="card">\n          <p class="work-card__category">%s · %s %d</p>\n'
            '          <h3><a href="%s">%s</a></h3>\n          <p>%s</p>\n        </article>\n'
            % (esc(spec["type"]), MONTHS[spec["lang"]][d.month - 1], d.year, path_of(spec),
               esc(fill(spec["h1"], spec, plain=True)), esc(fill(spec["card"], spec, plain=True))))


def update_hub(lang, specs):
    begin, end = HUB_MARKERS[lang]
    path = os.path.join(ROOT, LANGS[lang]["hub_file"])
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    text = re.sub(r"[ \t]*" + re.escape(begin) + r".*?" + re.escape(end) + r"\n", "", text, flags=re.S)
    mine = sorted((s for s in specs if s["lang"] == lang), key=lambda s: s["published"], reverse=True)
    if mine:
        cards = "".join(card(s) for s in mine)
        if lang == "en":
            anchor = text.index('<div class="card-grid">', text.index("<h2>Latest Insights</h2>")) + len('<div class="card-grid">\n')
            text = text[:anchor] + "        %s\n%s        %s\n" % (begin, cards, end) + text[anchor:]
        else:
            block = ('    %s\n    <section class="page-section">\n      <h2>%s</h2>\n'
                     '      <div class="card-grid">\n%s      </div>\n    </section>\n    %s\n') % (begin, LANGS[lang]["hub_h2"], cards, end)
            anchor = text.index(LANGS[lang]["hub_anchor"])
            text = text[:anchor] + block + text[anchor:]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def update_sitemap(specs):
    path = os.path.join(ROOT, "sitemap-insights.xml")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    for s in specs:
        loc = "<loc>%s%s</loc>" % (SITE, path_of(s))
        if loc not in text:
            text = text.replace("</urlset>", "  <url>\n    %s\n    <lastmod>%s</lastmod>\n  </url>\n</urlset>" % (loc, s["updated"]))
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def update_llms(specs):
    path = os.path.join(ROOT, "llms.txt")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    begin, end = "<!-- news-hub:begin -->", "<!-- news-hub:end -->"
    text = re.sub(re.escape(begin) + r".*?" + re.escape(end) + r"\n", "", text, flags=re.S)
    lines = ["- [%s](%s%s): %s" % (fill(s["h1"], s, plain=True), SITE, path_of(s), fill(s["card"], s, plain=True))
             for s in sorted(specs, key=lambda s: (s["published"], s["lang"]), reverse=True)]
    if lines:
        anchor = text.index("\n", text.index("## Guides & Insights")) + 1
        text = text[:anchor] + begin + "\n" + "\n".join(lines) + "\n" + end + "\n" + text[anchor:]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def main():
    allowed, blocked = load_sources()
    specs = load_specs()
    failed = False
    seen = set()
    for s in specs:
        problems = validate(s, allowed, blocked)
        key = path_of(s) if "slug" in s and s.get("lang") in LANGS else None
        if key and key in seen:
            problems.append("duplicate path %s" % key)
        seen.add(key)
        for p in problems:
            print("%s: %s" % (s["_file"], p))
            failed = True
    if failed:
        return 1
    if "--check" in sys.argv:
        print("%d insight specs valid" % len(specs))
        return 0
    by_key = {}
    for s in specs:
        by_key.setdefault(s["key"], []).append((s["lang"], path_of(s)))
    for s in specs:
        alternates = sorted(by_key[s["key"]], key=lambda a: a[0] != "en")
        out = os.path.join(ROOT, path_of(s).strip("/"), "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as handle:
            handle.write(render(s, alternates) + "\n")
        print("wrote %s" % path_of(s))
    for lang in LANGS:
        update_hub(lang, specs)
    update_sitemap(specs)
    update_llms(specs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
