#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the German (de) service pages under /de/.

Usage: python3 tools/de_pages_build.py

Writes thirteen German pages, each the translation of an English page, chosen
by German search demand (Semrush, database "de", December 2026):

  /de/antalya-flughafen-transfer/   <- /antalya-airport-transfers-group-transport/
                                       ("antalya flughafen transfer" 2,400/month)
  /de/dmc-antalya/                  <- /destinations/antalya/
  /de/mice-tuerkei/                 <- /mice-turkey/
  /de/incentive-reisen-tuerkei/     <- /incentive-travel-turkey/  ("incentive reisen" 590)
  /de/gruppenreisen-tuerkei/        <- /group-travel-turkey/      ("gruppenreise türkei" 70)
  /de/firmenevents-tuerkei/         <- /corporate-events-turkey/  ("firmenevents" 1,300)
  /de/dmc-belek/                    <- /destinations/belek/       ("belek hotels" 1,600)
  /de/white-label-dmc-tuerkei/      <- /white-label-dmc-turkey/
  /de/eventkosten-antalya/          <- /event-costs/antalya/
  /de/dmc-istanbul/                 <- /destinations/istanbul/    ("istanbul reise" 1,000)
  /de/dmc-kappadokien/              <- /destinations/cappadocia/  ("kappadokien ballonfahrt" 720,
                                       "kappadokien rundreise" 480)
  /de/dmc-bodrum/                   <- /destinations/bodrum/      ("bodrum hotel" 2,400, "bodrum urlaub" 1,300)
  /de/eventproduktion-tuerkei/      <- /services/event-production/ ("veranstaltungstechnik" 3,600,
                                       "eventtechnik" 590, "eventproduktion" 210)

The German header and footer are taken from /de/dmc-tuerkei/ (already
translated and post-processed by the site tools), with menu links pointed at
the German pages. Every page carries hreflang de <-> en + x-default (English);
the matching tags are written into the English pages between
<!-- hreflang:begin/end --> markers. The /de/dmc-tuerkei/ hub gets a block
linking to all pages.

Only facts already published on the English pages are used: no new prices,
capacities or promises. The copy should be reviewed by a native German
speaker before it is promoted. Idempotent.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cop31_common import SITE, esc  # noqa: E402
from cop31_render import ROOT, table  # noqa: E402
import hreflang_clusters as hc  # noqa: E402
import market_pages_build as mp  # noqa: E402

UPDATED_ISO = "2026-12-05"
HUB = mp.DE_PATH
HUB_FILE = os.path.join(ROOT, "de", "dmc-tuerkei", "index.html")
HB, HE = "<!-- hreflang:begin -->", "<!-- hreflang:end -->"
LB, LE = "<!-- de-pages:begin -->", "<!-- de-pages:end -->"

# English page -> German page. Used for hreflang and to point the German menu
# at German pages wherever one exists.
PEERS = {
    "/antalya-airport-transfers-group-transport/": "/de/antalya-flughafen-transfer/",
    "/destinations/antalya/": "/de/dmc-antalya/",
    "/mice-turkey/": "/de/mice-tuerkei/",
    "/incentive-travel-turkey/": "/de/incentive-reisen-tuerkei/",
    "/group-travel-turkey/": "/de/gruppenreisen-tuerkei/",
    "/corporate-events-turkey/": "/de/firmenevents-tuerkei/",
    "/destinations/belek/": "/de/dmc-belek/",
    "/white-label-dmc-turkey/": "/de/white-label-dmc-tuerkei/",
    "/event-costs/antalya/": "/de/eventkosten-antalya/",
    "/destinations/istanbul/": "/de/dmc-istanbul/",
    "/destinations/cappadocia/": "/de/dmc-kappadokien/",
    "/destinations/bodrum/": "/de/dmc-bodrum/",
    "/services/event-production/": "/de/eventproduktion-tuerkei/",
}
LABEL = {
    "/de/antalya-flughafen-transfer/": "Antalya Flughafen Transfer",
    "/de/dmc-antalya/": "DMC Antalya",
    "/de/mice-tuerkei/": "MICE Türkei",
    "/de/incentive-reisen-tuerkei/": "Incentive-Reisen Türkei",
    "/de/gruppenreisen-tuerkei/": "Gruppenreisen Türkei",
    "/de/firmenevents-tuerkei/": "Firmenevents Türkei",
    "/de/dmc-belek/": "DMC Belek",
    "/de/white-label-dmc-tuerkei/": "White-Label-DMC Türkei",
    "/de/eventkosten-antalya/": "Eventkosten Antalya",
    "/de/dmc-istanbul/": "DMC Istanbul",
    "/de/dmc-kappadokien/": "DMC Kappadokien",
    "/de/dmc-bodrum/": "DMC Bodrum",
    "/de/eventproduktion-tuerkei/": "Eventproduktion Türkei",
}
MENU_LABELS = {
    ">Antalya DMC<": ">DMC Antalya<",
    ">Transfers &amp; Transport<": ">Flughafentransfer &amp; Transport<",
}


# --- chrome ----------------------------------------------------------------------

def _read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def localise_links(fragment):
    """Point menu/footer links at German pages where they exist."""
    for en, de in PEERS.items():
        fragment = fragment.replace('href="%s"' % en, 'href="%s"' % de)
    for old, new in MENU_LABELS.items():
        fragment = fragment.replace(old, new)
    return fragment


def chrome():
    hub = _read(HUB_FILE)
    identity = re.search(r"<!-- site-identity:begin -->.*?<!-- site-identity:end -->", hub, re.S).group(0)
    header = hub[hub.index("<body>"): hub.index('<main id="main-content">')]
    footer = hub[hub.index("</main>") + len("</main>"):]
    return identity, localise_links(header), localise_links(footer)


# --- page parts ------------------------------------------------------------------

def hreflang(de, en):
    """Full cluster from tools/hreflang_clusters.py (de, en and any other translation)."""
    return hc.block(de).rstrip("\n")


def schema(p, crumbs):
    blocks = mp.schema("de", p["h1"], p["path"], p["description"], crumbs, p["faq"])
    return blocks.replace('"dateModified":"%s"' % mp.UPDATED_ISO, '"dateModified":"%s"' % UPDATED_ISO)


def section(h2, *inner):
    return "\n".join(['    <section class="page-section">', "      <h2>%s</h2>" % h2]
                     + ["      " + i for i in inner] + ["    </section>"])


def form(p):
    L = dict(FORM, name="de-%s-brief" % p["path"].strip("/").split("/")[-1])
    return mp.form_html(L, "de-" + p["path"].strip("/").split("/")[-1][:12])


def more_links(path, en):
    links = "".join('<a href="%s">%s</a>' % (u, LABEL[u]) for u in LABEL if u != path)
    return ('    <section class="page-section">\n      <h2>Weitere Seiten auf Deutsch</h2>\n'
            '      <p class="cluster-links"><a href="%s">DMC Türkei</a>%s</p>\n'
            '      <p class="section-more">Diese Seite auf Englisch: <a href="%s" hreflang="en" lang="en">English version</a>.</p>\n'
            "    </section>") % (HUB, links, en)


def render(p, identity, header, footer):
    crumbs = [("Startseite", "/"), ("DMC Türkei", HUB), (p["crumb"], p["path"])]
    head = mp.head("de", p["title"], p["description"], p["path"], p["lead"], p["interest"],
                   schema(p, crumbs), hreflang(p["path"], p["en"]))
    head = head.replace("</head>", identity + "\n</head>")
    hero = "\n".join([
        mp.crumbs_html(crumbs),
        '    <section class="page-section" data-cta-location="hero">',
        "      <h1>%s</h1>" % p["h1"],
        '      <p class="reviewed-note">Stand: <time datetime="2026-12">Dezember 2026</time></p>',
        '      <p class="page-section__lede">%s</p>' % p["lede"],
        '      <div class="hero-actions"><a class="btn btn--primary" href="#anfrage">%s</a></div>' % p.get("cta", "Angebot anfragen"),
        "    </section>",
    ])
    body = "\n".join([hero] + p["sections"] + [mp.faq_html("Häufige Fragen", p["faq"]), form(p), more_links(p["path"], p["en"])])
    footer = footer.replace('<a href="/dmc-turkey/" hreflang="en" lang="en">English</a>',
                            '<a href="%s" hreflang="en" lang="en">English</a>' % p["en"])
    return head + "\n" + header + '<main id="main-content">\n' + body + "\n  </main>" + footer


# --- form labels (same field names and values as every other form) ---------------

FORM = dict(
    h2="Anfrage senden",
    lede="Nennen Sie uns Zielort, Gruppengröße und Reisedaten. Wir melden uns innerhalb eines Werktags.",
    name_l="Ihr Name", company_l="Unternehmen", email_l="Geschäftliche E-Mail", dest_l="Zielort",
    dest_ph="Zielort auswählen", group_l="Ungefähre Gruppengröße", group_ph="Größe auswählen",
    type_l="Projektart", type_ph="Projektart auswählen", dates_l="Reise- / Veranstaltungsdaten", start="Startdatum",
    end="Enddatum", unconf="Termine noch nicht bestätigt", brief_l="Kurze Projektbeschreibung", optional="optional",
    brief_ph="3-tägiges Incentive-Programm für rund 120 Gäste in Antalya ...",
    privacy='Wir verwenden Ihre Kontaktdaten, um Ihre Anfrage zu beantworten, wie in unserer <a href="/privacy-policy/">Datenschutzerklärung</a> (Englisch) beschrieben. Ein Angebot ist keine Buchung. Bitte senden Sie keine Pass-, Zahlungskarten- oder sensiblen personenbezogenen Daten.',
    submit="Anfrage senden", ok_h="Vielen Dank – wir haben Ihre Anfrage erhalten.",
    ok_p="Wir melden uns innerhalb eines Werktags und senden Ihr detailliertes Angebot innerhalb von 3–5 Werktagen.",
    s0="Unter 20", s_nc="Noch nicht bestätigt", cappadocia="Kappadokien", multi="Mehrere Zielorte", nd="Noch nicht entschieden",
    t_conf="Meeting / Konferenz", t_inc="Incentive-Reise", t_corp="Firmenevent", t_grp="Gruppenreise",
    t_wl="White-Label-DMC-Unterstützung", t_oth="Sonstiges",
    i18n={
        "sending": "Wird gesendet…",
        "sent": "Anfrage gesendet",
        "error": "Ihre Anfrage konnte nicht gesendet werden. Ihre Angaben sind weiterhin vorhanden: Bitte versuchen Sie es erneut oder schreiben Sie an hello@dmcturkeypartner.com.",
        "datesRequired": "Bitte geben Sie Ihre Reise- bzw. Veranstaltungsdaten ein oder wählen Sie „Termine noch nicht bestätigt“.",
        "dateOrder": "Das Enddatum darf nicht vor dem Startdatum liegen.",
        "modalClose": "Schließen",
        "modalTitle": "Vielen Dank!",
        "modalSub": "Wir haben Ihre Anfrage erhalten.",
        "modalDesc": "Wir melden uns innerhalb eines Werktags und senden Ihr detailliertes Angebot innerhalb von 3–5 Werktagen.",
        "modalFasterTitle": "Schneller eine Antwort?",
        "modalFasterText": "Bei dringenden Anfragen oder für ein schnelleres Gespräch erreichen Sie unser Team auch direkt über WhatsApp.",
        "modalWhatsapp": "Weiter auf WhatsApp",
        "modalBack": "Zurück zur Website",
        "modalNote": "Ihre Anfrage wurde bereits gesendet. Sie müssen sie nicht erneut senden.",
        "whatsappMessage": "Hallo DMC Turkey Partner, ich habe soeben über Ihre Website eine Event-Anfrage gesendet. Ich möchte meine Anforderungen gerne mit Ihrem Team besprechen.",
    },
    expect="<li>Antwort innerhalb eines Werktags</li><li>Detailliertes Angebot in 3–5 Werktagen</li><li>Feste Ansprechperson nach Bestätigung</li>",
)

AGENCY = ("DMC Turkey Partner wird betrieben von ANTALYA GOLF MCD TRAVEL (PMR Turizm İnşaat Ticaret Ltd. Şti.), "
          "TÜRSAB-registrierte Reiseagentur Nr. 12434, mit Büro in Muratpaşa, Antalya.")
PRICE_NOTE = ('<p class="price-note">Unverbindliche Richtpreise pro Fahrzeug in EUR, zzgl. anfallender Steuern. Der '
              "endgültige Preis hängt von bestätigter Strecke, Terminen, Gepäck und Fahrzeugverfügbarkeit ab.</p>")
COST_NOTE = ('<p class="price-note">Unverbindliche Planungswerte pro Person, ohne Flüge, für Gruppen von 50–150 Personen '
             "in der Zwischensaison (April–Juni, September–November). In der Hochsaison (Juli–August) gilt ein Aufschlag "
             "von 15–25 %.</p>")


# --- pages -----------------------------------------------------------------------

PAGES = []

PAGES.append(dict(
    path="/de/antalya-flughafen-transfer/", en="/antalya-airport-transfers-group-transport/",
    title="Antalya Flughafen Transfer | Preise pro Fahrzeug für Gruppen",
    description="Antalya Flughafen Transfer für Gruppen: Limousine €70, Van €90, Minibus €160, Reisebus €320 pro "
                "Fahrzeug. Meet & Greet, Shuttles und Fahrzeuge mit Fahrer.",
    h1="Antalya Flughafen Transfer: Gruppentransfers, Shuttles und Fahrzeuge mit Fahrer",
    crumb="Antalya Flughafen Transfer", lead="DE Transfer Antalya", interest="Airport Transfers Antalya",
    lede="Wir organisieren Flughafentransfers, Gruppentransport und Fahrzeuge mit Fahrer in Antalya für Konferenzen, "
         "Incentives, Messen und Eventteams – von der VIP-Limousine bis zum Reisebus für 50 Gäste, abgerechnet pro "
         "Fahrzeug, nicht pro Person.",
    sections=[
        section("Ankunft am Flughafen Antalya (AYT)",
                "<p>Der Flughafen Antalya (AYT) ist der Ankunftsort fast jeder internationalen Gruppe. Er liegt im Osten "
                "der Stadt, nahe Lara, Kundu und dem Resort-Korridor von Belek. Hotels in der Stadt erreichen Sie in "
                "15–30 Minuten, die Resorts in Belek in 30–45 Minuten bei normalem Verkehr.</p>",
                "<ul><li>Konferenz- und Incentive-Ankünfte konzentrieren sich auf ein oder zwei Tage – genau dann ist "
                "der Flughafen am vollsten.</li><li>Gruppen auf mehreren Flügen lassen sich mit Meet-&amp;-Greet-Punkt "
                "und gestaffelten Fahrzeugen deutlich leichter abwickeln als mit Einzelbuchungen.</li><li>Teams mit "
                "Equipment brauchen Fahrzeuge nach Ladung, nicht nach Personenzahl.</li><li>Abreisetage sind ebenso "
                "konzentriert – buchen Sie den Rücktransfer zusammen mit der Ankunft.</li></ul>"),
        section("Antalya Flughafen Transfer: Preise pro Fahrzeug",
                "<p>Richtpreise für eine einfache Fahrt zwischen dem Flughafen Antalya und Ihrem Hotel oder Veranstaltungsort.</p>",
                table("Antalya Flughafentransfer, Preise pro Fahrzeug (EUR)", ["Fahrzeug und Kapazität", "Flughafentransfer, einfache Fahrt"], [
                    ["Limousine, bis 3 Personen", "€70"], ["Van, bis 6 Personen", "€90"],
                    ["Minibus, bis 19 Personen", "€160"], ["Midibus, bis 27 Personen", "€240"],
                    ["Reisebus, bis 50 Personen*", "€320"]]),
                "<p><strong>Inklusive:</strong> einfache Fahrt, ein Zielpunkt, bis 35 km; Meet &amp; Greet und bis zu "
                "60 Minuten Wartezeit nach der Landung. Zusätzliche Wartezeit für Limousine oder Van: €20 pro Stunde. "
                "*Die endgültige Kapazität wird nach Gepäck und einem eventuell benötigten Sitz für die Reiseleitung bestätigt.</p>",
                PRICE_NOTE),
        section("Tages-Shuttle und Fahrzeug mit Fahrer",
                table("Tages-Shuttle und Ganztagesfahrzeug in Antalya (EUR)", ["Fahrzeug und Kapazität", "Tages-Shuttle (hin und zurück)", "Ganztagesfahrzeug mit Fahrer"], [
                    ["Limousine, bis 3 Personen", "Auf Anfrage", "Auf Anfrage"], ["Van, bis 6 Personen", "Auf Anfrage", "Auf Anfrage"],
                    ["Minibus, bis 19 Personen", "€260", "€380"], ["Midibus, bis 27 Personen", "€330", "€480"],
                    ["Reisebus, bis 50 Personen*", "€450", "€650"]]),
                "<p><strong>Tages-Shuttle:</strong> eine Hin- und eine Rückfahrt; insgesamt 100 km und 4 aktive "
                "Arbeitsstunden, das Fahrzeug wartet nicht zwischen den Fahrten. <strong>Ganztagesfahrzeug:</strong> "
                "10 zusammenhängende Arbeitsstunden und 150 km, das Fahrzeug steht den ganzen Tag nur Ihrem Programm "
                "zur Verfügung. Beide Varianten sind Alternativen für denselben Tag und werden nicht zusammen berechnet.</p>",
                table("Zusatzkosten pro Fahrzeug (EUR)", ["Fahrzeug", "Zusätzliche Warte- / Arbeitsstunde", "Zusätzlicher Kilometer"], [
                    ["Limousine / Van", "€20", "€1"], ["Minibus", "€25", "€1"], ["Midibus", "€30", "€1,20"], ["Reisebus", "€40", "€1,50"]]),
                PRICE_NOTE,
                '<p class="section-more">Alle Preise im Detail (Englisch): <a href="/antalya-transfer-prices/">Antalya Transfer Prices</a>.</p>'),
        section("Fahrzeugtypen und Kapazitäten",
                table("Welches Fahrzeug für welche Gruppe?", ["Fahrzeug", "Typische Kapazität", "Geeignet für"], [
                    ["VIP-Limousine", "Bis 3 Personen mit Gepäck", "Führungskräfte, VIP-Gäste, Redner"],
                    ["Minivan", "Bis etwa 6 Personen", "Kleine Teams oder 2–3 Personen mit Equipment"],
                    ["Minibus", "Etwa 10–20 Personen", "Gemeinsam ankommende Gruppen, Crews"],
                    ["Reisebus", "Ab 25 Personen", "Große Gruppenankünfte, wiederkehrende Hotel–Venue-Fahrten"],
                    ["Transporter", "Material statt Personen", "Standelemente, AV-Koffer, Drucksachen"]]),
                "<p>Planen Sie nach der tatsächlichen Ladung: Personen plus Gepäck plus Material. Teams mit Koffern, "
                "Screens oder Standteilen buchen oft nach Kopfzahl und brauchen dann am Bordstein ein zweites Fahrzeug.</p>"),
        section("Transfer oder Fahrzeug zur Verfügung?",
                table("Einzeltransfer vs. stunden- oder tageweise Verfügung", ["", "Einzeltransfer", "Stunden- / Tagesverfügung"], [
                    ["So funktioniert es", "Ein Fahrzeug für eine bestimmte Fahrt von A nach B", "Fahrzeug und Fahrer stehen Ihnen für einen Zeitraum zur Verfügung"],
                    ["Geeignet für", "Planbare Fahrten mit Abstand", "Dichte Programme, Kundentermine, Presse, alles, was sich verschiebt"],
                    ["Wenn sich der Plan verschiebt", "Die Buchung verfällt, ein neues Fahrzeug wird nötig", "Der Fahrer wartet, der Tag geht weiter"],
                    ["Kosten pro Fahrt", "Niedriger", "Höher"],
                    ["Typischer Einsatz", "Ankunft, Abreise, einzelne Abendfahrten", "Konferenztage, Galaabende, Executive-Programme"]]),
                "<p>Die meisten Delegationen kombinieren beides: Fahrzeuge zur Verfügung für Führungskräfte und dichte "
                "Tage, Transfers für alles Planbare. Wir schlagen ein Muster auf Basis Ihres Ablaufs vor.</p>"),
        section("Meet &amp; Greet und Gruppenankünfte",
                mp.steps([
                    ("Flugliste senden", "Flugnummern, Ankunftszeiten, Personenzahl und Gepäck pro Flug."),
                    ("Ankunftsplan", "Treffpunkt, Personal vor Ort und gestaffelte Fahrzeuge statt aller gleichzeitig."),
                    ("Meet &amp; Greet", "Namentliche Begrüßung in der Ankunftshalle, Hilfe mit dem Gepäck, Wartepunkt für Frühankommende."),
                    ("Gemeinsame oder einzelne Weiterfahrt", "Gruppen werden zusammengefasst, wenn Flüge nah beieinander liegen, sonst getrennt."),
                    ("Verspätungen live", "Flugüberwachung, damit bei Verspätung kein Fahrzeug schon abgefahren ist."),
                ])),
        section("Referenzen rund um Antalya",
                "<ul><li>VakıfBank Management Summit – Firmenevent, Titanic Deluxe Golf Belek</li>"
                "<li>TEMSA Firmenevent – Calista Luxury Resort, Belek</li>"
                "<li>Eksim Holding Management Summit – Calista Luxury Resort, Belek</li></ul>",
                "<p>%s Alle Projekte mit Fotos und Umfang finden Sie unter <a href=\"/selected-works/\">Selected Works</a> (Englisch).</p>" % AGENCY),
    ],
    faq=[
        ("Was kostet ein Transfer vom Flughafen Antalya?",
         "Richtpreise pro Fahrzeug und einfache Fahrt: Limousine bis 3 Personen €70, Van bis 6 Personen €90, Minibus bis "
         "19 Personen €160, Midibus bis 27 Personen €240, Reisebus bis 50 Personen €320. Inklusive bis 35 km, Meet & Greet "
         "und bis zu 60 Minuten Wartezeit."),
        ("Wie weit ist der Flughafen Antalya von den Hotels entfernt?",
         "Hotels in der Stadt liegen 15–30 Minuten vom Terminal entfernt, die Resorts in Belek 30–45 Minuten bei normalem "
         "Verkehr. An vollen Tagen hängt die Fahrzeit stärker von Abfahrtszeit und Verkehr ab als von der Entfernung."),
        ("Können Sie Fahrzeuge für eine ganze Konferenz oder ein Incentive stellen?",
         "Ja – Limousinen, Vans, Minibusse und Reisebusse mit Fahrer, als Transfer oder zur Tagesverfügung. Der lokale "
         "Fahrerpool ist in Spitzenwochen begrenzt, daher lohnt sich eine frühe Buchung."),
        ("Was bedeutet Fahrzeug zur Verfügung?",
         "Ein Fahrzeug mit Fahrer ist Ihnen für einen Stundenblock oder einen ganzen Tag zugeordnet. Der Fahrer wartet "
         "zwischen den Fahrten, sodass eine Programmänderung keine neue Buchung erfordert."),
        ("Ist der öffentliche Nahverkehr für eine Gruppe geeignet?",
         "Straßenbahn und Busse in Antalya sind für die Innenstadt und Abende nützlich, aber keine praktische Hauptverbindung "
         "zwischen Resort-Hotels und einem Veranstaltungsort für Gäste mit festem Zeitplan."),
    ],
))

PAGES.append(dict(
    path="/de/dmc-antalya/", en="/destinations/antalya/",
    title="DMC Antalya | Tagungen, Incentives & Firmenevents vor Ort",
    description="DMC Antalya: Tagungshotels, Konferenzen, Incentives und Firmenevents in Antalya. Flughafen 13 km, Resorts "
                "für 700–1.600 Gäste, Incentives ab €550 pro Person.",
    h1="DMC Antalya: Tagungen, Incentives und Firmenevents in Antalya",
    crumb="DMC Antalya", lead="DE DMC Antalya", interest="Antalya DMC",
    lede="Antalya ist die führende Resort-Destination der Türkei für Konferenzen, Incentive-Reisen und Firmenevents. "
         "Unser Büro sitzt in Antalya: Wir übernehmen Hotels, Veranstaltungsorte, Transfers, Eventproduktion und die "
         "Betreuung vor Ort für internationale Agenturen und Unternehmen.",
    sections=[
        section("Antalya auf einen Blick",
                table("Eckdaten für Gruppenplaner", ["Thema", "Antalya"], [
                    ["Flughafen", "Antalya Airport (AYT), 13 km vom Zentrum"],
                    ["Größte Eventfläche", "EXPO Center, über 2.500 Personen"],
                    ["Beste Reisezeit", "März–Juni und September–November (18–28 °C)"],
                    ["Direktflüge (Auswahl)", "Frankfurt, Wien, London, Amsterdam, Warschau, Dubai"],
                    ["Incentive-Budget", "€550–850 pro Person (4 Nächte, Belek ab €550)"]])),
        section("Tagungshotels und Resorts in Antalya",
                "<p>Kapazitäten der größten Tagungsräume (Theater-Bestuhlung), laut unseren Zielort-Informationen:</p>",
                table("Resorts mit großen Tagungskapazitäten", ["Hotel", "Lage", "Bis zu Personen"], [
                    ["Titanic Mardan Palace", "Lara / Kundu", "1.600"], ["Rixos Premium Belek", "Belek", "1.200"],
                    ["Barut Lara", "Lara", "1.000"], ["Cornelia Diamond", "Belek", "1.000"],
                    ["Rixos Premium Antalya", "Antalya", "800"], ["Regnum Carya", "Belek", "800"],
                    ["Gloria Golf", "Belek", "700"]]),
                "<p>Die tatsächliche Kapazität hängt von Bestuhlung, Bühne und Technik ab – wir prüfen sie für Ihre Termine.</p>"),
        section("Was unsere Destination-Management-Company in Antalya übernimmt",
                mp.cards([
                    ("Hotels und Zimmerkontingente", "Resorts und Tagungshotels in Lara, Kundu, Belek und der Stadt."),
                    ('<a href="/de/antalya-flughafen-transfer/">Flughafentransfers</a>', "Meet &amp; Greet, Gruppentransfers, Shuttles und Fahrzeuge mit Fahrer."),
                    ("Eventproduktion und AV", "Bühne, Licht, Ton, LED-Wände und technische Koordination."),
                    ("Messestände", "Standbau, Pavillons, Branding und Druck für Aussteller."),
                    ("Eventpersonal", "Hostessen, Registrierung und Dolmetscher."),
                    ("Last-Minute-Unterstützung", "Kurzfristige Lösungen, wenn vor Ort etwas fehlt."),
                ])),
        section("MICE Antalya: Konferenzen, Incentives und Messen",
                "<p>Die meisten Resorts in Antalya rechnen All-inclusive ab. Sobald Hotelkategorie, Gruppengröße und "
                "Programmniveau feststehen, ist das Budget gut planbar. Für Budgets pro Person siehe "
                '<a href="/de/eventkosten-antalya/">Eventkosten Antalya</a>, für Golf-Incentives '
                '<a href="/de/dmc-belek/">DMC Belek</a>.</p>'),
        section("Referenzen in Antalya",
                "<ul><li>Anadolu Sigorta 100-Jahr-Feier – Kremlin Palace, Antalya</li>"
                "<li>CW Enerji Händler- und Vertriebstagung – Nirvana Cosmopolitan, Antalya</li>"
                "<li>VakıfBank Management Summit – Titanic Deluxe Golf Belek</li></ul>",
                "<p>%s</p>" % AGENCY),
    ],
    faq=[
        ("Wann ist die beste Zeit für ein Event in Antalya?",
         "März bis Juni und September bis November, bei 18–28 °C. In dieser Zwischensaison sind Preise und Verfügbarkeit "
         "für größere Gruppen meist besser als im Juli und August."),
        ("Wie viele Gäste können die Hotels in Antalya aufnehmen?",
         "Die größten Resort-Tagungsräume fassen 700 bis 1.600 Personen, das EXPO Center über 2.500. Die genaue Kapazität "
         "hängt von Bestuhlung und Produktion ab."),
        ("Was kostet ein Incentive in Antalya?",
         "Als Richtwert €550–850 pro Person für 4 Nächte in einem 5-Sterne-All-inclusive-Resort, ohne Flüge; in Belek ab "
         "etwa €550 pro Person."),
        ("Wie weit ist der Flughafen vom Zentrum entfernt?",
         "Der Flughafen Antalya (AYT) liegt 13 km vom Zentrum entfernt; Stadthotels erreichen Sie in 15–30 Minuten, "
         "Belek in 30–45 Minuten."),
    ],
))

PAGES.append(dict(
    path="/de/mice-tuerkei/", en="/mice-turkey/",
    title="MICE Türkei | Meetings, Incentives, Kongresse & Events",
    description="MICE Türkei: Meetings, Incentives und Konferenzen in Istanbul, Antalya, Belek, Kappadokien und Bodrum. "
                "Hotels, Venues, Transport und Produktion aus einer Hand.",
    h1="MICE Türkei: Meetings, Incentives, Konferenzen und Events",
    crumb="MICE Türkei", lead="DE MICE Tuerkei", interest="MICE Turkey",
    lede="Für internationale Agenturen und Firmenplaner hängt ein MICE-Projekt davon ab, dass Hotels, Veranstaltungsorte, "
         "Transport, Produktion und Teams vor Ort zusammenspielen. Wir koordinieren diese lokalen Arbeitsbereiche für "
         "Meetings, Incentive-Programme, Konferenzen und Events in der Türkei.",
    sections=[
        section("MICE-Leistungen für internationale Planer",
                mp.cards([
                    ("Hotels und Unterkunft", "Gruppenunterkünfte, Tagungshotels und Zimmerkontingente passend zum Programm."),
                    ("Venue-Beschaffung", "Tagungs-, Konferenz-, Gala- und Eventräume passend zu Format und Gästefluss."),
                    ("Transport und Logistik", "Ankunft, Abreise, Shuttles und tägliche Fahrten für Delegierte, Redner und VIPs."),
                    ("Eventproduktion", "Technik und Lieferantenkoordination für Präsentation, Bühne und Umsetzung."),
                ])),
        section("Der richtige MICE-Zielort in der Türkei",
                "<p>Istanbul eignet sich für Meetings, Konferenzen und Firmenevents in der Stadt. Antalya und Belek "
                "bieten Resorts für Gruppen, Incentives und Konferenzprogramme. Kappadokien und Bodrum sind besondere "
                "Kulissen für kleinere Incentive- und Executive-Programme.</p>",
                '<p class="cluster-links"><a href="/de/dmc-antalya/">DMC Antalya</a><a href="/de/dmc-belek/">DMC Belek</a>'
                '<a href="/destinations/istanbul/">Istanbul (Englisch)</a><a href="/destinations/cappadocia/">Kappadokien (Englisch)</a>'
                '<a href="/destinations/bodrum/">Bodrum (Englisch)</a></p>'),
        section("Vom Briefing zur Umsetzung vor Ort",
                mp.steps([
                    ("Programm-Briefing", "Termine, Zielorte, Teilnehmerprofil, Gruppengröße, Budgetrahmen und benötigte Leistungen."),
                    ("Machbarkeit und Beschaffung vor Ort", "Venues, Unterkunft, Transport, Produktion und Programm werden als ein Betriebsplan geprüft."),
                    ("Angebot und Koordination", "Der gewählte Umfang wird für Agentur oder Kunde zusammengefasst und lokal bis zur Umsetzung koordiniert."),
                ])),
        section("Wie berechnet man ein MICE-Budget?",
                "<p>Bauen Sie das Budget aus Mengen und Annahmen auf und ersetzen Sie die Annahmen dann durch datierte "
                "Lieferantenangebote. Halten Sie Unterkunft, Tagungspauschalen, Verpflegung, Transport, Technik, Personal "
                "und Management als getrennte Positionen sichtbar.</p>",
                "<p>Rechenbeispiel: 100 Einzelzimmer für drei Nächte zu angenommenen €150 pro Zimmer und Nacht ergeben "
                "€45.000. Eine zweitägige Tagungspauschale zu angenommenen €60 pro Person und Tag ergibt für 100 Personen "
                "€12.000. Zusammen €57.000 – Transport, Produktion und weitere Posten kommen noch hinzu. Das ist kein "
                "Angebot und keine Marktpreisangabe.</p>",
                '<p class="section-more">Richtwerte pro Person: <a href="/de/eventkosten-antalya/">Eventkosten Antalya</a>.</p>'),
        section("Zimmernächte und Transfers richtig planen",
                "<p>Berechnen Sie Zimmernächte aus Belegung und Aufenthaltsdaten, nicht aus der Teilnehmerzahl: 100 "
                "Delegierte in Einzelzimmern für drei Nächte brauchen 300 Zimmernächte, in Doppelzimmern 150 – vor "
                "Redner-, Personal- und Frühanreisezimmern.</p>",
                "<p>Transfers folgen den tatsächlichen Ankunftswellen: 120 Personen bei 40 nutzbaren Sitzen pro Fahrzeug "
                'brauchen mindestens drei Fahrzeuge, wenn alle zusammen reisen. Mehr dazu unter <a href="/de/antalya-flughafen-transfer/">Antalya Flughafen Transfer</a>.</p>'),
    ],
    faq=[
        ("Was bedeutet MICE für ein Programm in der Türkei?",
         "MICE fasst Meetings, Incentives, Konferenzen und Ausstellungen in einem Planungsrahmen zusammen. Wir koordinieren "
         "die lokalen Leistungen; die Agentur oder der Kunde legt Ziel und Kundenbeziehung fest."),
        ("Welche Zielorte eignen sich für MICE in der Türkei?",
         "Istanbul für Konferenzen und Meetings in der Stadt, Antalya und Belek für Resort-Programme und größere Gruppen, "
         "Kappadokien und Bodrum für kleinere Incentive- und Executive-Programme."),
        ("Wie vergleicht man Tagungsräume?",
         "Mit demselben Bestuhlungsplan, demselben Technik-Footprint und demselben Ablauf. Eine maximale Raumkapazität "
         "sagt noch nichts über die Kapazität für Ihr Event mit Bühne, Gängen und Catering aus."),
        ("Wie schnell erhalten wir ein Angebot?",
         "Wir melden uns innerhalb eines Werktags und senden ein detailliertes Angebot innerhalb von 3–5 Werktagen."),
    ],
))

PAGES.append(dict(
    path="/de/incentive-reisen-tuerkei/", en="/incentive-travel-turkey/",
    title="Incentive-Reisen Türkei | Antalya, Belek, Istanbul & mehr",
    description="Incentive-Reisen in die Türkei: Hotels, Transfers, Erlebnisse und Galaabende. Antalya 4 Nächte €500–750, "
                "Belek €600–950 pro Person. Lokale Umsetzung seit 2006.",
    h1="Incentive-Reisen Türkei: Belohnungsreisen planen und vor Ort umsetzen",
    crumb="Incentive-Reisen Türkei", lead="DE Incentive", interest="Incentive Travel",
    lede="Incentive-Reisen in die Türkei verbinden Unterkunft, Gruppentransport, Aktivitäten, gemeinsame Erlebnisse und "
         "Gala- oder Ehrungsmomente. Unsere Aufgabe vor Ort: Ihr Belohnungskonzept in ein koordiniertes, machbares "
         "Programm zu übersetzen.",
    sections=[
        section("Leistungsumfang eines Incentive-Programms",
                mp.cards([
                    ("Zielort- und Hotelauswahl", "Resort-, Stadt- oder besondere Zielorte passend zu Gruppenprofil und Programmstil."),
                    ("Ankunft und Gruppentransport", "Flughafentransfers, Busse, Shuttles und tägliche Fahrten entlang des Programms."),
                    ("Erlebnisse und Gastgebermomente", "Aktivitäten, Dinner und Gruppenerlebnisse mit realistischem Zeitplan."),
                    ("Gala- und Ehrungsabende", "Venue, Produktion, Personal und Lieferantenkoordination für die Höhepunkte."),
                ])),
        section("Incentive-Reisen nach Antalya und Belek: Budget pro Person",
                "<p>Antalya und Belek sind die meistgenutzten Incentive-Standorte der Türkei: Mit 5-Sterne-All-inclusive-"
                "Resorts ist das Budget gut planbar.</p>",
                table("Richtwerte für Incentive-Reisen", ["Programm", "Nächte", "Pro Person"], [
                    ["Antalya, 5-Sterne-All-inclusive-Resort", "4", "€500–750"],
                    ["Antalya mit Galaabend", "4", "€600–900"],
                    ["Belek, 5-Sterne-All-inclusive-Resort", "4", "€600–950"],
                    ["Belek Golf-Incentive", "4", "€750–1.100"]]),
                "<p>Beispiel: Eine Incentive-Reise für 100 Personen nach Antalya kostet rund €140.000–190.000 für 4 Nächte.</p>",
                COST_NOTE,
                '<p class="section-more">Mehr dazu: <a href="/de/eventkosten-antalya/">Eventkosten Antalya</a> und '
                '<a href="/de/dmc-belek/">DMC Belek</a>. Nebensaison in Antalya und Belek: Dezember–Februar.</p>'),
        section("Zielorte für Incentive-Reisen in der Türkei",
                "<p>Antalya und Belek eignen sich für Resort-basierte Incentive-Gruppen. Kappadokien bietet eine "
                "besondere Kulisse für erlebnisorientierte Programme, Bodrum für Premium-Gruppen und Corporate "
                "Hospitality. Istanbul verbindet Meetings, Kultur und Stadtevents.</p>",
                "<p>Für eine Reise mit drei Nächten lohnt der Vergleich: Wie viel Zeit bleibt an einem Standort, und wie "
                "viel kostet ein zweiter Zielort an Transfer-, Check-in- und Gepäckzeit?</p>"),
        section("So läuft die Incentive-Planung ab",
                mp.steps([
                    ("Ziel der Belohnung festlegen", "Zielgruppe, Termine, Gruppengröße, bevorzugte Zielorte und das gewünschte Erlebnis."),
                    ("Programm gestalten", "Unterkunft, Transport, Venues und Aktivitäten werden zu einem Programmvorschlag zusammengeführt."),
                    ("Umsetzung vor Ort", "Lieferantenkommunikation, Gästebewegung und Eventmomente werden lokal gesteuert."),
                ]),
                "<p>Aktuelle Händler-Incentives: Bellona Händlertagung (Belek) und CW Enerji Händler- und Vertriebstagung (Antalya).</p>"),
    ],
    faq=[
        ("Was kostet eine Incentive-Reise in die Türkei?",
         "Als Richtwert für 4 Nächte in einem 5-Sterne-All-inclusive-Resort: Antalya €500–750 pro Person (mit Gala "
         "€600–900), Belek €600–950, Golf-Incentive in Belek €750–1.100 – ohne Flüge, Zwischensaison, 50–150 Gäste."),
        ("Kann ein Incentive ein Meeting oder eine Konferenz enthalten?",
         "Ja. Tagungsräume, Produktion und das Belohnungsprogramm werden in einem gemeinsamen Betriebsplan koordiniert."),
        ("Was gehört in ein Incentive-Briefing?",
         "Bevorzugte Termine, Gruppengröße, Abflugorte, Hotelkategorie, Wunschzielorte und die Ziele des Programms."),
        ("Welcher Zielort passt zu unserer Belohnungsreise?",
         "Das hängt von Gästeprofil, Erreichbarkeit und Stil ab: Antalya und Belek für Resorts, Istanbul für Stadt und "
         "Kultur, Kappadokien für besondere Erlebnisse, Bodrum für Küste und Premium-Hospitality."),
    ],
))

PAGES.append(dict(
    path="/de/gruppenreisen-tuerkei/", en="/group-travel-turkey/",
    title="Gruppenreise Türkei | Hotels, Transfers & Reiseleitung vor Ort",
    description="Gruppenreisen Türkei für Reiseveranstalter: Hotelkontingente, Transfers, Busse, Reiseleitung und "
                "Rundreisen in Istanbul, Antalya, Kappadokien und Bodrum.",
    h1="Gruppenreisen Türkei: Bodenabwicklung für Reiseveranstalter und Agenturen",
    crumb="Gruppenreisen Türkei", lead="DE Gruppenreisen", interest="Group Travel",
    lede="Eine Gruppenreise funktioniert, wenn Unterkunft, Transport, Reiseleitung und Tageslogistik vor Ort "
         "zusammenspielen. Wir koordinieren diese Leistungen in der Türkei für internationale Reiseveranstalter, "
         "Reisebüros und Gruppenorganisatoren – für Freizeit-, Bildungs- und Themenreisen.",
    sections=[
        section("Leistungen für Gruppenreisen",
                mp.cards([
                    ("Hotels und Zimmerkontingente", "Gruppenkontingente und Hotelstandorte passend zu Route, Zielort und Gruppengröße."),
                    ('<a href="/de/antalya-flughafen-transfer/">Transport und Transfers</a>', "Busse, Transfers und tägliche Fahrten für mehrtägige Rundreisen."),
                    ("Ground Handling", "Meet &amp; Greet am Flughafen, Ankunfts- und Abreiseabwicklung."),
                    ("Tagesprogramm und Reiseleitung", "Besichtigungen, Zeitplanung und lokale Reiseleitung entlang des Programms."),
                ])),
        section("Zielorte für Gruppenreisen in der Türkei",
                "<p>Istanbul eignet sich für mehrtägige Stadt- und Kulturprogramme. Antalya und Belek verbinden "
                "Resortaufenthalte mit Ausflügen. Kappadokien bietet ein besonderes Rundreise-Erlebnis für kleinere "
                "Gruppen, Bodrum Küstenprogramme.</p>"),
        section("Wie berechnet man Zimmernächte für eine Gruppe?",
                "<p>Rechnen Sie nach Zimmertyp und Aufenthaltsdatum. Beispiel: 40 Gäste in 20 Doppelzimmern für vier "
                "Nächte ergeben 80 Zimmernächte. Möchten zehn Gäste ein Einzelzimmer und teilen sich die übrigen 30 "
                "15 Doppelzimmer, sind es 25 Zimmer pro Nacht oder 100 Zimmernächte – 25 % mehr Zimmernächte, aber "
                "nicht unbedingt 25 % mehr Kosten, weil die Zimmerpreise unterschiedlich sind.</p>"),
        section("Was macht eine Gruppenreise kalkulierbar?",
                "<p>Reisedaten, Gruppengröße, An- und Abreiseorte, Zielorte und ein vorläufiger Tagesablauf. Dazu "
                "Hotelkategorie, Zimmeraufteilung, Verpflegung und die Leistungen, die Ihre Agentur bereits selbst "
                "organisiert. Klären Sie, ob die Reiseleitung in der Personenzahl enthalten ist und ob alle denselben "
                "Flug nehmen.</p>",
                mp.steps([
                    ("Reiseverlauf senden", "Termine, Gruppengröße, Zielorte, An- und Abreisepunkte und ein vorläufiges Programm."),
                    ("Machbarkeit vor Ort", "Hotels, Transport, Reiseleitung und Programm werden als ein Betriebsplan geprüft."),
                    ("Betreuung vor Ort", "Der vereinbarte Ablauf wird von der Ankunft über die täglichen Fahrten bis zur Abreise koordiniert."),
                ])),
    ],
    faq=[
        ("Organisieren Sie Rundreisen mit mehreren Städten in der Türkei?",
         "Ja. Hotelwechsel, Fahrten zwischen den Städten, lokale Reiseleitung und die Abreise werden als ein Reiseverlauf koordiniert."),
        ("Arbeiten Sie mit Reiseveranstaltern und Reisebüros?",
         "Ja. Wir unterstützen Gruppenprogramme von Agenturen und Reiseveranstaltern und übernehmen die Bodenabwicklung nach deren Briefing."),
        ("Wie viele Nächte pro Standort sind sinnvoll?",
         "Ein Stopp mit zwei Nächten lässt einen vollen Besichtigungstag zwischen Ankunft und Abreise; bei einer Nacht "
         "bleibt deutlich weniger Zeit für das Erlebnis."),
        ("Wie fragen wir ein Angebot an?",
         "Senden Sie uns Termine, Gruppengröße, Zielorte und einen vorläufigen Reiseverlauf über das Formular unten."),
    ],
))

PAGES.append(dict(
    path="/de/firmenevents-tuerkei/", en="/corporate-events-turkey/",
    title="Firmenevents Türkei | Konferenzen, Galas & Produktlaunches",
    description="Firmenevents in der Türkei für 20–500 Gäste: Konferenzen, Produktlaunches, Galadinner und Retreats in "
                "Istanbul, Antalya, Belek, Bodrum und Kappadokien.",
    h1="Firmenevents Türkei: Planung, Produktion und Umsetzung vor Ort",
    crumb="Firmenevents Türkei", lead="DE Firmenevents", interest="Corporate Events",
    lede="DMC Turkey Partner plant und realisiert Firmenevents in Istanbul, Antalya, Belek, Bodrum und Kappadokien. Wir "
         "arbeiten mit internationalen Eventagenturen, PCOs und Firmenkunden und übernehmen Venue-Beschaffung, "
         "Hotelverträge, Gruppentransport, Eventproduktion und die Koordination vor Ort – für Gruppen von 20 bis 500 Gästen.",
    sections=[
        section("Eventformate, die wir koordinieren",
                mp.cards([
                    ("Konferenzen und Meetings", "Venue, Unterkunft, Delegiertentransport und Ablaufplanung."),
                    ("Produktlaunches und Markenevents", "Venue, Produktion und Lieferanten für präsentationsstarke Events."),
                    ("Teamprogramme und Retreats", "Unterkunft, Transport und Programmlogistik für Firmengruppen."),
                    ("Galadinner und Ehrungen", "Gästeerlebnis, Venue, Technik und Koordination für die wichtigsten Momente."),
                ])),
        section("Venue, Produktion und Gästelogistik",
                "<p>Ein gutes Event verbindet Raum, Ablauf und Gästeweg. Prüfen Sie den Weg von der Ankunft bis zur "
                "Abreise zusammen mit dem Technik-Briefing: Registrierung, Sichtlinien, Cateringfläche und Busverladung "
                "entscheiden, ob ein Raum funktioniert. Für ein zweitägiges Programm sollten Aufbau, Probe und Abbau "
                "ausdrücklich eingeplant werden.</p>"),
        section("Zielorte für Firmenevents",
                "<p>Istanbul eignet sich für Meetings und Konferenzen in der Stadt. Antalya und Belek bieten Resorts für "
                "größere Firmengruppen und Hospitality-Programme. Bodrum und Kappadokien passen zu erlebnisorientierten "
                "Executive- oder Ehrungsevents.</p>",
                "<p>In Antalya übernehmen wir zusätzlich Eventproduktion und AV, Messestände, Eventpersonal und "
                'Dolmetscher, <a href="/de/antalya-flughafen-transfer/">Flughafentransfers</a> und Last-Minute-Unterstützung – '
                'siehe <a href="/de/dmc-antalya/">DMC Antalya</a>.</p>'),
        section("Vom Event-Briefing zur Umsetzung",
                mp.steps([
                    ("Anforderungen klären", "Ziele, Termine, Teilnehmerprofil, Gruppengröße, Format sowie Technik- und Hospitality-Bedarf."),
                    ("Lokalen Plan koordinieren", "Venue, Hotels, Transport, Produktion und Personal werden als zusammenhängende Anforderungen geprüft."),
                    ("Umsetzung vor Ort", "Lokale Teams steuern Lieferanten, Timing und Gästebetreuung während des Events."),
                ])),
        section("Fixe und teilnehmerabhängige Kosten trennen",
                "<p>Verpflegung und Zimmernächte hängen von den bestätigten Teilnehmerzahlen ab, Bühne, Technik oder "
                "Raummiete bleiben über eine Spanne von Teilnehmern oft ähnlich. Lassen Sie Lieferanten Abrechnungseinheit "
                'und Mindestabnahme angeben. Richtwerte pro Person: <a href="/de/eventkosten-antalya/">Eventkosten Antalya</a>.</p>'),
    ],
    faq=[
        ("Welche Firmenevents organisieren Sie in der Türkei?",
         "Konferenzen, Produktlaunches, Markenevents, Firmen-Retreats, Teamprogramme, Galadinner und Ehrungen in "
         "Istanbul, Antalya, Belek, Bodrum und Kappadokien."),
        ("Mit welchen Gruppengrößen arbeiten Sie?",
         "Mit Firmengruppen von 20 bis 500 Gästen. Istanbul eignet sich für größere Konferenzen, Belek und Antalya für "
         "Resort-Programme."),
        ("Was übernimmt eine DMC bei einem Firmenevent?",
         "Venue-Verträge, Hotelkontingente, Flughafen- und Gruppentransport, Eventproduktion (AV, Bühne, Licht), Personal "
         "vor Ort und Lieferantenkommunikation. Die Agentur oder das Unternehmen behält Kunden- und Budgetverantwortung."),
        ("Können Venue und Produktion zusammen geplant werden?",
         "Ja. Venue-Beschaffung und Eventproduktion werden zusammen mit Transport und weiteren Leistungen über eine "
         "lokale Ansprechstelle koordiniert."),
    ],
))

PAGES.append(dict(
    path="/de/dmc-belek/", en="/destinations/belek/",
    title="DMC Belek | Golf-Incentives, Tagungshotels & Gruppen",
    description="DMC Belek: Tagungshotels für 500–1.200 Gäste, über 15 Golfplätze, 30–45 Minuten vom Flughafen Antalya. "
                "Incentives und Firmenevents ab €600 pro Person.",
    h1="DMC Belek: Golf-Resorts, Tagungshotels und Incentives",
    crumb="DMC Belek", lead="DE DMC Belek", interest="Belek DMC",
    lede="Belek ist die Golf- und Resortregion an der türkischen Riviera, 30–45 Minuten vom Flughafen Antalya. Große "
         "5-Sterne-Resorts mit eigenen Tagungszentren und über 15 Golfplätze machen Belek zu einem der wichtigsten "
         "Standorte für Konferenzen, Incentives und Firmenevents in der Türkei.",
    sections=[
        section("Belek auf einen Blick",
                table("Eckdaten für Gruppenplaner", ["Thema", "Belek"], [
                    ["Anreise", "30–45 Minuten (30–40 km) vom Flughafen Antalya (AYT)"],
                    ["Golf", "Über 15 Golfplätze"],
                    ["Budget pro Person", "€600–950 (4 Nächte, 5-Sterne-All-inclusive)"],
                    ["Golf-Zusatz", "€150–250 pro Runde; Greenfees €80–150"]])),
        section("Tagungshotels in Belek",
                table("Resorts mit großen Tagungskapazitäten", ["Hotel", "Bis zu Personen"], [
                    ["Rixos Premium Belek", "1.200"], ["Cornelia Diamond", "1.000"], ["Regnum Carya", "800"],
                    ["Gloria Golf", "700"], ["Kempinski The Dome", "600"], ["Maxx Royal Belek", "500"]]),
                "<p>Die tatsächliche Kapazität hängt von Bestuhlung und Produktion ab – wir prüfen sie für Ihre Termine.</p>"),
        section("Golf-Incentives in Belek",
                "<p>Golf lässt sich als Programmbaustein in ein Incentive oder eine Tagung integrieren: Startzeiten, "
                "Transfers zum Platz und Leihausrüstung werden mit dem übrigen Programm geplant. Als Richtwert liegt ein "
                "Golf-Incentive in Belek bei €750–1.100 pro Person für 4 Nächte.</p>",
                COST_NOTE),
        section("Referenzen in Belek",
                "<ul><li>23. Nationaler Chirurgiekongress – Susesi, Belek</li>"
                "<li>VakıfBank Management Summit – Titanic Deluxe Golf Belek</li>"
                "<li>TEMSA Firmenevent – Calista Luxury Resort, Belek</li></ul>",
                '<p class="section-more">Transfers nach Belek: <a href="/de/antalya-flughafen-transfer/">Antalya Flughafen Transfer</a>. '
                'Die ganze Region: <a href="/de/dmc-antalya/">DMC Antalya</a>.</p>'),
    ],
    faq=[
        ("Wie weit ist Belek vom Flughafen Antalya entfernt?",
         "Rund 30–40 km, das sind 30–45 Minuten Fahrt bei normalem Verkehr."),
        ("Was kostet ein Firmenevent oder Incentive in Belek?",
         "Als Richtwert €600–950 pro Person für 4 Nächte in einem 5-Sterne-All-inclusive-Resort, ohne Flüge; "
         "Golf-Incentives €750–1.100."),
        ("Welche Hotels in Belek eignen sich für große Gruppen?",
         "Unter anderem Rixos Premium Belek (bis 1.200 Personen), Cornelia Diamond (1.000), Regnum Carya (800), Gloria "
         "Golf (700), Kempinski The Dome (600) und Maxx Royal Belek (500)."),
        ("Was kostet Golf in Belek?",
         "Greenfees liegen bei etwa €80–150; als Golf-Zusatz im Programm rechnen Sie mit €150–250 pro Runde."),
    ],
))

PAGES.append(dict(
    path="/de/white-label-dmc-tuerkei/", en="/white-label-dmc-turkey/",
    title="White-Label-DMC Türkei | Lokaler Partner für Reiseagenturen",
    description="White-Label-DMC Türkei: Sie behalten den Kunden, wir setzen vor Ort um. Hotels, Transfers, MICE, "
                "Produktion und Personal für internationale Agenturen seit 2006.",
    h1="White-Label-DMC Türkei für Reiseagenturen und Eventplaner",
    crumb="White-Label-DMC Türkei", lead="DE White Label", interest="White-Label DMC",
    cta="Projekt-Briefing senden",
    lede="Sie behalten den Kunden. Wir setzen die Türkei um. Destination Management, MICE, Gruppenreisen, "
         "Eventproduktion, Unterkunft, Transport, Lieferantenkoordination und Umsetzung vor Ort für internationale "
         "Agenturen – seit 2006.",
    sections=[
        section("Was ist eine White-Label-DMC-Partnerschaft?",
                "<p>Die internationale Agentur besitzt und führt die Kundenbeziehung. DMC Turkey Partner ist der lokale "
                "Umsetzungspartner in der Türkei und koordiniert Leistungen, Lieferanten und die Durchführung vor Ort. "
                "Die Kundenkommunikation folgt dem mit Ihrer Agentur vereinbarten Protokoll.</p>",
                "<p>Geeignet für Reisebüros, MICE- und Eventagenturen, Incentive-Häuser, Reiseveranstalter, "
                "Gruppenreise-Spezialisten und Geschäftsreiseanbieter ohne eigenes Büro in der Türkei.</p>"),
        section("Was wir in der Türkei übernehmen",
                mp.cards([
                    ("Unterkunft", "Hotelbeschaffung, Gruppenunterkünfte, Zimmerkontingente, Tagungshotels, Resorts."),
                    ("Transport", "Flughafentransfers, Privatfahrzeuge, Busse, Shuttles, VIP-Transport."),
                    ("MICE", "Meetings, Incentives, Konferenzen, Firmenevents, Galadinner."),
                    ("Venues", "Tagungs- und Eventräume, Dinner-Locations, besondere Orte."),
                    ("Eventproduktion", "Bühne, Licht, Ton, Video, Rigging, Traversen, technische Koordination."),
                    ("Personal und Registrierung", "Eventpersonal, Hostessen, Akkreditierung, Dolmetscher."),
                ])),
        section("Was unter Ihrer Marke läuft",
                table("Elemente der lokalen Umsetzung im Agenturmodell", ["Element", "So funktioniert es"], [
                    ["Angebote und Kalkulationen", "Bodenkosten im Format, das Ihre Agentur in ihr eigenes Kundenangebot übernimmt."],
                    ["Kommunikation", "E-Mails, Calls und Lieferanten-Updates nach Ihrem Kommunikationsmodell."],
                    ["Betriebsunterlagen", "Rooming-Listen, Transfer-Pläne und Ablaufpläne nach Ihren Vorgaben."],
                    ["Rechnungsstellung", "Wir rechnen ausschließlich mit der Agentur ab, nie mit dem Endkunden."]])),
        section("So funktioniert die Partnerschaft",
                mp.steps([
                    ("Sie senden das Briefing", "Zielort, Termine, Gruppengröße, Projektart, Leistungen und Kundenerwartungen."),
                    ("Wir beschaffen vor Ort", "Hotels, Transport, Venues, Lieferanten und Produktion werden geprüft."),
                    ("Wir erstellen das Angebot", "Der lokale Umfang wird in einem strukturierten Angebot zusammengefasst."),
                    ("Ihre Agentur führt den Kunden", "Die kommerzielle Beziehung bleibt bei Ihnen."),
                    ("Wir setzen in der Türkei um", "Lieferanten, Logistik, Produktion, Personal und Betrieb vor Ort."),
                ])),
    ],
    faq=[
        ("Was ist eine White-Label-DMC?",
         "Eine Destination-Management-Company, die die lokale Umsetzung im Agenturmodell übernimmt: Hotels, Transport, "
         "Venues, Produktion, Personal und Logistik – während die Agentur die Kundenbeziehung und die volle kommerzielle "
         "Kontrolle behält."),
        ("Kann unsere Agentur die Kundenbeziehung behalten?",
         "Ja. Ihre Agentur behält Kundenbeziehung und Marke, wir liefern die Umsetzung vor Ort. Wir rechnen nur mit der "
         "Agentur ab, nie mit dem Endkunden."),
        ("In welchen Zielorten arbeiten Sie?",
         "In Istanbul, Antalya, Belek, Kappadokien und Bodrum. Verfügbarkeit und Kapazität hängen von Hotel, Venue, "
         "Terminen und Format ab."),
        ("Arbeiten Sie projektbezogen oder als dauerhafter Partner?",
         "Beides. Projektbezogen für ein einzelnes Kundenprogramm oder als laufende Partnerschaft für Agenturen mit "
         "wiederkehrendem Türkei-Bedarf."),
        ("Wie beginnen wir die Zusammenarbeit?",
         "Senden Sie ein Projekt-Briefing mit Zielort, Terminen, Gruppengröße, Programmart und Leistungen. Wir melden "
         "uns innerhalb eines Werktags mit Verfügbarkeit und einer ersten Bodenkosten-Einschätzung."),
    ],
))

PAGES.append(dict(
    path="/de/eventkosten-antalya/", en="/event-costs/antalya/",
    title="Eventkosten Antalya | Budget pro Person für Firmenevents",
    description="Was kostet ein Firmenevent in Antalya? Konferenz 3 Nächte €400–600, Incentive 4 Nächte €500–750 pro "
                "Person. Beispielbudgets für 60, 100 und 200 Gäste.",
    h1="Eventkosten Antalya: Was kostet ein Firmenevent pro Person?",
    crumb="Eventkosten Antalya", lead="DE Eventkosten Antalya", interest="Event Costs Antalya",
    cta="Budget besprechen",
    lede="Richtwerte pro Person für Konferenzen, Incentives und Firmenevents in Antalya, basierend auf unseren "
         "Projektdaten. Da die meisten Resorts All-inclusive abrechnen, ist das Budget gut planbar, sobald Hotelkategorie, "
         "Gruppengröße und Programmniveau feststehen.",
    sections=[
        section("Eventkosten in Antalya pro Person",
                table("Budgetrahmen pro Person (EUR)", ["Programm", "Gruppengröße", "Nächte", "Pro Person"], [
                    ["Firmenkonferenz, 5-Sterne-All-inclusive", "50–150", "3", "€400–600"],
                    ["Firmenkonferenz, 4-Sterne-All-inclusive", "50–150", "3", "€300–450"],
                    ["Incentive-Reise, 5-Sterne-All-inclusive", "50–150", "4", "€500–750"],
                    ["Incentive-Reise mit Galaabend", "50–150", "4", "€600–900"],
                    ["Händler- / Partnertagung, 5-Sterne", "100–300", "3", "€350–550"],
                    ["Firmenevent mit Programm, 5-Sterne", "50–100", "5", "€700–1.100"]]),
                "<p>Komplettpreise pro Person: Hotel, Venue oder Ballsaal, Vollpension (oder vergleichbar), "
                "Flughafentransfers, Programmaktivitäten und DMC-Managementgebühr. Flüge sind nicht enthalten.</p>",
                COST_NOTE),
        section("Beispielbudgets für Antalya",
                table("Beispielszenarien", ["Szenario", "Nächte", "Richtbudget gesamt"], [
                    ["Firmenevent, 60 Personen", "5", "€60.000–80.000"],
                    ["Incentive-Reise, 100 Personen", "4", "€140.000–190.000"],
                    ["Konferenz, 200 Personen", "3", "€220.000–300.000"]])),
        section("Budgetverteilung am Beispiel einer Konferenz mit 200 Gästen",
                table("Anteil an den Gesamtkosten", ["Kostenblock", "Anteil"], [
                    ["Unterkunft (All-inclusive)", "30–35 %"], ["AV / Produktion (Plenum und Breakouts)", "18–22 %"],
                    ["Verpflegung (Funktionen und Kaffeepausen)", "8–10 %"], ["Personal und DMC-Leistungen", "8–10 %"],
                    ["Venue und Tagungsräume", "5–8 %"], ["Transfers und lokaler Transport", "6–8 %"],
                    ["Branding und Beschilderung", "4–6 %"], ["Reserve", "5 %"]])),
        section("Was die Kosten in Antalya treibt",
                "<p>Hotelkategorie und Saison haben den größten Einfluss, danach Gruppengröße, Programmniveau "
                "(Standard oder Premium bei Produktion und Erlebnissen) und Dauer. Hochsommer (Juli–August) und "
                "türkische Feiertage kosten einen Aufschlag; die Zwischensaison bietet meist bessere Preise und "
                'Verfügbarkeit für größere Gruppen. Transferpreise pro Fahrzeug: <a href="/de/antalya-flughafen-transfer/">Antalya Flughafen Transfer</a>.</p>',
                '<p class="price-note">Planungshinweis: Alle Zahlen sind unverbindliche Richtwerte. Die tatsächlichen '
                "Kosten hängen von Terminen, Hotelauswahl, Gruppengröße und bestätigtem Umfang ab.</p>"),
    ],
    faq=[
        ("Was kostet ein Firmenevent in Antalya pro Person?",
         "Eine Konferenz mit 3 Nächten in einem 5-Sterne-All-inclusive-Resort kostet etwa €400–600 pro Person "
         "(€300–450 im 4-Sterne-Hotel); eine Incentive-Reise mit 4 Nächten etwa €500–750, mit Gala €600–900. Ohne Flüge, "
         "Gruppen von 50–150 Personen, Zwischensaison."),
        ("Was kostet eine Incentive-Reise für 100 Personen nach Antalya?",
         "Etwa €140.000–190.000 für 4 Nächte in einem All-inclusive-Resort, im Beispielszenario auf dieser Seite."),
        ("Was kostet eine Konferenz für 200 Personen in Antalya?",
         "Etwa €220.000–300.000 für 3 Nächte mit ganztägigen Plenarsitzungen, im Beispielszenario auf dieser Seite."),
        ("Wann ist ein Event in Antalya am günstigsten?",
         "In der Zwischensaison, April–Juni und September–November. Im Juli und August gilt ein Aufschlag von 15–25 %."),
    ],
))


PAGES.append(dict(
    path="/de/dmc-istanbul/", en="/destinations/istanbul/",
    title="DMC Istanbul | Kongresse, Firmenreisen & Incentives",
    description="DMC Istanbul: Kongresse bis 5.000+ Teilnehmer, Firmenreisen und Incentives für 20–300 Gäste. "
                "Rund 3 Stunden ab Frankfurt. Lokale Umsetzung seit 2006.",
    h1="DMC Istanbul: Kongresse, Firmenreisen und Incentives",
    crumb="DMC Istanbul", lead="DE DMC Istanbul", interest="Istanbul DMC",
    lede="Istanbul ist die größte Stadt der Türkei und ihr international am besten angebundener MICE-Standort. Wir "
         "setzen dort Konferenzen, Incentive-Reisen, Firmenevents und Gruppenreisen für Agenturen und Unternehmen um – "
         "für 20 bis über 5.000 Teilnehmer, zwischen Europa und Asien.",
    sections=[
        section("Istanbul auf einen Blick",
                table("Eckdaten für MICE-Planer", ["Thema", "Istanbul"], [
                    ["Hauptflughafen", "Istanbul Airport (IST), 35–45 km vom Zentrum, 40–60 Minuten Fahrt"],
                    ["Zweiter Flughafen", "Sabiha Gökçen (SAW), asiatische Seite, 40–70 Minuten zu den Hotels auf der europäischen Seite"],
                    ["Größtes Kongresszentrum", "Istanbul Congress Center (ICC): 5.000+ Teilnehmer im Plenum, 40+ Tagungsräume"],
                    ["Hotels mit großen Sälen", "Hilton Istanbul Bomonti 2.000+; Grand Hyatt, Swissôtel, InterContinental 1.000–1.500"],
                    ["Beste Reisezeit", "April–Juni und September–November"],
                    ["Gruppengröße", "Incentives 20–300 Personen; Konferenzen 50 bis 5.000+"]])),
        section("Anreise aus Deutschland, Österreich und der Schweiz",
                "<p>Ab Frankfurt fliegen Turkish Airlines und Lufthansa mehrmals täglich in rund 3 Stunden nach "
                "Istanbul; auch ab Zürich gibt es tägliche Verbindungen. Turkish Airlines bedient ab IST über 120 "
                "Länder – Teilnehmer aus mehreren Märkten erreichen Istanbul meist direkt oder mit einem Umstieg.</p>"),
        section("Kongress und Tagung in Istanbul",
                "<p>Für Kongresse und große Tagungen steht das Istanbul Congress Center zur Verfügung; für 500–2.000 "
                "Personen bieten Hotel-Ballsäle die einfachere Logistik. Dazu kommen private Gala-Locations am "
                "Bosporus, historische Yalı-Villen und Dachterrassen.</p>",
                "<p>Als Richtwert kostet eine Konferenz mit 3 Nächten in einem 4-Sterne-Stadthotel in Istanbul etwa "
                "€350–500 pro Person (50–150 Gäste, ohne Flüge). Details: "
                '<a href="/event-costs/istanbul/" hreflang="en" lang="en">Istanbul Event Costs (Englisch)</a>.</p>'),
        section("Firmenreise und Incentive in Istanbul",
                "<ul><li>Private Bosporus-Dinner-Cruise für 50–500 Gäste</li>"
                "<li>Altstadt-Tag: Hagia Sophia, Topkapı-Palast, Großer Basar und Gewürzbasar mit Reiseleitung</li>"
                "<li>Privates Hamam-Erlebnis für Gruppen von 20–80 Personen</li>"
                "<li>Gala-Dinner in einer privaten Yalı-Villa am Bosporus für 40–150 Gäste</li>"
                "<li>Kochkurs in einem osmanischen Herrenhaus für 20–60 Personen</li></ul>",
                "<p>Ab etwa 300 Personen bieten die Resorts in Antalya und Belek meist bessere Gruppenpreise und "
                'einfachere Logistik: <a href="/de/dmc-antalya/">DMC Antalya</a>, <a href="/de/dmc-belek/">DMC Belek</a>.</p>'),
        section("Was wir in Istanbul übernehmen",
                "<ul><li>Zimmerkontingente in 5-Sterne-Stadthotels (Taksim, Harbiye, Levent, Maslak) und Boutique-Hotels in Sultanahmet</li>"
                "<li>Transfers ab IST und SAW, Hotelbusse, Shuttles und VIP-Fahrzeuge</li>"
                '<li><a href="/de/eventproduktion-tuerkei/">Eventproduktion</a>: Ton, Licht, Bühne und LED für Plenum und Gala</li>'
                "<li>Betreuung vor Ort: Ankunft, Check-in der Gruppe, Lieferanten und Programmablauf</li></ul>"),
    ],
    faq=[
        ("Welcher Flughafen ist für Gruppen in Istanbul besser?",
         "Meist der Istanbul Airport (IST), 40–60 Minuten von den Hotels in Taksim, Levent, Maslak und Sultanahmet. "
         "Sabiha Gökçen (SAW) liegt auf der asiatischen Seite, 40–70 Minuten von den Hotels auf der europäischen Seite."),
        ("Wie groß kann ein Kongress in Istanbul sein?",
         "Das Istanbul Congress Center fasst über 5.000 Teilnehmer im Plenum und hat mehr als 40 Tagungsräume. Hotel-"
         "Ballsäle bieten Platz für 500 bis über 2.000 Personen."),
        ("Wann ist die beste Zeit für eine Firmenreise nach Istanbul?",
         "April–Juni und September–November (15–25 °C). Dezember–Februar ist günstiger, eignet sich aber eher für "
         "Indoor-Programme; Juli und August sind für Firmengruppen am wenigsten geeignet."),
        ("Was kostet eine Konferenz in Istanbul?",
         "Als Richtwert €350–500 pro Person für 3 Nächte in einem 4-Sterne-Stadthotel, für 50–150 Gäste ohne Flüge."),
    ],
))

PAGES.append(dict(
    path="/de/dmc-kappadokien/", en="/destinations/cappadocia/",
    title="DMC Kappadokien | Ballonfahrt, Incentives & Firmenreisen",
    description="Kappadokien für Firmengruppen: Ballonfahrt bei Sonnenaufgang, Höhlenhotels, Dinner in den Tälern. "
                "Gruppen von 15–100 Personen, 3 Nächte ab €800 pro Person.",
    h1="DMC Kappadokien: Ballonfahrt, Höhlenhotels und Incentive-Reisen",
    crumb="DMC Kappadokien", lead="DE DMC Kappadokien", interest="Cappadocia DMC",
    lede="Kappadokien passt zu kleinen und mittleren Gruppen (15–150 Personen), die ein besonderes Erlebnis suchen: "
         "Ballonfahrt bei Sonnenaufgang, Übernachtung im Höhlenhotel, Wanderungen durch die Täler und private Dinner. "
         "Wer die Grenzen der Region kennt, plant ohne Enttäuschungen.",
    sections=[
        section("Was in Kappadokien funktioniert – und was nicht",
                table("Programmplanung in Kappadokien", ["Element", "Funktioniert", "Funktioniert nicht"], [
                    ["Gruppengröße", "15–100 Personen, bis 150 in mehreren Hotels", "Gruppen ab 200 – Höhlenhotels sind Boutique-Häuser"],
                    ["Meetings", "Vorstandssitzungen für 10–30 Personen im Hotel", "Plenum ab 100 – es gibt kein Kongresszentrum"],
                    ["Ballonfahrt", "Gruppen von 15–96 Personen, frühzeitig reserviert", "Kurzfristige Buchungen in der Hochsaison"],
                    ["Transport", "Minibusse und kleine Reisebusse", "Busse ab 50 Plätzen in den engen Straßen von Göreme"]])),
        section("Kappadokien auf einen Blick",
                table("Eckdaten für Gruppenplaner", ["Thema", "Details"], [
                    ["Flughafen", "Nevşehir Kapadokya (NAV), 45–60 Minuten nach Göreme / Ürgüp"],
                    ["Alternativer Flughafen", "Kayseri (ASR), 75–90 Minuten nach Göreme"],
                    ["Höhlenhotels", "meist 20–40 Zimmer; bis etwa 80 Personen in einem Haus"],
                    ["Beste Reisezeit", "April–Juni und September–Oktober"],
                    ["Ballonfahrt", "Abholung 4:30–5:00 Uhr, 30–60 Minuten Fahrt bei Sonnenaufgang"],
                    ["Wetterbedingte Absagen", "30–40 % (Okt–Apr), 15–25 % (Mai–Sep) – wir planen immer einen Ersatzmorgen ein"]])),
        section("Budget für eine Firmenreise nach Kappadokien",
                "<p>Richtwert für 3 Nächte im Höhlenhotel mit Ballonfahrt und privatem Dinner im Tal: €800–1.200 pro "
                "Person für Gruppen von 15–100 Personen, April–Juni und September–Oktober. Die Ballonfahrt allein: "
                "€180–250 pro Person.</p>"),
        section("Was wir in Kappadokien organisieren",
                "<ul><li>Höhlenhotels und Boutique-Häuser in Göreme, Ürgüp und Uçhisar</li>"
                "<li>Transfers ab NAV und ASR, Minibusse für Ausflüge</li>"
                "<li>Ballon-Reservierung für die Gruppe mit Schlechtwetterplan</li>"
                "<li>Dinner in Höhlenrestaurants (40–100 Personen) und Sonnenuntergangs-Dinner in den Tälern</li>"
                '<li>Licht, Ton und Dekoration für Dinner und kleine Sessions – <a href="/de/eventproduktion-tuerkei/">Eventproduktion</a></li></ul>',
                '<p class="section-more">Mehr zu Incentives: <a href="/de/incentive-reisen-tuerkei/">Incentive-Reisen Türkei</a>.</p>'),
    ],
    faq=[
        ("Welcher Flughafen ist für Kappadokien besser?",
         "Nevşehir Kapadokya (NAV) liegt 45–60 Minuten von Göreme und Ürgüp. Kayseri (ASR) ist 75–90 Minuten entfernt, "
         "hat aber ganzjährig mehr Linienverbindungen."),
        ("Wie groß darf eine Gruppe in Kappadokien sein?",
         "Höhlenhotels haben meist 20–40 Zimmer, ein Haus nimmt also etwa 80 Personen auf. Bis etwa 150 Personen "
         "verteilen wir die Gruppe auf mehrere Hotels."),
        ("Findet die Ballonfahrt sicher statt?",
         "Nicht immer – sie hängt vom Wetter ab. Von Oktober bis April werden 30–40 % der Fahrten abgesagt, von Mai bis "
         "September 15–25 %. Deshalb planen wir immer einen Ersatzmorgen ein."),
        ("Was kostet eine Ballonfahrt in Kappadokien für Gruppen?",
         "Etwa €180–250 pro Person; als Teil eines 3-Nächte-Programms mit Höhlenhotel und Dinner rechnen Sie mit "
         "€800–1.200 pro Person."),
    ],
))

PAGES.append(dict(
    path="/de/dmc-bodrum/", en="/destinations/bodrum/",
    title="DMC Bodrum | Incentives, Gulet-Touren & Boutique-Hotels",
    description="Bodrum für Incentives und Vorstandstreffen: Boutique-Hotels, private Gulet-Touren in der Ägäis, "
                "Gala-Dinner. Gruppen von 15–80 Personen, 4 Nächte ab €700.",
    h1="DMC Bodrum: Incentives, Gulet-Touren und Vorstandstreffen",
    crumb="DMC Bodrum", lead="DE DMC Bodrum", interest="Bodrum DMC",
    lede="In Bodrum organisieren wir Incentive-Reisen, Premium-Firmenevents und Vorstandstreffen. Bodrum passt am "
         "besten zu Gruppen von 15–80 Personen: private Gulet-Touren in der Ägäis, Boutique-Hotels und Kultur. Das "
         "beste Preis-Leistungs-Verhältnis bieten Mai–Juni und Oktober.",
    sections=[
        section("Reisezeiten in Bodrum",
                table("Wann nach Bodrum?", ["Saison", "Monate", "Temperatur", "Hotelpreise"], [
                    ["Zwischensaison (beste Zeit für MICE)", "Mai–Juni, Oktober", "22–28 °C", "20–35 % unter der Hochsaison"],
                    ["Hochsaison", "Juli–August", "32–38 °C", "am höchsten"],
                    ["Spätsaison", "September", "28–32 °C", "10–20 % unter der Hochsaison"],
                    ["Vorsaison", "April", "17–22 °C", "25–40 % unter der Hochsaison"]])),
        section("Bodrum auf einen Blick",
                table("Eckdaten für Gruppenplaner", ["Thema", "Details"], [
                    ["Flughafen", "Milas-Bodrum (BJV), 30–45 Minuten nach Bodrum und zur Marina Yalıkavak"],
                    ["Typische Gruppe", "15–80 Personen; bis 120 in mehreren Häusern"],
                    ["Gulets", "8–12 Personen (Standard), 20–40 (großer Gulet), Flottille bis 80 Personen"],
                    ["Incentive-Budget", "€700–1.200 pro Person (4 Nächte: Boutique-Hotel, Gulet-Tag, Gala)"]])),
        section("Firmenevents und Tagungen in Bodrum",
                "<p>Bodrum eignet sich für Vorstandstreffen, Corporate Hospitality und Incentive-Gruppen bis 80 "
                "Personen (bis etwa 120 in mehreren Häusern). Das größte Resort der Halbinsel, D-Maris Bay, hat rund "
                "350 Zimmer. Größere Plenarkonferenzen planen Sie besser in Antalya oder Istanbul und hängen Bodrum als "
                'Incentive-Programm an: <a href="/de/dmc-istanbul/">DMC Istanbul</a>, <a href="/de/dmc-antalya/">DMC Antalya</a>.</p>',
                "<ul><li>Boutique-Hotels, Resorts und private Villen auf der ganzen Halbinsel</li>"
                "<li>Gulet-Touren und Flottillen in der Ägäis (Mai–Oktober)</li>"
                "<li>Transfers ab BJV und VIP-Transport</li>"
                "<li>Gala-Dinner auf Terrassen, in der Burg von Bodrum und Abende in traditionellen Meyhanes</li></ul>"),
    ],
    faq=[
        ("Wann ist die beste Zeit für eine Firmenreise nach Bodrum?",
         "Mai–Juni und Oktober: 22–28 °C, alle Hotels und Gulets sind in Betrieb, und die Preise liegen 20–35 % unter "
         "Juli und August."),
        ("Welche Gruppengröße passt zu Bodrum?",
         "Am besten 15–80 Personen. Gruppen von 80–120 verteilen wir auf zwei Häuser. Ab 120 Personen sind Antalya oder "
         "Belek die bessere Wahl."),
        ("Was kostet eine Incentive-Reise nach Bodrum?",
         "Als Richtwert €700–1.200 pro Person für 4 Nächte in der Zwischensaison, mit Boutique-Hotel, Gulet-Tag und "
         "Gala-Dinner."),
    ],
))

PAGES.append(dict(
    path="/de/eventproduktion-tuerkei/", en="/services/event-production/",
    title="Eventproduktion Türkei | Veranstaltungstechnik, Bühne & LED",
    description="Eventproduktion und Veranstaltungstechnik in der Türkei: Ton, Licht, Bühne, LED-Wände, Branding, "
                "Umsetzung vor Ort für Agenturen in Antalya, Istanbul und Belek.",
    h1="Eventproduktion in der Türkei: Veranstaltungstechnik, Bühne und Umsetzung vor Ort",
    crumb="Eventproduktion Türkei", lead="DE Eventproduktion", interest="Event Production",
    cta="Produktions-Briefing senden",
    lede="Wir koordinieren Eventproduktion und lokale Umsetzung in der Türkei für Agenturen und Planer: "
         "Veranstaltungstechnik, Bühne, Licht, Branding, Venue-Logistik, Transfers und Betreuung vor Ort – als Teil "
         "eines gemeinsamen Programmplans statt als isolierter Technik-Einkauf.",
    sections=[
        section("Leistungen der Eventproduktion",
                "<ul><li><strong>Ton, Bild und Technik</strong> – Beschallung, Bildschirme, Präsentationssysteme und Mikrofone, abgestimmt auf Format und Venue</li>"
                "<li><strong>Bühne und Aufbau</strong> – Bühnen, Backdrops, Präsentationsflächen und Bestuhlung nach dem Ablauf</li>"
                "<li><strong>Licht</strong> – Funktions-, Event- und Bühnenlicht passend zu Raum und Programm</li>"
                "<li><strong>Branding</strong> – Beschilderung, Bühnengrafik, Wegeleitung und gebrandete Elemente</li>"
                "<li><strong>Lieferantenkoordination</strong> – Technik, Venue, Transport und Catering nach einem gemeinsamen Plan</li>"
                "<li><strong>Produktionsleitung vor Ort</strong> – Zeitplan, Aufbau, Technik-Checks, Durchführung und Abbau</li></ul>"),
        section("Veranstaltungstechnik in der Türkei: was lokal verfügbar ist",
                table("Technik-Checkliste für MICE und Firmenevents", ["Element", "Lokal verfügbar", "Hinweis"], [
                    ["Standard-AV (PA, Mikrofone, Bildschirme)", "Ja, überall", "An allen großen MICE-Standorten lokal beschaffbar"],
                    ["LED-Wände und Großbildschirme", "Ja – Istanbul, Antalya, Belek", "Pixel Pitch und Panels im Briefing festlegen"],
                    ["Bühnen und Podeste", "Ja", "Schwere Gala-Bühnen können längere Vorlaufzeiten haben"],
                    ["Rigging und Traversen", "Ja – Istanbul und Antalya", "Hängepunkte prüfen; manche Resort-Venues haben Lastgrenzen"],
                    ["Moving Heads und Lichtsteuerung", "Ja – Istanbul und Antalya", "Für große Events früh reservieren"],
                    ["Broadcast und Streaming", "Teilweise", "Mehrkamera- und High-End-Broadcast ggf. mit internationaler Crew"],
                    ["Simultandolmetsch-Technik", "Ja", "Kabinen, Empfänger und Dolmetscher lokal verfügbar"],
                    ["Pyrotechnik und Spezialeffekte", "Teilweise", "Genehmigungen und Venue-Auflagen beachten"],
                    ["Druck und Beschilderung", "Ja", "Kurze Vorlaufzeiten möglich; komplexe Bauten brauchen länger"],
                    ["Event-Personal und Hostessen", "Ja", "Mehrsprachig; Englisch/Türkisch Standard, weitere Sprachen auf Anfrage"]])),
        section("So läuft die Produktion ab",
                mp.steps([
                    ("Briefing", "Zielort, Termin, Venue-Status, Gästezahl, Format, Programm, Branding und bekannte Technik-Anforderungen."),
                    ("Technische Prüfung", "Eignung der Venue, Umfang, Zugang, Zeiten und Lieferanten gegen das Briefing."),
                    ("Produktionsplanung", "Technik, lokale Lieferanten, Aufbauzeiten und Ablauf in einem Betriebsplan."),
                    ("Abstimmung vor dem Event", "Venue, Agentur, Transport, Lieferanten und Programmteam auf einen Zeitplan."),
                    ("Umsetzung vor Ort", "Aufbau, Durchführung und Abbau nach dem vereinbarten Plan."),
                ])),
        section("Eventproduktion in Antalya, Istanbul, Belek, Kappadokien und Bodrum",
                "<p>Die Anforderungen hängen von Venue und Programm ab, nicht nur vom Zielort. In Istanbul geht es oft um "
                "Stadt-Konferenzen und Programme mit mehreren Locations, in Antalya und Belek um Resort-Konferenzen, "
                "Incentives und Galas, in Bodrum und Kappadokien um kleinere, erlebnisorientierte Formate.</p>",
                '<p class="section-more"><a href="/de/dmc-istanbul/">DMC Istanbul</a> · <a href="/de/dmc-antalya/">DMC Antalya</a> · '
                '<a href="/de/dmc-belek/">DMC Belek</a> · <a href="/de/dmc-kappadokien/">DMC Kappadokien</a> · '
                '<a href="/de/dmc-bodrum/">DMC Bodrum</a></p>'),
        section("Lokaler Produktionspartner für internationale Agenturen",
                "<p>Die Agentur behält Konzept, Kundenbeziehung und Regie; wir sind die lokale Umsetzungsebene in der "
                "Türkei – als klar definierter Produktionsumfang oder innerhalb eines größeren DMC-Auftrags. Mehr dazu: "
                '<a href="/de/white-label-dmc-tuerkei/">White-Label-DMC Türkei</a>.</p>'),
    ],
    faq=[
        ("Welche Veranstaltungstechnik ist in der Türkei lokal verfügbar?",
         "Standard-AV, LED-Wände, Bühnen, Rigging, Moving Lights, Simultandolmetsch-Technik, Druck und Event-Personal "
         "sind lokal verfügbar – LED, Rigging und Moving Lights vor allem in Istanbul und Antalya. Mehrkamera-Broadcast "
         "und manche Spezialeffekte brauchen ggf. internationale Crew oder Genehmigungen."),
        ("Was braucht ihr für ein Produktions-Briefing?",
         "Zielort, Termin und Gästezahl; Eventformat und Venue-Status; Ablauf und Präsentationen; Bühne, Ton und Licht; "
         "Branding und Catering-Zeiten; Transport; Auf- und Abbauzeiten; Budgetrahmen und technische Vorgaben."),
        ("Warum ein lokaler Partner für die Eventproduktion?",
         "Ein lokaler Partner ist eine einzige Schnittstelle für Lieferanten, Venue, Logistik und Umsetzung vor Ort. Das "
         "vermeidet Brüche, wenn eine Agentur das Event aus der Ferne steuert."),
    ],
))


# --- English peers and hub -------------------------------------------------------

def patch_english(en, de):
    path = os.path.join(ROOT, en.strip("/"), "index.html")
    text = hc.apply(_read(path), en)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def patch_hub():
    text = _read(HUB_FILE)
    header_end = text.index('<main id="main-content">')
    footer_start = text.index("</main>")
    text = localise_links(text[:header_end]) + text[header_end:footer_start] + localise_links(text[footer_start:])
    text = re.sub(r"[ \t]*" + re.escape(LB) + r".*?" + re.escape(LE) + r"\n", "", text, flags=re.S)
    links = "".join('<a href="%s">%s</a>' % (u, LABEL[u]) for u in LABEL)
    block = ('    %s\n    <section class="page-section">\n      <h2>Unsere Leistungen auf Deutsch</h2>\n'
             '      <p class="cluster-links">%s</p>\n    </section>\n    %s\n') % (LB, links, LE)
    for en, de in PEERS.items():
        text = text.replace('<h3><a href="%s">' % en, '<h3><a href="%s">' % de)
    news = "    <!-- news-hub-de:begin -->"  # tools/insights_build.py block stays after this one
    anchor = text.index(news) if news in text else text.index('    <section class="page-section">\n      <h2>Unsere Zielorte</h2>')
    text = text[:anchor] + block + text[anchor:]
    with open(HUB_FILE, "w", encoding="utf-8") as handle:
        handle.write(text)


def main():
    identity, header, footer = chrome()
    for p in PAGES:
        rel = p["path"].strip("/") + "/index.html"
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(render(p, identity, header, footer) + "\n")
        patch_english(p["en"], p["path"])
        print("wrote %s  (<- %s)" % (p["path"], p["en"]))
    patch_hub()
    print("hub %s: links to %d German pages" % (HUB, len(PAGES)))
    hc.run()


if __name__ == "__main__":
    main()
