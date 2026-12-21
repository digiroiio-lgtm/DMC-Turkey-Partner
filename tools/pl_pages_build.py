#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the Polish (pl) pages under /pl/.

Usage: python3 tools/pl_pages_build.py   (then: python3 tools/sitemaps.py)

Why Polish: Google Search Console (Sep–Dec 2026) shows Poland as the third
market by impressions (639) with no Polish pages; Polish users find our English
corporate-events, Cappadocia and Bodrum pages. Polish search demand (Semrush,
database "pl", December 2026): wyjazd integracyjny 2,400/month, wyjazdy
integracyjne 480, eventy firmowe 390, organizacja konferencji 320, incentive
travel 260, event firmowy 210, organizacja eventów firmowych 210, wyjazdy
firmowe 170, wyjazdy grupowe 170, wyjazdy motywacyjne 110, kapadocja wycieczka
1,000, antalya transfer 70.

Pages (English peer in brackets; hreflang from tools/hreflang_clusters.py):
  /pl/dmc-turcja/                     hub            (/dmc-turkey/)
  /pl/wyjazdy-integracyjne-turcja/    team trips     (no English peer)
  /pl/wyjazdy-motywacyjne-turcja/     incentives     (/incentive-travel-turkey/)
  /pl/eventy-firmowe-turcja/          corporate      (/corporate-events-turkey/)
  /pl/mice-turcja/                    MICE           (/mice-turkey/)
  /pl/wyjazdy-grupowe-turcja/         group travel   (/group-travel-turkey/)
  /pl/dmc-antalya/                    Antalya        (/destinations/antalya/)
  /pl/transfer-lotnisko-antalya/      transfers      (/antalya-airport-transfers-group-transport/)
  /pl/koszty-eventow-antalya/         event costs    (/event-costs/antalya/)
  /pl/dmc-kapadocja/                  Cappadocia     (/destinations/cappadocia/)
  /pl/dmc-bodrum/                     Bodrum         (/destinations/bodrum/)
  /pl/white-label-dmc-turcja/         white label    (/white-label-dmc-turkey/)

The header and footer are the site's English chrome (tools/cop31_render.py)
with visible labels translated and menu links pointed at Polish pages. Only
facts already published on the English pages are used: no new prices,
capacities or promises. The copy must be reviewed by a native Polish speaker
before it is promoted. Idempotent.
"""

import html as htmllib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cop31_render import FOOTER, HEADER, ROOT, table  # noqa: E402
import business_travel_build  # noqa: E402
import hreflang_clusters as hc  # noqa: E402
import market_pages_build as mp  # noqa: E402
import site_header_cta  # noqa: E402
import site_seo  # noqa: E402

UPDATED_ISO = "2026-12-05"
HUB = "/pl/dmc-turcja/"
NEWS_B, NEWS_E = "<!-- news-hub-pl:begin -->", "<!-- news-hub-pl:end -->"
FAQ_ANCHOR = '    <section class="page-section">\n      <h2>Najczęstsze pytania</h2>'

# English page -> Polish page (menu and footer links)
PEERS = {c["en"]: c["pl"] for c in hc.CLUSTERS if "pl" in c}

CHROME_PL = {
    "Skip to main content": "Przejdź do treści", "Menu": "Menu", "Solutions": "Rozwiązania",
    "DMC Turkey": "DMC Turcja", "White-Label DMC": "White-label DMC", "MICE Turkey": "MICE Turcja",
    "Incentive Travel": "Wyjazdy motywacyjne", "Corporate Events": "Eventy firmowe", "Group Travel": "Wyjazdy grupowe",
    "Services": "Usługi", "Services Overview": "Przegląd usług", "Hotel Sourcing": "Wybór hoteli",
    "Transportation & Logistics": "Transport i logistyka", "Venue Sourcing": "Wybór miejsc eventowych",
    "Event Production": "Produkcja eventów", "Incentive Programs": "Programy motywacyjne",
    "Meetings & Conferences": "Spotkania i konferencje", "Ground Handling": "Obsługa naziemna",
    "Destinations": "Destynacje", "Destinations Overview": "Przegląd destynacji", "Istanbul": "Stambuł",
    "Cappadocia": "Kapadocja", "Antalya DMC": "DMC Antalya", "Event Production & AV": "Produkcja eventów i AV",
    "Exhibition Stands": "Stoiska targowe", "Event Staff": "Personel eventowy",
    "Airport Transfers & Transport": "Transfer z lotniska i transport", "Transfer Prices": "Ceny transferów",
    "Last-Minute Support": "Wsparcie last minute", "Company": "Firma", "About": "O nas",
    "Agency Partners": "Partnerzy agencyjni", "Selected Works": "Realizacje", "Industries": "Branże", "Why Turkey": "Dlaczego Turcja",
    "Guides": "Poradniki", "Insights": "Analizy", "MICE Calendar": "Kalendarz MICE", "Contact": "Kontakt",
    "Book a Partner Call": "Umów rozmowę", "Request a Proposal": "Zapytaj o ofertę",
    "Local DMC, MICE and white-label event execution across Turkey.":
        "Lokalny DMC: MICE, eventy i realizacja white-label w całej Turcji.",
    "Solutions & Services": "Rozwiązania i usługi", "All Services": "Wszystkie usługi",
    "All Destinations": "Wszystkie destynacje", "Planning Guides": "Poradniki planowania",
    "MICE in Turkey Guide": "Poradnik MICE w Turcji", "Event Cost Guide": "Koszty eventów",
    "Off-Season Events": "Eventy poza sezonem", "Corporate Retreats": "Wyjazdy integracyjne", "Group Hotel Offers": "Oferty hoteli dla grup",
    "MICE Events Calendar": "Kalendarz targów MICE", "Event Costs": "Koszty eventów",
    "Guides & Insights": "Poradniki i analizy", "Antalya Event Services": "Usługi eventowe w Antalyi",
    "DMC Turkey Partner is operated by": "Operatorem DMC Turkey Partner jest",
    "TÜRSAB Agency No:": "Numer agencji TÜRSAB:", "Published TÜRSAB record": "Wpis w rejestrze TÜRSAB",
    "DmcTurkeyPartner.com. All rights reserved.": "DmcTurkeyPartner.com. Wszelkie prawa zastrzeżone.",
    "Privacy": "Prywatność", "Cookies": "Cookies", "Cookie Settings": "Ustawienia cookies", "Terms": "Regulamin",
}
ARIA_PL = {"DMC Turkey Partner — home": "DMC Turkey Partner — strona główna", "Primary": "Nawigacja główna",
           "Registered agency and contact details": "Dane zarejestrowanej agencji i kontakt"}


def localise(fragment):
    fragment = site_header_cta.sync(fragment, False)  # UK Fam Trip campaign: not for Poland
    fragment = business_travel_build.strip_nav(fragment)  # English-only menu items
    for en, pl in PEERS.items():
        fragment = fragment.replace('href="%s"' % en, 'href="%s"' % pl)

    def text_node(match):
        raw = match.group(1)
        key = htmllib.unescape(raw.strip())
        if key in CHROME_PL:
            return ">" + raw.replace(raw.strip(), htmllib.escape(CHROME_PL[key], quote=False)) + "<"
        return match.group(0)

    fragment = re.sub(r">([^<>]+)<", text_node, fragment)
    for english, polish in ARIA_PL.items():
        fragment = fragment.replace('"%s"' % english, '"%s"' % polish)
    return fragment


def chrome():
    return localise(HEADER), localise(FOOTER)


# --- page parts ------------------------------------------------------------------

def section(h2, *inner):
    return "\n".join(['    <section class="page-section">', "      <h2>%s</h2>" % h2]
                     + ["      " + i for i in inner] + ["    </section>"])


FORM = dict(
    anchor="zapytanie", honeypot="Strona firmy (proszę nie wypełniać)",
    h2="Wyślij zapytanie",
    lede="Prosimy podać destynację, wielkość grupy i termin. Odpowiadamy w ciągu 1 dnia roboczego.",
    name_l="Imię i nazwisko", company_l="Firma", email_l="Służbowy e-mail", dest_l="Destynacja",
    dest_ph="Wybierz destynację", group_l="Przybliżona wielkość grupy", group_ph="Wybierz wielkość",
    type_l="Rodzaj projektu", type_ph="Wybierz rodzaj projektu", dates_l="Termin wyjazdu / eventu", start="Data rozpoczęcia",
    end="Data zakończenia", unconf="Termin nie jest jeszcze potwierdzony", brief_l="Krótki opis projektu", optional="opcjonalnie",
    brief_ph="3-dniowy wyjazd motywacyjny dla ok. 120 osób w Antalyi ...",
    privacy='Dane kontaktowe wykorzystamy do odpowiedzi na zapytanie, zgodnie z <a href="/privacy-policy/">polityką prywatności</a> (w języku angielskim). Oferta nie jest rezerwacją. Prosimy nie przesyłać kopii paszportów, danych kart płatniczych ani danych wrażliwych.',
    submit="Wyślij zapytanie", ok_h="Dziękujemy – otrzymaliśmy Państwa zapytanie.",
    ok_p="Odpowiemy w ciągu 1 dnia roboczego, a szczegółową ofertę prześlemy w ciągu 3–5 dni roboczych.",
    s0="Poniżej 20", s_nc="Jeszcze nie wiadomo", cappadocia="Kapadocja", multi="Kilka destynacji", nd="Jeszcze nie wybrano",
    t_conf="Spotkanie / konferencja", t_inc="Wyjazd motywacyjny", t_corp="Event firmowy", t_grp="Wyjazd grupowy",
    t_wl="Wsparcie white-label DMC", t_oth="Inne",
    hidden_extra='<input type="hidden" name="locale" value="pl">',
    i18n={
        "sending": "Wysyłanie…",
        "sent": "Zapytanie wysłane",
        "error": "Nie udało się wysłać zapytania. Wpisane dane zostały zachowane: prosimy spróbować ponownie lub napisać na hello@dmcturkeypartner.com.",
        "datesRequired": "Prosimy podać termin wyjazdu lub eventu albo zaznaczyć „Termin nie jest jeszcze potwierdzony”.",
        "dateOrder": "Data zakończenia nie może być wcześniejsza niż data rozpoczęcia.",
        "modalClose": "Zamknij",
        "modalTitle": "Dziękujemy!",
        "modalSub": "Otrzymaliśmy Państwa zapytanie.",
        "modalDesc": "Odpowiemy w ciągu 1 dnia roboczego, a szczegółową ofertę prześlemy w ciągu 3–5 dni roboczych.",
        "modalFasterTitle": "Potrzebują Państwo szybszej odpowiedzi?",
        "modalFasterText": "W pilnych sprawach można skontaktować się z naszym zespołem bezpośrednio przez WhatsApp.",
        "modalWhatsapp": "Przejdź do WhatsApp",
        "modalBack": "Wróć na stronę",
        "modalNote": "Zapytanie zostało już wysłane. Nie trzeba wysyłać go ponownie.",
        "whatsappMessage": "Dzień dobry, właśnie wysłałem(-am) zapytanie przez Państwa stronę i chciał(a)bym omówić szczegóły z zespołem.",
        "fieldRequired": "Prosimy wypełnić to pole.",
        "emailInvalid": "Prosimy podać poprawny adres e-mail.",
    },
    expect="<li>Odpowiedź w ciągu 1 dnia roboczego</li><li>Szczegółowa oferta w 3–5 dni roboczych</li><li>Stała osoba kontaktowa po potwierdzeniu</li>",
)

AGENCY = ("Operatorem DMC Turkey Partner jest ANTALYA GOLF MCD TRAVEL (PMR Turizm İnşaat Ticaret Ltd. Şti.), "
          "biuro podróży zarejestrowane w TÜRSAB pod numerem 12434, z siedzibą w Muratpaşa w Antalyi.")
COST_NOTE = ('<p class="price-note">Orientacyjne kwoty na osobę, bez przelotów, dla grup 50–150 osób w sezonie '
             "przejściowym (kwiecień–czerwiec, wrzesień–listopad). W szczycie sezonu (lipiec–sierpień) obowiązuje "
             "dopłata 15–25%.</p>")
PRICE_NOTE = ('<p class="price-note">Orientacyjne ceny za pojazd w EUR, plus ewentualne podatki. Ostateczna cena zależy '
              "od potwierdzonej trasy, terminu, bagażu i dostępności pojazdów.</p>")


def form(p):
    slug = p["path"].strip("/").split("/")[-1]
    L = dict(FORM, name="pl-%s-brief" % slug)
    return mp.form_html(L, "pl-" + slug[:12])


LABEL = {}  # filled after PAGES


def more_links(path, en):
    links = "".join('<a href="%s">%s</a>' % (u, t) for u, t in LABEL.items() if u != path)
    out = ('    <section class="page-section">\n      <h2>Więcej po polsku</h2>\n'
           '      <p class="cluster-links">%s</p>\n' % links)
    if en:
        out += ('      <p class="section-more">Ta strona po angielsku: <a href="%s" hreflang="en" lang="en">English version</a>.</p>\n' % en)
    return out + "    </section>"


def render(p, header, footer):
    crumbs = [("Strona główna", "/"), ("DMC Turcja", HUB)] + ([] if p["path"] == HUB else [(p["crumb"], p["path"])])
    blocks = mp.schema("pl", p["h1"], p["path"], p["description"], crumbs, p["faq"])
    blocks = blocks.replace('"dateModified":"%s"' % mp.UPDATED_ISO, '"dateModified":"%s"' % UPDATED_ISO)
    head = mp.head("pl", p["title"], p["description"], p["path"], p["lead"], p["interest"], blocks,
                   hc.block(p["path"]).rstrip("\n"))
    head = head.replace('  <meta property="og:site_name" content="DMC Turkey Partner">',
                        '  <meta property="og:site_name" content="DMC Turkey Partner">\n  <meta property="og:locale" content="pl_PL">')
    hero = "\n".join([
        mp.crumbs_html(crumbs),
        '    <section class="page-section" data-cta-location="hero">',
        "      <h1>%s</h1>" % p["h1"],
        '      <p class="reviewed-note">Aktualizacja: <time datetime="2026-12">grudzień 2026</time></p>',
        '      <p class="page-section__lede">%s</p>' % p["lede"],
        '      <div class="hero-actions"><a class="btn btn--primary" href="#zapytanie">%s</a></div>' % p.get("cta", "Zapytaj o ofertę"),
        "    </section>",
    ])
    parts = [hero] + p["sections"]
    parts += [mp.faq_html("Najczęstsze pytania", p["faq"]), form(p), more_links(p["path"], p.get("en"))]
    footer = footer.replace('<a href="%s" hreflang="pl" lang="pl">Polski</a>' % HUB,
                            '<a href="%s" hreflang="en" lang="en">English</a>' % (p.get("en") or "/"))
    return head + "\n" + header + '<main id="main-content">\n' + "\n".join(parts) + "\n  </main>" + footer


# --- pages -----------------------------------------------------------------------

PAGES = []

PAGES.append(dict(
    path=HUB, en="/dmc-turkey/",
    title="DMC Turcja | Wyjazdy firmowe, eventy i MICE w Turcji",
    description="DMC w Turcji od 2006 roku: wyjazdy integracyjne i motywacyjne, eventy firmowe i konferencje w Antalyi, "
                "Stambule, Kapadocji i Bodrum. Lokalna realizacja.",
    h1="DMC Turcja: lokalny partner wyjazdów firmowych, eventów i MICE",
    crumb="DMC Turcja", lead="PL Landing", interest="DMC Turcja",
    lede="DMC Turkey Partner to firma zarządzająca destynacją (DMC) z siedzibą w Antalyi, działająca w Turcji od 2006 "
         "roku. Dla agencji eventowych, organizatorów wyjazdów motywacyjnych i firm realizujemy wyjazdy integracyjne, "
         "programy incentive, konferencje i eventy firmowe w Antalyi, Beleku, Stambule, Kapadocji i Bodrum – od "
         "hoteli i miejsc eventowych przez transfery i produkcję po obsługę na miejscu.",
    sections=[
        section("Co robi DMC w Turcji",
                mp.cards([
                    ("Hotele", "Zakwaterowanie grup, pule pokoi, hotele konferencyjne i resorty."),
                    ('<a href="/pl/transfer-lotnisko-antalya/">Transfery i transport</a>', "Transfery z lotniska, autokary, busy z kierowcą i transport VIP."),
                    ("Miejsca eventowe", "Sale konferencyjne, miejsca na kolacje galowe i nietypowe lokalizacje."),
                    ('<a href="/pl/mice-turcja/">MICE i eventy</a>', "Spotkania, wyjazdy motywacyjne, konferencje, eventy firmowe i gale."),
                    ("Produkcja eventów", "Scena, światło, dźwięk, ekrany LED i koordynacja techniczna."),
                    ("Personel i rejestracja", "Hostessy, rejestracja uczestników i tłumacze."),
                ])),
        section("Nasze destynacje",
                mp.cards([
                    ('<a href="/pl/dmc-antalya/">Antalya</a>', "Duże grupy, konferencje, wyjazdy motywacyjne i resorty all inclusive."),
                    ('<a href="/destinations/belek/">Belek</a>', "Resorty konferencyjne i golf, 30–45 minut od lotniska w Antalyi."),
                    ('<a href="/destinations/istanbul/">Stambuł</a>', "Konferencje, spotkania i eventy firmowe w mieście."),
                    ('<a href="/pl/dmc-kapadocja/">Kapadocja</a>', "Balony, hotele w jaskiniach i kameralne programy motywacyjne."),
                    ('<a href="/pl/dmc-bodrum/">Bodrum</a>', "Wyjazdy premium, rejsy guletami i spotkania zarządów."),
                ]),
                '<p class="section-more">Strony Belek i Stambuł są w języku angielskim.</p>'),
        section("Dojazd z Polski",
                "<p>Lotnisko w Antalyi (AYT) ma bezpośrednie połączenia m.in. z Warszawy, Londynu, Frankfurtu, "
                "Amsterdamu, Wiednia i Dubaju. Do hoteli w mieście jedzie się 15–30 minut, do resortów w Beleku "
                "30–45 minut. Rozkłady lotów zmieniają się sezonowo – połączenia sprawdzamy dla Państwa terminu.</p>"),
        section("Orientacyjne budżety",
                "<p>Publikowane kwoty na osobę, bez przelotów, sezon przejściowy (kwiecień–czerwiec, wrzesień–listopad):</p>",
                "<ul><li>Wyjazd motywacyjny, 4 noce, resort 5* all inclusive w Antalyi (50–150 osób): €500–750 – "
                '<a href="/pl/koszty-eventow-antalya/">koszty eventów w Antalyi</a></li>'
                "<li>Konferencja firmowa, 3 noce, resort 5* all inclusive w Antalyi: €400–600</li>"
                "<li>Program w Kapadocji, 3 noce w hotelu w jaskini: €800–1200 – "
                '<a href="/pl/dmc-kapadocja/">DMC Kapadocja</a></li></ul>',
                COST_NOTE),
        section("Jak przebiega współpraca",
                mp.steps([
                    ("Zapytanie", "Destynacja, termin, wielkość grupy i rodzaj projektu."),
                    ("Odpowiedź w ciągu 1 dnia roboczego", "Sprawdzamy, co jest możliwe, i zadajemy właściwe pytania."),
                    ("Szczegółowa oferta", "W ciągu 3–5 dni roboczych."),
                    ("Opiekun i realizacja", "Po potwierdzeniu projektem zajmuje się stała osoba kontaktowa na miejscu."),
                ])),
        section("Partner na miejscu",
                "<p>%s Referencje ze zdjęciami: <a href=\"/selected-works/\">Selected Works</a> (w języku angielskim).</p>" % AGENCY),
    ],
    faq=[
        ("Czym zajmuje się DMC w Turcji?",
         "DMC organizuje lokalną część projektu: hotele i miejsca eventowe, transfery i transport, produkcję eventu, "
         "personel i obsługę na miejscu. Agencja lub firma nie musi sama koordynować każdego dostawcy."),
        ("W jakich miejscach Turcji działacie?",
         "W Antalyi, Beleku, Stambule, Kapadocji i Bodrum. W Turcji działamy od 2006 roku."),
        ("Jak szybko dostaniemy ofertę?",
         "Odpowiadamy w ciągu 1 dnia roboczego, a szczegółową ofertę przesyłamy w ciągu 3–5 dni roboczych."),
        ("Czy możecie pracować dla naszej agencji jako partner white-label?",
         "Tak. Agencja zachowuje relację z klientem, a my odpowiadamy za realizację w Turcji."),
    ],
))

PAGES.append(dict(
    path="/pl/wyjazdy-integracyjne-turcja/", en=None,
    title="Wyjazd integracyjny do Turcji | Antalya, Kapadocja, Bodrum",
    description="Wyjazdy integracyjne do Turcji dla firm: resorty all inclusive w Antalyi, balony w Kapadocji, rejsy w "
                "Bodrum. Hotele, transfery i program na miejscu.",
    h1="Wyjazd integracyjny do Turcji: hotele, program i transfery z jednej ręki",
    crumb="Wyjazdy integracyjne", lead="PL Integracja", interest="Team Trips",
    lede="Wyjazd integracyjny do Turcji łączy ciepły klimat, krótki lot z Polski i resorty all inclusive, w których "
         "łatwo zaplanować budżet. Organizujemy na miejscu hotele, transfery, aktywności zespołowe, kolacje i wieczory "
         "firmowe – dla działów, całych firm i agencji, które przygotowują wyjazd dla klienta.",
    sections=[
        section("Gdzie zorganizować wyjazd integracyjny w Turcji",
                mp.cards([
                    ('<a href="/pl/dmc-antalya/">Antalya i Belek</a>', "Resorty all inclusive, plaże, sale konferencyjne i bezpośrednie loty z Warszawy."),
                    ('<a href="/pl/dmc-kapadocja/">Kapadocja</a>', "Lot balonem o świcie, hotele w jaskiniach, trekking w dolinach – najlepiej dla 15–100 osób."),
                    ('<a href="/pl/dmc-bodrum/">Bodrum</a>', "Rejsy guletami po Morzu Egejskim i butikowe hotele dla 15–80 osób."),
                    ('<a href="/destinations/istanbul/">Stambuł</a>', "Miasto, kultura i kuchnia – dobre na krótki wyjazd połączony ze spotkaniem."),
                ])),
        section("Co obejmuje organizacja",
                "<ul><li>Wybór hotelu i pula pokoi dla całej grupy</li>"
                '<li><a href="/pl/transfer-lotnisko-antalya/">Transfery z lotniska</a> i transport w trakcie programu</li>'
                "<li>Aktywności zespołowe, wycieczki i kolacje dla grupy</li>"
                "<li>Wieczór firmowy lub gala: miejsce, scena, nagłośnienie i obsługa</li>"
                "<li>Sala na spotkanie lub warsztaty, jeśli wyjazd łączy integrację z pracą</li>"
                "<li>Opiekun na miejscu od przylotu do wylotu</li></ul>"),
        section("Ile kosztuje wyjazd integracyjny do Turcji?",
                table("Orientacyjne budżety na osobę (EUR)", ["Program", "Noce", "Na osobę"], [
                    ["Antalya, resort 5* all inclusive", "4", "€500–750"],
                    ["Antalya z kolacją galową", "4", "€600–900"],
                    ["Belek, resort 5* all inclusive", "4", "€600–950"],
                    ["Kapadocja, hotel w jaskini, balon, kolacja w dolinie", "3", "€800–1200"],
                    ["Bodrum, hotel butikowy, dzień na gulecie, gala", "4", "€700–1200"]]),
                COST_NOTE,
                '<p class="section-more">Szczegóły kosztów: <a href="/pl/koszty-eventow-antalya/">koszty eventów w Antalyi</a>.</p>'),
        section("Kiedy jechać",
                "<p>Najlepsze terminy to kwiecień–czerwiec oraz wrzesień–listopad: ciepło, ale bez upałów, a hotele "
                "mają lepszą dostępność dla większych grup niż w lipcu i sierpniu. W Kapadocji loty balonem są "
                "najpewniejsze od kwietnia do czerwca i we wrześniu–październiku; zimą zawsze planujemy poranek "
                "rezerwowy.</p>"),
    ],
    faq=[
        ("Ile kosztuje wyjazd integracyjny do Turcji?",
         "Orientacyjnie €500–750 na osobę za 4 noce w resorcie 5* all inclusive w Antalyi, bez przelotów, dla grup "
         "50–150 osób w sezonie przejściowym. Z kolacją galową €600–900."),
        ("Jaka wielkość grupy jest odpowiednia?",
         "Antalya i Belek przyjmą także duże grupy firmowe. Kapadocja najlepiej sprawdza się dla 15–100 osób, Bodrum "
         "dla 15–80 osób."),
        ("Czy możemy połączyć wyjazd integracyjny ze spotkaniem lub konferencją?",
         "Tak. Salę, technikę i program integracyjny koordynujemy w jednym planie."),
        ("Jak zacząć?",
         "Wystarczy wysłać formularz poniżej z terminem, wielkością grupy i preferowaną destynacją."),
    ],
))

PAGES.append(dict(
    path="/pl/wyjazdy-motywacyjne-turcja/", en="/incentive-travel-turkey/",
    title="Wyjazdy motywacyjne Turcja | Incentive travel w Antalyi",
    description="Wyjazdy motywacyjne (incentive travel) do Turcji: hotele, transfery, atrakcje i gale. Antalya 4 noce "
                "€500–750, Belek €600–950 na osobę. Realizacja od 2006 roku.",
    h1="Wyjazdy motywacyjne do Turcji: incentive travel zaplanowany i zrealizowany na miejscu",
    crumb="Wyjazdy motywacyjne", lead="PL Incentive", interest="Incentive Travel",
    lede="Wyjazd motywacyjny do Turcji łączy zakwaterowanie, transport grupy, atrakcje, wspólne doświadczenia i "
         "momenty nagradzania podczas gali. Naszą rolą na miejscu jest zamiana Państwa koncepcji nagrody w spójny i "
         "wykonalny program.",
    sections=[
        section("Zakres programu incentive",
                mp.cards([
                    ("Wybór destynacji i hotelu", "Resort, miasto lub wyjątkowe miejsce – dopasowane do profilu grupy."),
                    ("Przylot i transport grupy", "Transfery z lotniska, autokary, busy i przejazdy w trakcie programu."),
                    ("Atrakcje i kolacje", "Aktywności, kolacje i wspólne doświadczenia z realnym harmonogramem."),
                    ("Gala i wręczenie nagród", "Miejsce, produkcja, personel i koordynacja dostawców."),
                ])),
        section("Wyjazdy motywacyjne do Antalyi i Beleku: budżet na osobę",
                "<p>Antalya i Belek to najczęściej wybierane miejsca incentive w Turcji: dzięki resortom 5* all "
                "inclusive budżet łatwo zaplanować.</p>",
                table("Orientacyjne kwoty dla wyjazdów motywacyjnych", ["Program", "Noce", "Na osobę"], [
                    ["Antalya, resort 5* all inclusive", "4", "€500–750"],
                    ["Antalya z kolacją galową", "4", "€600–900"],
                    ["Belek, resort 5* all inclusive", "4", "€600–950"],
                    ["Belek, incentive golfowy", "4", "€750–1100"]]),
                "<p>Przykład: wyjazd motywacyjny dla 100 osób do Antalyi to ok. €140 000–190 000 za 4 noce.</p>",
                COST_NOTE),
        section("Destynacje na wyjazd motywacyjny",
                "<p>Antalya i Belek – programy w resortach. <a href=\"/pl/dmc-kapadocja/\">Kapadocja</a> – lot "
                "balonem i hotele w jaskiniach. <a href=\"/pl/dmc-bodrum/\">Bodrum</a> – grupy premium i rejsy po "
                "Morzu Egejskim. Stambuł – spotkania, kultura i eventy w mieście.</p>",
                "<p>Przy wyjeździe na trzy noce warto porównać: ile czasu zostaje w jednym miejscu, a ile kosztuje "
                "druga destynacja w transferach, zameldowaniu i bagażu.</p>"),
        section("Jak planujemy wyjazd motywacyjny",
                mp.steps([
                    ("Cel nagrody", "Grupa docelowa, termin, wielkość grupy, preferowane destynacje i oczekiwane wrażenia."),
                    ("Projekt programu", "Zakwaterowanie, transport, miejsca i atrakcje w jednej propozycji."),
                    ("Realizacja na miejscu", "Kontakt z dostawcami, przejazdy gości i kluczowe momenty programu."),
                ])),
    ],
    faq=[
        ("Ile kosztuje wyjazd motywacyjny do Turcji?",
         "Orientacyjnie za 4 noce w resorcie 5* all inclusive: Antalya €500–750 na osobę (z galą €600–900), Belek "
         "€600–950, incentive golfowy w Beleku €750–1100 – bez przelotów, sezon przejściowy, 50–150 osób."),
        ("Czy wyjazd motywacyjny może obejmować konferencję?",
         "Tak. Sale, produkcję i program nagrody koordynujemy w jednym planie operacyjnym."),
        ("Co powinno znaleźć się w briefie?",
         "Preferowane terminy, wielkość grupy, miasta wylotu, kategoria hotelu, destynacje i cele programu."),
    ],
))

PAGES.append(dict(
    path="/pl/eventy-firmowe-turcja/", en="/corporate-events-turkey/",
    title="Eventy firmowe w Turcji | Organizacja eventów i konferencji",
    description="Organizacja eventów firmowych w Turcji dla 20–500 gości: konferencje, premiery, gale i spotkania "
                "zarządów w Antalyi, Stambule, Bodrum i Kapadocji.",
    h1="Eventy firmowe w Turcji: organizacja, produkcja i obsługa na miejscu",
    crumb="Eventy firmowe", lead="PL Eventy", interest="Corporate Events",
    lede="Planujemy i realizujemy eventy firmowe w Stambule, Antalyi, Beleku, Bodrum i Kapadocji. Pracujemy z "
         "międzynarodowymi agencjami eventowymi i firmami: wybór miejsca, umowy hotelowe, transport grupy, produkcja "
         "eventu i koordynacja na miejscu – dla grup od 20 do 500 gości.",
    sections=[
        section("Formaty eventów, które koordynujemy",
                mp.cards([
                    ("Konferencje i spotkania", "Miejsce, zakwaterowanie, transport uczestników i harmonogram."),
                    ("Premiery produktów i eventy marki", "Miejsce, produkcja i dostawcy dla eventów z mocną prezentacją."),
                    ('<a href="/pl/wyjazdy-integracyjne-turcja/">Wyjazdy integracyjne</a>', "Zakwaterowanie, transport i logistyka programu dla zespołów."),
                    ("Kolacje galowe i nagrody", "Doświadczenie gości, miejsce, technika i koordynacja kluczowych momentów."),
                ])),
        section("Miejsce, produkcja i logistyka gości",
                "<p>Dobry event łączy przestrzeń, scenariusz i drogę gościa. Trasę od przyjazdu do wyjazdu warto "
                "sprawdzić razem z briefem technicznym: rejestracja, widoczność sceny, przestrzeń cateringowa i "
                "podstawienie autokarów decydują, czy sala zadziała. Przy dwudniowym programie trzeba wprost "
                "zaplanować montaż, próbę i demontaż.</p>"),
        section("Organizacja eventów firmowych w Antalyi, Stambule, Kapadocji i Bodrum",
                "<p>Stambuł sprawdza się przy spotkaniach i konferencjach w mieście. Antalya i Belek oferują resorty "
                "dla większych grup i programów hospitality. Bodrum i Kapadocja pasują do kameralnych eventów dla "
                "zarządu i gal z nagrodami.</p>",
                "<p>W Antalyi zapewniamy też produkcję i AV, stoiska targowe, personel i tłumaczy, "
                '<a href="/pl/transfer-lotnisko-antalya/">transfery z lotniska</a> oraz wsparcie last minute – zob. '
                '<a href="/pl/dmc-antalya/">DMC Antalya</a>.</p>'),
        section("Koszty stałe i zależne od liczby uczestników",
                "<p>Wyżywienie i noclegi zależą od potwierdzonej liczby osób, a scena, technika czy wynajem sali "
                "często pozostają podobne w pewnym przedziale. Warto prosić dostawców o jednostkę rozliczenia i "
                'minimalne zamówienie. Kwoty na osobę: <a href="/pl/koszty-eventow-antalya/">koszty eventów w Antalyi</a>.</p>'),
    ],
    faq=[
        ("Jakie eventy firmowe organizujecie w Turcji?",
         "Konferencje, premiery produktów, eventy marki, wyjazdy integracyjne, kolacje galowe i wręczenia nagród w "
         "Stambule, Antalyi, Beleku, Bodrum i Kapadocji."),
        ("Dla jakich grup pracujecie?",
         "Dla grup firmowych od 20 do 500 gości. Stambuł pasuje do większych konferencji, Belek i Antalya do programów "
         "w resortach."),
        ("Co robi DMC przy evencie firmowym?",
         "Umowy z miejscami, pule pokoi, transfery i transport grupy, produkcja (AV, scena, światło), personel i kontakt "
         "z dostawcami. Agencja lub firma zachowuje odpowiedzialność za klienta i budżet."),
    ],
))

PAGES.append(dict(
    path="/pl/mice-turcja/", en="/mice-turkey/",
    title="MICE Turcja | Organizacja konferencji, spotkań i incentive",
    description="MICE w Turcji: organizacja konferencji, spotkań, wyjazdów motywacyjnych i eventów w Stambule, Antalyi, "
                "Kapadocji i Bodrum. Hotele, sale i transport.",
    h1="MICE Turcja: organizacja konferencji, spotkań i wyjazdów motywacyjnych",
    crumb="MICE Turcja", lead="PL MICE", interest="MICE Turkey",
    lede="Projekt MICE udaje się wtedy, gdy hotele, sale, transport, produkcja i zespoły na miejscu działają razem. "
         "Koordynujemy te obszary dla agencji i firm organizujących w Turcji spotkania, konferencje, wyjazdy "
         "motywacyjne i eventy.",
    sections=[
        section("Usługi MICE",
                mp.cards([
                    ("Hotele i zakwaterowanie", "Zakwaterowanie grup, hotele konferencyjne i pule pokoi."),
                    ("Sale i miejsca", "Sale konferencyjne, miejsca na gale i eventy dopasowane do formatu."),
                    ("Transport i logistyka", "Przyloty, wyloty, transfery i codzienne przejazdy uczestników."),
                    ("Produkcja eventów", "Technika i koordynacja dostawców sceny, światła i dźwięku."),
                ])),
        section("Organizacja konferencji w Turcji: która destynacja?",
                "<p>Stambuł – konferencje i spotkania w mieście. Antalya i Belek – resorty z dużymi salami: największe "
                "sale w resortach mieszczą 700–1600 osób, a Antalya EXPO Center ponad 2500. Kapadocja i Bodrum – "
                "mniejsze programy incentive i spotkania zarządów; w Kapadocji nie ma centrum kongresowego dla "
                "sesji plenarnych powyżej 100 osób.</p>",
                '<p class="cluster-links"><a href="/pl/dmc-antalya/">DMC Antalya</a><a href="/pl/dmc-kapadocja/">DMC Kapadocja</a>'
                '<a href="/pl/dmc-bodrum/">DMC Bodrum</a><a href="/destinations/istanbul/">Stambuł (EN)</a></p>'),
        section("Od briefu do realizacji",
                mp.steps([
                    ("Brief programu", "Terminy, destynacje, profil uczestników, wielkość grupy, budżet i potrzebne usługi."),
                    ("Weryfikacja na miejscu", "Sale, zakwaterowanie, transport, produkcja i program sprawdzone jako jeden plan."),
                    ("Oferta i koordynacja", "Zakres podsumowany dla agencji lub klienta i koordynowany aż do realizacji."),
                ])),
        section("Noclegi i transfery w liczbach",
                "<p>Liczbę nocy hotelowych liczymy z obłożenia i dat, nie z liczby uczestników: 100 osób w pokojach "
                "jednoosobowych przez trzy noce to 300 nocy pokojowych, w dwuosobowych 150 – przed pokojami dla "
                "prelegentów, obsługi i wcześniejszych przylotów.</p>",
                "<p>Transfery planujemy według fal przylotów: 120 osób przy 40 miejscach w pojeździe to co najmniej "
                'trzy pojazdy, jeśli wszyscy przylatują razem. Zob. <a href="/pl/transfer-lotnisko-antalya/">transfer z lotniska w Antalyi</a>.</p>'),
    ],
    faq=[
        ("Co oznacza MICE?",
         "MICE to spotkania (meetings), wyjazdy motywacyjne (incentives), konferencje (conferences) i targi "
         "(exhibitions) – planowane w jednym procesie."),
        ("Gdzie w Turcji najlepiej zorganizować konferencję?",
         "Stambuł dla konferencji w mieście, Antalya i Belek dla programów w resortach i większych grup, Kapadocja i "
         "Bodrum dla mniejszych spotkań i programów incentive."),
        ("Jak szybko otrzymamy ofertę?",
         "Odpowiadamy w ciągu 1 dnia roboczego, a szczegółową ofertę przesyłamy w ciągu 3–5 dni roboczych."),
    ],
))

PAGES.append(dict(
    path="/pl/wyjazdy-grupowe-turcja/", en="/group-travel-turkey/",
    title="Wyjazdy grupowe do Turcji | Hotele, transfery, przewodnicy",
    description="Wyjazdy grupowe do Turcji dla biur podróży i organizatorów: pule pokoi, transfery, autokary, "
                "przewodnicy i objazdy po Stambule, Antalyi, Kapadocji i Bodrum.",
    h1="Wyjazdy grupowe do Turcji: obsługa naziemna dla biur podróży i organizatorów",
    crumb="Wyjazdy grupowe", lead="PL Grupy", interest="Group Travel",
    lede="Wyjazd grupowy działa, gdy zakwaterowanie, transport, przewodnicy i codzienna logistyka są zgrane. "
         "Koordynujemy te usługi w Turcji dla biur podróży, touroperatorów i organizatorów grup – wyjazdy "
         "wypoczynkowe, edukacyjne i tematyczne.",
    sections=[
        section("Usługi dla grup",
                mp.cards([
                    ("Hotele i pule pokoi", "Miejsca w hotelach dopasowane do trasy, destynacji i wielkości grupy."),
                    ('<a href="/pl/transfer-lotnisko-antalya/">Transport i transfery</a>', "Autokary, transfery i przejazdy podczas wielodniowych objazdów."),
                    ("Obsługa naziemna", "Powitanie na lotnisku, obsługa przylotu i wylotu."),
                    ("Program i przewodnicy", "Zwiedzanie, harmonogram i lokalni przewodnicy."),
                ])),
        section("Destynacje dla grup",
                "<p>Stambuł – wielodniowe programy miejskie i kulturalne. Antalya i Belek – pobyt w resorcie z "
                "wycieczkami. <a href=\"/pl/dmc-kapadocja/\">Kapadocja</a> – wyjątkowy etap objazdu dla mniejszych grup. "
                "<a href=\"/pl/dmc-bodrum/\">Bodrum</a> – programy na wybrzeżu Morza Egejskiego.</p>"),
        section("Jak policzyć noce pokojowe dla grupy?",
                "<p>Liczymy według typu pokoju i dat. Przykład: 40 osób w 20 pokojach dwuosobowych przez cztery noce to "
                "80 nocy pokojowych. Jeśli dziesięć osób chce pokoje jednoosobowe, a pozostałe 30 dzieli 15 pokoi "
                "dwuosobowych, to 25 pokoi na noc, czyli 100 nocy pokojowych – o 25% więcej nocy, ale niekoniecznie "
                "o 25% wyższy koszt, bo ceny pokoi się różnią.</p>"),
    ],
    faq=[
        ("Czy organizujecie objazdy po kilku miastach Turcji?",
         "Tak. Zmiany hoteli, przejazdy między miastami, przewodników i wylot koordynujemy jako jeden plan podróży."),
        ("Czy współpracujecie z biurami podróży?",
         "Tak. Obsługujemy programy grupowe agencji i touroperatorów według ich briefu."),
        ("Ile nocy w jednym miejscu ma sens?",
         "Postój na dwie noce daje pełny dzień zwiedzania między przyjazdem a wyjazdem; przy jednej nocy czasu jest "
         "znacznie mniej."),
    ],
))

PAGES.append(dict(
    path="/pl/dmc-antalya/", en="/destinations/antalya/",
    title="DMC Antalya | Konferencje, incentive i eventy firmowe",
    description="DMC Antalya: hotele konferencyjne, konferencje, wyjazdy motywacyjne i eventy firmowe w Antalyi. "
                "Lotnisko 13 km od centrum, resorty dla 700–1600 gości.",
    h1="DMC Antalya: konferencje, wyjazdy motywacyjne i eventy firmowe w Antalyi",
    crumb="DMC Antalya", lead="PL DMC Antalya", interest="Antalya DMC",
    lede="Antalya to wiodąca turecka destynacja resortowa dla konferencji, wyjazdów motywacyjnych i eventów "
         "firmowych. Nasze biuro jest w Antalyi: zajmujemy się hotelami, miejscami eventowymi, transferami, "
         "produkcją i obsługą na miejscu dla agencji i firm.",
    sections=[
        section("Antalya w skrócie",
                table("Najważniejsze dane dla organizatorów", ["Temat", "Antalya"], [
                    ["Lotnisko", "Antalya (AYT), 13 km od centrum"],
                    ["Największa przestrzeń eventowa", "EXPO Center, ponad 2500 osób"],
                    ["Najlepszy termin", "marzec–czerwiec i wrzesień–listopad (18–28 °C)"],
                    ["Loty bezpośrednie (wybór)", "Warszawa, Londyn, Frankfurt, Amsterdam, Wiedeń, Dubaj"],
                    ["Budżet incentive", "€500–750 na osobę (4 noce, resort 5* all inclusive)"]])),
        section("Hotele konferencyjne i resorty w Antalyi",
                "<p>Pojemność największych sal (ustawienie teatralne) według naszych informacji o destynacji:</p>",
                table("Resorty z dużymi salami", ["Hotel", "Lokalizacja", "Do osób"], [
                    ["Titanic Mardan Palace", "Lara / Kundu", "1600"], ["Rixos Premium Belek", "Belek", "1200"],
                    ["Barut Lara", "Lara", "1000"], ["Cornelia Diamond", "Belek", "1000"],
                    ["Rixos Premium Antalya", "Antalya", "800"], ["Regnum Carya", "Belek", "800"],
                    ["Gloria Golf", "Belek", "700"]]),
                "<p>Faktyczna pojemność zależy od ustawienia, sceny i techniki – sprawdzamy ją dla Państwa terminu.</p>"),
        section("Organizacja eventów i konferencji w Antalyi",
                mp.cards([
                    ("Hotele i pule pokoi", "Resorty i hotele konferencyjne w Larze, Kundu, Beleku i w mieście."),
                    ('<a href="/pl/transfer-lotnisko-antalya/">Transfery z lotniska</a>', "Powitanie, transfery grupowe, shuttle i auta z kierowcą."),
                    ("Produkcja i AV", "Scena, światło, dźwięk, ściany LED i koordynacja techniczna."),
                    ("Stoiska targowe", "Zabudowa, pawilony, branding i druk."),
                    ("Personel eventowy", "Hostessy, rejestracja i tłumacze."),
                    ("Wsparcie last minute", "Szybkie rozwiązania, gdy na miejscu czegoś brakuje."),
                ]),
                '<p>Kwoty na osobę: <a href="/pl/koszty-eventow-antalya/">koszty eventów w Antalyi</a>.</p>'),
        section("Realizacje w Antalyi",
                "<ul><li>Jubileusz 100-lecia Anadolu Sigorta – Kremlin Palace, Antalya</li>"
                "<li>Konferencja dealerów i sprzedaży CW Enerji – Nirvana Cosmopolitan, Antalya</li>"
                "<li>VakıfBank Management Summit – Titanic Deluxe Golf Belek</li></ul>",
                "<p>%s</p>" % AGENCY),
    ],
    faq=[
        ("Kiedy najlepiej zorganizować event w Antalyi?",
         "Od marca do czerwca i od września do listopada, przy 18–28 °C. W tym okresie ceny i dostępność dla większych "
         "grup są zwykle lepsze niż w lipcu i sierpniu."),
        ("Ile osób pomieszczą hotele w Antalyi?",
         "Największe sale w resortach mieszczą 700–1600 osób, a EXPO Center ponad 2500. Dokładna pojemność zależy od "
         "ustawienia i produkcji."),
        ("Czy z Polski są bezpośrednie loty do Antalyi?",
         "Tak, lotnisko w Antalyi ma bezpośrednie połączenia m.in. z Warszawy. Do hoteli w mieście jedzie się 15–30 "
         "minut, do Beleku 30–45 minut."),
    ],
))

PAGES.append(dict(
    path="/pl/transfer-lotnisko-antalya/", en="/antalya-airport-transfers-group-transport/",
    title="Transfer z lotniska Antalya | Ceny za pojazd dla grup",
    description="Transfer z lotniska w Antalyi dla grup: limuzyna €70, van €90, minibus €160, autokar €320 za pojazd. "
                "Powitanie na lotnisku, shuttle i auta z kierowcą.",
    h1="Transfer z lotniska w Antalyi: transfery grupowe, shuttle i pojazdy z kierowcą",
    crumb="Transfer z lotniska Antalya", lead="PL Transfer Antalya", interest="Airport Transfers Antalya",
    lede="Organizujemy transfery z lotniska, transport grup i pojazdy z kierowcą w Antalyi dla konferencji, wyjazdów "
         "motywacyjnych, targów i ekip eventowych – od limuzyny VIP po autokar na 50 osób, rozliczane za pojazd, nie "
         "za osobę.",
    sections=[
        section("Przylot na lotnisko w Antalyi (AYT)",
                "<p>Lotnisko leży na wschód od miasta, blisko Lary, Kundu i pasa resortów w Beleku. Do hoteli w mieście "
                "jedzie się 15–30 minut, do resortów w Beleku 30–45 minut przy normalnym ruchu.</p>",
                "<ul><li>Przyloty konferencyjne i incentive skupiają się w jednym–dwóch dniach – wtedy lotnisko jest "
                "najbardziej zatłoczone.</li><li>Grupy na kilku lotach łatwiej obsłużyć z punktem powitania i pojazdami "
                "rozłożonymi w czasie.</li><li>Ekipy ze sprzętem potrzebują pojazdów według ładunku, nie liczby osób.</li>"
                "<li>Dni wylotu są równie skumulowane – transfer powrotny warto zarezerwować razem z przylotem.</li></ul>"),
        section("Transfer z lotniska Antalya: ceny za pojazd",
                table("Transfer z lotniska w Antalyi, ceny za pojazd (EUR)", ["Pojazd i pojemność", "Transfer w jedną stronę"], [
                    ["Limuzyna, do 3 osób", "€70"], ["Van, do 6 osób", "€90"],
                    ["Minibus, do 19 osób", "€160"], ["Midibus, do 27 osób", "€240"],
                    ["Autokar, do 50 osób*", "€320"]]),
                "<p><strong>W cenie:</strong> przejazd w jedną stronę, jeden punkt docelowy, do 35 km; powitanie i do 60 "
                "minut oczekiwania po lądowaniu. Dodatkowa godzina oczekiwania dla limuzyny lub vana: €20. *Ostateczną "
                "pojemność potwierdzamy po bagażu i ewentualnym miejscu dla pilota.</p>",
                PRICE_NOTE),
        section("Shuttle dzienny i pojazd z kierowcą",
                table("Shuttle i pojazd na cały dzień w Antalyi (EUR)", ["Pojazd i pojemność", "Shuttle dzienny (tam i z powrotem)", "Pojazd z kierowcą na cały dzień"], [
                    ["Minibus, do 19 osób", "€260", "€380"], ["Midibus, do 27 osób", "€330", "€480"],
                    ["Autokar, do 50 osób*", "€450", "€650"]]),
                "<p><strong>Shuttle dzienny:</strong> jeden przejazd tam i jeden z powrotem, łącznie 100 km i 4 godziny "
                "pracy. <strong>Pojazd na cały dzień:</strong> 10 godzin pracy i 150 km, pojazd jest do wyłącznej "
                "dyspozycji programu.</p>",
                PRICE_NOTE,
                '<p class="section-more">Wszystkie ceny (po angielsku): <a href="/antalya-transfer-prices/">Antalya Transfer Prices</a>.</p>'),
        section("Powitanie na lotnisku i przyloty grup",
                mp.steps([
                    ("Lista lotów", "Numery lotów, godziny przylotów, liczba osób i bagaż na każdy lot."),
                    ("Plan przylotów", "Punkt spotkania, obsługa na miejscu i pojazdy rozłożone w czasie."),
                    ("Powitanie", "Imienne powitanie w hali przylotów, pomoc z bagażem, poczekalnia dla wcześniej przybyłych."),
                    ("Opóźnienia na bieżąco", "Monitorowanie lotów, aby żaden pojazd nie odjechał przed czasem."),
                ])),
    ],
    faq=[
        ("Ile kosztuje transfer z lotniska w Antalyi?",
         "Orientacyjnie za pojazd w jedną stronę: limuzyna do 3 osób €70, van do 6 osób €90, minibus do 19 osób €160, "
         "midibus do 27 osób €240, autokar do 50 osób €320. W cenie do 35 km, powitanie i do 60 minut oczekiwania."),
        ("Jak daleko jest z lotniska do hoteli?",
         "Hotele w mieście są 15–30 minut od terminalu, resorty w Beleku 30–45 minut przy normalnym ruchu."),
        ("Czy zapewniacie pojazdy na całą konferencję lub wyjazd motywacyjny?",
         "Tak – limuzyny, vany, minibusy i autokary z kierowcą, jako transfer lub do dyspozycji na cały dzień."),
    ],
))

PAGES.append(dict(
    path="/pl/koszty-eventow-antalya/", en="/event-costs/antalya/",
    title="Koszty eventu firmowego w Antalyi | Budżet na osobę",
    description="Ile kosztuje event firmowy w Antalyi? Konferencja 3 noce €400–600, wyjazd motywacyjny 4 noce €500–750 "
                "na osobę. Przykładowe budżety dla 60, 100 i 200 osób.",
    h1="Koszty eventów w Antalyi: ile kosztuje event firmowy na osobę?",
    crumb="Koszty eventów Antalya", lead="PL Koszty Antalya", interest="Event Costs Antalya",
    cta="Omów budżet",
    lede="Orientacyjne kwoty na osobę dla konferencji, wyjazdów motywacyjnych i eventów firmowych w Antalyi, na "
         "podstawie danych z naszych projektów. Większość resortów rozlicza się w systemie all inclusive, więc budżet "
         "łatwo zaplanować, gdy znana jest kategoria hotelu, wielkość grupy i poziom programu.",
    sections=[
        section("Koszty eventu w Antalyi na osobę",
                table("Budżet na osobę (EUR)", ["Program", "Wielkość grupy", "Noce", "Na osobę"], [
                    ["Konferencja firmowa, 5* all inclusive", "50–150", "3", "€400–600"],
                    ["Konferencja firmowa, 4* all inclusive", "50–150", "3", "€300–450"],
                    ["Wyjazd motywacyjny, 5* all inclusive", "50–150", "4", "€500–750"],
                    ["Wyjazd motywacyjny z galą", "50–150", "4", "€600–900"],
                    ["Konferencja dealerów / partnerów, 5*", "100–300", "3", "€350–550"],
                    ["Event firmowy z programem, 5*", "50–100", "5", "€700–1100"]]),
                "<p>Ceny kompletne na osobę: hotel, sala, pełne wyżywienie (lub odpowiednik), transfery z lotniska, "
                "atrakcje programu i wynagrodzenie DMC. Bez przelotów.</p>",
                COST_NOTE),
        section("Przykładowe budżety",
                table("Scenariusze", ["Scenariusz", "Noce", "Orientacyjny budżet łącznie"], [
                    ["Event firmowy, 60 osób", "5", "€60 000–80 000"],
                    ["Wyjazd motywacyjny, 100 osób", "4", "€140 000–190 000"],
                    ["Konferencja, 200 osób", "3", "€220 000–300 000"]])),
        section("Co wpływa na koszty w Antalyi",
                "<p>Największy wpływ ma kategoria hotelu i sezon, potem wielkość grupy, poziom programu i długość "
                "pobytu. Pełnia lata (lipiec–sierpień) i tureckie święta oznaczają dopłatę; sezon przejściowy daje "
                'zwykle lepsze ceny i dostępność. Ceny transferów: <a href="/pl/transfer-lotnisko-antalya/">transfer z lotniska w Antalyi</a>.</p>',
                '<p class="price-note">Wszystkie kwoty są orientacyjne. Faktyczny koszt zależy od terminu, hotelu, '
                "wielkości grupy i potwierdzonego zakresu.</p>"),
    ],
    faq=[
        ("Ile kosztuje event firmowy w Antalyi na osobę?",
         "Konferencja na 3 noce w resorcie 5* all inclusive to ok. €400–600 na osobę (€300–450 w hotelu 4*); wyjazd "
         "motywacyjny na 4 noce ok. €500–750, z galą €600–900. Bez przelotów, grupy 50–150 osób, sezon przejściowy."),
        ("Ile kosztuje wyjazd motywacyjny dla 100 osób do Antalyi?",
         "Ok. €140 000–190 000 za 4 noce w resorcie all inclusive, w przykładowym scenariuszu na tej stronie."),
        ("Kiedy event w Antalyi jest najtańszy?",
         "W sezonie przejściowym: kwiecień–czerwiec i wrzesień–listopad. W lipcu i sierpniu obowiązuje dopłata 15–25%."),
    ],
))

PAGES.append(dict(
    path="/pl/dmc-kapadocja/", en="/destinations/cappadocia/",
    title="DMC Kapadocja | Balony, incentive i wyjazdy firmowe",
    description="Wyjazd firmowy do Kapadocji: lot balonem, hotele w jaskiniach, kolacje w dolinach. Grupy 15–100 osób, "
                "3 noce od €800 na osobę. Lokalny DMC.",
    h1="DMC Kapadocja: lot balonem, hotele w jaskiniach i wyjazdy firmowe",
    crumb="DMC Kapadocja", lead="PL DMC Kapadocja", interest="Cappadocia DMC",
    lede="Kapadocja pasuje do małych i średnich grup (15–150 osób), które szukają wyjątkowych przeżyć: lot balonem o "
         "świcie, nocleg w hotelu w jaskini, trekking w dolinach i prywatne kolacje. Znajomość realnych ograniczeń "
         "destynacji pomaga uniknąć rozczarowań.",
    sections=[
        section("Co działa w Kapadocji, a co nie",
                table("Program w Kapadocji", ["Element", "Sprawdza się", "Nie sprawdza się"], [
                    ["Wielkość grupy", "15–100 osób, do 150 w kilku hotelach", "Grupy 200+ – hotele w jaskiniach są butikowe"],
                    ["Spotkania", "Sesje zarządu dla 10–30 osób w salach hotelowych", "Sesje plenarne 100+ – brak centrum kongresowego"],
                    ["Lot balonem", "Grupy 15–96 osób, rezerwacja z wyprzedzeniem", "Rezerwacje w ostatniej chwili w szczycie sezonu"],
                    ["Transport", "Minibusy i małe autokary", "Autokary 50+ na wąskich drogach starego Göreme"]])),
        section("Kapadocja w skrócie",
                table("Najważniejsze dane", ["Temat", "Szczegóły"], [
                    ["Lotnisko", "Nevşehir Kapadokya (NAV), 45–60 min do Göreme / Ürgüp"],
                    ["Lotnisko alternatywne", "Kayseri (ASR), 75–90 min do Göreme"],
                    ["Hotele w jaskiniach", "zwykle 20–40 pokoi; do ok. 80 osób w jednym obiekcie"],
                    ["Najlepszy sezon", "kwiecień–czerwiec i wrzesień–październik"],
                    ["Lot balonem", "zbiórka 4:30–5:00, lot 30–60 min o wschodzie słońca"],
                    ["Odwołania lotów balonem", "30–40% (paź–kwi), 15–25% (maj–wrz) – zawsze planujemy poranek rezerwowy"]])),
        section("Budżet wyjazdu firmowego do Kapadocji",
                "<p>Orientacyjny budżet za 3 noce w hotelu w jaskini z lotem balonem i prywatną kolacją w dolinie: "
                "€800–1200 na osobę dla grup 15–100 osób, w terminach kwiecień–czerwiec i wrzesień–październik. "
                "Sam lot balonem: €180–250 na osobę.</p>"),
        section("Co organizujemy w Kapadocji",
                "<ul><li>Hotele w jaskiniach i obiekty butikowe w Göreme, Ürgüp i Uçhisar</li>"
                "<li>Transfery z NAV i ASR oraz minibusy na wycieczki</li>"
                "<li>Rezerwacja balonów dla grupy z planem na złą pogodę</li>"
                "<li>Kolacje w restauracjach w jaskiniach (40–100 osób) i kolacje w dolinach o zachodzie słońca</li>"
                "<li>Oświetlenie, dźwięk i dekoracje na kolacje i kameralne sesje</li></ul>"),
    ],
    faq=[
        ("Które lotnisko wybrać do Kapadocji?",
         "Nevşehir Kapadokya (NAV) jest 45–60 minut od Göreme i Ürgüp. Kayseri (ASR) jest 75–90 minut od Göreme i ma "
         "więcej regularnych połączeń przez cały rok."),
        ("Jaka jest maksymalna wielkość grupy?",
         "Hotele w jaskiniach mają zwykle 20–40 pokoi, więc jeden obiekt przyjmie ok. 80 osób. Do ok. 150 osób dzielimy "
         "grupę między kilka hoteli."),
        ("Czy lot balonem jest pewny?",
         "Nie zawsze – zależy od pogody. Od października do kwietnia odwołuje się 30–40% lotów, od maja do września "
         "15–25%. Dlatego zawsze planujemy poranek rezerwowy."),
    ],
))

PAGES.append(dict(
    path="/pl/dmc-bodrum/", en="/destinations/bodrum/",
    title="DMC Bodrum | Incentive, rejsy guletami i spotkania zarządów",
    description="Wyjazdy motywacyjne i eventy firmowe w Bodrum: hotele butikowe, rejsy guletami po Morzu Egejskim, "
                "gale. Grupy 15–80 osób, 4 noce od €700 na osobę.",
    h1="DMC Bodrum: wyjazdy motywacyjne, rejsy guletami i spotkania zarządów",
    crumb="DMC Bodrum", lead="PL DMC Bodrum", interest="Bodrum DMC",
    lede="W Bodrum organizujemy wyjazdy motywacyjne, eventy firmowe premium i spotkania zarządów. Bodrum najlepiej "
         "sprawdza się dla grup 15–80 osób: prywatne rejsy guletami po Morzu Egejskim, hotele butikowe i kultura. "
         "Najlepszy stosunek ceny do jakości dają maj–czerwiec i październik.",
    sections=[
        section("Sezony w Bodrum",
                table("Kiedy jechać do Bodrum", ["Sezon", "Miesiące", "Temperatura", "Ceny hoteli"], [
                    ["Sezon przejściowy (najlepszy dla MICE)", "maj–czerwiec, październik", "22–28 °C", "20–35% poniżej szczytu"],
                    ["Szczyt wakacyjny", "lipiec–sierpień", "32–38 °C", "najwyższe w roku"],
                    ["Późny sezon", "wrzesień", "28–32 °C", "10–20% poniżej szczytu"],
                    ["Przed sezonem", "kwiecień", "17–22 °C", "25–40% poniżej szczytu"]])),
        section("Bodrum w skrócie",
                table("Najważniejsze dane", ["Temat", "Szczegóły"], [
                    ["Lotnisko", "Milas-Bodrum (BJV), 30–45 min do Bodrum i mariny Yalıkavak"],
                    ["Typowa grupa", "15–80 osób; do 120 w kilku obiektach"],
                    ["Gulety", "8–12 osób (standard), 20–40 osób (duży gulet), flotylla do 80 osób"],
                    ["Budżet incentive", "€700–1200 na osobę (4 noce: hotel butikowy, dzień na gulecie, gala)"]])),
        section("Organizacja eventów firmowych w Bodrum",
                "<p>Bodrum pasuje do spotkań zarządów, hospitality i grup incentive do 80 osób (do ok. 120 w kilku "
                "obiektach). Największy resort na półwyspie, D-Maris Bay, ma ok. 350 pokoi. Konferencje plenarne "
                "większej skali lepiej zorganizować w Antalyi lub Stambule, a Bodrum dodać jako program incentive "
                "po konferencji.</p>",
                "<ul><li>Hotele butikowe, resorty i prywatne wille na całym półwyspie</li>"
                "<li>Rejsy guletami i flotylle po Morzu Egejskim (maj–październik)</li>"
                "<li>Transfery z lotniska BJV i transport VIP</li>"
                "<li>Gale na tarasach, w zamku w Bodrum i kolacje w tradycyjnych meyhane</li></ul>"),
    ],
    faq=[
        ("Kiedy najlepiej zorganizować wyjazd firmowy do Bodrum?",
         "Maj–czerwiec i październik: 22–28 °C, wszystkie hotele i gulety działają, a ceny są o 20–35% niższe niż w "
         "lipcu i sierpniu."),
        ("Jaka wielkość grupy pasuje do Bodrum?",
         "Najlepiej 15–80 osób. 80–120 osób dzielimy na dwa obiekty. Powyżej 120 osób lepiej sprawdzą się Antalya lub "
         "Belek."),
        ("Ile kosztuje wyjazd motywacyjny do Bodrum?",
         "Orientacyjnie €700–1200 na osobę za 4 noce w sezonie przejściowym, z hotelem butikowym, dniem na gulecie i "
         "kolacją galową."),
    ],
))

PAGES.append(dict(
    path="/pl/white-label-dmc-turcja/", en="/white-label-dmc-turkey/",
    title="White-label DMC Turcja | Lokalny partner dla agencji",
    description="White-label DMC w Turcji: Państwo zachowują klienta, my realizujemy na miejscu. Hotele, transfery, "
                "MICE, produkcja i personel dla agencji od 2006 roku.",
    h1="White-label DMC w Turcji dla biur podróży i agencji eventowych",
    crumb="White-label DMC", lead="PL White Label", interest="White-Label DMC",
    cta="Wyślij brief projektu",
    lede="Państwo zachowują klienta. My realizujemy Turcję. Zarządzanie destynacją, MICE, wyjazdy grupowe, produkcja "
         "eventów, zakwaterowanie, transport, koordynacja dostawców i obsługa na miejscu dla agencji – od 2006 roku.",
    sections=[
        section("Na czym polega współpraca white-label?",
                "<p>Agencja prowadzi relację z klientem. DMC Turkey Partner jest lokalnym partnerem realizacyjnym w "
                "Turcji i koordynuje usługi, dostawców i realizację na miejscu. Komunikacja z klientem odbywa się "
                "według zasad uzgodnionych z Państwa agencją.</p>",
                "<p>Dla biur podróży, agencji MICE i eventowych, organizatorów incentive, touroperatorów i firm "
                "obsługujących podróże służbowe bez własnego biura w Turcji.</p>"),
        section("Co realizujemy pod Państwa marką",
                table("Elementy realizacji w modelu agencyjnym", ["Element", "Jak to działa"], [
                    ["Oferty i kalkulacje", "Koszty naziemne w formacie, który agencja przenosi do własnej oferty."],
                    ["Komunikacja", "E-maile, rozmowy i informacje od dostawców według Państwa modelu komunikacji."],
                    ["Dokumenty operacyjne", "Rooming listy, plany transferów i harmonogramy według Państwa wzoru."],
                    ["Fakturowanie", "Rozliczamy się wyłącznie z agencją, nigdy z klientem końcowym."]])),
        section("Jak działa partnerstwo",
                mp.steps([
                    ("Brief", "Destynacja, termin, wielkość grupy, rodzaj projektu i oczekiwania klienta."),
                    ("Weryfikacja na miejscu", "Hotele, transport, miejsca, dostawcy i produkcja."),
                    ("Oferta", "Lokalny zakres w uporządkowanej ofercie."),
                    ("Agencja prowadzi klienta", "Relacja handlowa zostaje po Państwa stronie."),
                    ("Realizacja w Turcji", "Dostawcy, logistyka, produkcja, personel i obsługa na miejscu."),
                ])),
    ],
    faq=[
        ("Czym jest white-label DMC?",
         "To firma zarządzająca destynacją, która realizuje lokalną część projektu w modelu agencyjnym: hotele, "
         "transport, miejsca, produkcję, personel i logistykę – a agencja zachowuje relację z klientem i pełną kontrolę "
         "handlową."),
        ("Czy nasza agencja zachowa relację z klientem?",
         "Tak. Agencja zachowuje klienta i markę, my dostarczamy realizację na miejscu i rozliczamy się tylko z agencją."),
        ("Jak zacząć współpracę?",
         "Wystarczy wysłać brief z destynacją, terminem, wielkością grupy, rodzajem programu i usługami. Odpowiadamy w "
         "ciągu jednego dnia roboczego."),
    ],
))

LABEL.update({p["path"]: p["crumb"] for p in PAGES})


# --- write -----------------------------------------------------------------------

def existing_news(path):
    """Keep the news-hub block that tools/insights_build.py writes into the hub."""
    f = os.path.join(ROOT, path.strip("/"), "index.html")
    if not os.path.exists(f):
        return None
    with open(f, encoding="utf-8") as handle:
        text = handle.read()
    m = re.search(re.escape(NEWS_B) + r".*?" + re.escape(NEWS_E), text, re.S)
    return m.group(0) if m else None


def main():
    header, footer = chrome()
    identity = site_seo.identity_block()
    for p in PAGES:
        html = render(p, header, footer)
        if p["path"] == HUB:
            kept = existing_news(HUB)
            if kept:  # same place tools/insights_build.py puts it: before the FAQ
                anchor = html.index(FAQ_ANCHOR)
                html = html[:anchor] + "    " + kept + "\n" + html[anchor:]
        path = os.path.join(ROOT, p["path"].strip("/"), "index.html")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(html + "\n")
        site_seo.patch(path, identity)
        print("wrote %s" % p["path"])
    hc.run()


if __name__ == "__main__":
    main()
