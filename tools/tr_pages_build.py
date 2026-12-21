#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the Turkish (tr) pages under /tr/.

Usage: python3 tools/tr_pages_build.py   (then: python3 tools/sitemaps.py)

Why Turkish: Turkish companies and agencies are a large part of our own client
list (Anadolu Sigorta, VakıfBank, Türk Telekom, TEMSA, CW Enerji), but the site
had no Turkish pages; visitors from Türkiye find us with English queries (GSC,
Sep–Dec 2026). Turkish search demand (Semrush, database "tr", December 2026):
istanbul kongre merkezi 9,900/month, antalya transfer 6,600, kapadokya balon
turu 4,400, antalya havalimanı transfer 3,600, bodrum tekne turu 2,900, mice
1,600, incentive 1,600, led ekran kiralama 720, organizasyon firması 480,
lansman organizasyonu 260, event organizasyon 260, sahne kiralama 260,
kurumsal etkinlik 210, kurumsal organizasyon 210, antalya organizasyon
firmaları 210, antalya kongre 210, etkinlik organizasyonu 140.

Pages (English peer in brackets; hreflang from tools/hreflang_clusters.py):
  /tr/dmc-turkiye/                         hub          (/dmc-turkey/)
  /tr/kurumsal-etkinlik-organizasyonu/     corporate    (/corporate-events-turkey/)
  /tr/kongre-ve-toplanti-organizasyonu/    MICE         (/mice-turkey/)
  /tr/incentive-odul-gezisi/               incentives   (/incentive-travel-turkey/)
  /tr/etkinlik-produksiyonu/               production   (/services/event-production/)
  /tr/antalya-organizasyon-firmasi/        Antalya      (/destinations/antalya/)
  /tr/antalya-havalimani-transfer/         transfers    (/antalya-airport-transfers-group-transport/)
  /tr/antalya-etkinlik-maliyetleri/        event costs  (/event-costs/antalya/)
  /tr/istanbul-kongre-organizasyonu/       Istanbul     (/destinations/istanbul/)
  /tr/kapadokya-kurumsal-gezi/             Cappadocia   (/destinations/cappadocia/)
  /tr/bodrum-kurumsal-etkinlik/            Bodrum       (/destinations/bodrum/)

The header and footer are the site's English chrome (tools/cop31_render.py)
with visible labels translated and menu links pointed at Turkish pages. Only
facts already published on the English pages are used: no new prices,
capacities or promises. Idempotent.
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

UPDATED_ISO = "2026-12-15"
HUB = "/tr/dmc-turkiye/"
NEWS_B, NEWS_E = "<!-- news-hub-tr:begin -->", "<!-- news-hub-tr:end -->"
FAQ_ANCHOR = '    <section class="page-section">\n      <h2>Sık Sorulan Sorular</h2>'

# English page -> Turkish page (menu and footer links)
PEERS = {c["en"]: c["tr"] for c in hc.CLUSTERS if "tr" in c}

CHROME_TR = {
    "Skip to main content": "İçeriğe geç", "Menu": "Menü", "Solutions": "Çözümler",
    "DMC Turkey": "DMC Türkiye", "White-Label DMC": "White-Label DMC", "MICE Turkey": "MICE ve Kongre",
    "Incentive Travel": "Incentive Gezileri", "Corporate Events": "Kurumsal Etkinlikler", "Group Travel": "Grup Seyahatleri",
    "Services": "Hizmetler", "Services Overview": "Hizmetlere Genel Bakış", "Hotel Sourcing": "Otel Tedariki",
    "Transportation & Logistics": "Ulaşım ve Lojistik", "Venue Sourcing": "Mekân Tedariki",
    "Event Production": "Etkinlik Prodüksiyonu", "Incentive Programs": "Incentive Programları",
    "Meetings & Conferences": "Toplantı ve Kongreler", "Ground Handling": "Karşılama ve Operasyon",
    "Destinations": "Destinasyonlar", "Destinations Overview": "Destinasyonlara Genel Bakış", "Istanbul": "İstanbul",
    "Cappadocia": "Kapadokya", "Antalya DMC": "Antalya DMC", "Event Production & AV": "Etkinlik Prodüksiyonu ve AV",
    "Exhibition Stands": "Fuar Standları", "Event Staff": "Etkinlik Personeli",
    "Airport Transfers & Transport": "Havalimanı Transferi ve Ulaşım", "Transfer Prices": "Transfer Fiyatları",
    "Last-Minute Support": "Son Dakika Destek", "Company": "Şirket", "About": "Hakkımızda",
    "Agency Partners": "Acente İş Ortakları", "Selected Works": "Referanslar", "Industries": "Sektörler", "Why Turkey": "Neden Türkiye",
    "Guides": "Rehberler", "Insights": "Analizler", "MICE Calendar": "MICE Takvimi", "Contact": "İletişim",
    "Book a Partner Call": "Görüşme Planlayın", "Request a Proposal": "Teklif İsteyin",
    "Local DMC, MICE and white-label event execution across Turkey.":
        "Türkiye genelinde yerel DMC, MICE ve white-label etkinlik operasyonu.",
    "Solutions & Services": "Çözümler ve Hizmetler", "All Services": "Tüm Hizmetler",
    "All Destinations": "Tüm Destinasyonlar", "Planning Guides": "Planlama Rehberleri",
    "MICE in Turkey Guide": "Türkiye MICE Rehberi", "Event Cost Guide": "Etkinlik Maliyetleri",
    "Off-Season Events": "Sezon Dışı Etkinlikler", "Corporate Retreats": "Kurumsal Kamplar", "Group Hotel Offers": "Grup Otel Teklifleri",
    "MICE Events Calendar": "MICE Fuar Takvimi", "Event Costs": "Etkinlik Maliyetleri",
    "Guides & Insights": "Rehberler ve Analizler", "Antalya Event Services": "Antalya Etkinlik Hizmetleri",
    "DMC Turkey Partner is operated by": "DMC Turkey Partner'ın işletmecisi:",
    "TÜRSAB Agency No:": "TÜRSAB Belge No:", "Published TÜRSAB record": "TÜRSAB kaydı",
    "DmcTurkeyPartner.com. All rights reserved.": "DmcTurkeyPartner.com. Tüm hakları saklıdır.",
    "Privacy": "Gizlilik", "Cookies": "Çerezler", "Cookie Settings": "Çerez Ayarları", "Terms": "Kullanım Koşulları",
}
ARIA_TR = {"DMC Turkey Partner — home": "DMC Turkey Partner — ana sayfa", "Primary": "Ana menü",
           "Registered agency and contact details": "Kayıtlı acente ve iletişim bilgileri"}


def localise(fragment):
    fragment = site_header_cta.sync(fragment, False)  # UK Fam Trip campaign: not for Türkiye
    fragment = business_travel_build.strip_nav(fragment)  # English-only menu items
    for en, tr in PEERS.items():
        fragment = fragment.replace('href="%s"' % en, 'href="%s"' % tr)

    def text_node(match):
        raw = match.group(1)
        key = htmllib.unescape(raw.strip())
        if key in CHROME_TR:
            return ">" + raw.replace(raw.strip(), htmllib.escape(CHROME_TR[key], quote=False)) + "<"
        return match.group(0)

    fragment = re.sub(r">([^<>]+)<", text_node, fragment)
    for english, turkish in ARIA_TR.items():
        fragment = fragment.replace('"%s"' % english, '"%s"' % turkish)
    return fragment


def chrome():
    return localise(HEADER), localise(FOOTER)


# --- page parts ------------------------------------------------------------------

def section(h2, *inner):
    return "\n".join(['    <section class="page-section">', "      <h2>%s</h2>" % h2]
                     + ["      " + i for i in inner] + ["    </section>"])


FORM = dict(
    anchor="teklif", honeypot="Şirket web sitesi (lütfen boş bırakın)",
    h2="Teklif İsteyin",
    lede="Destinasyonu, kişi sayısını ve tarihleri paylaşın. 1 iş günü içinde dönüş yapıyoruz.",
    name_l="Adınız Soyadınız", company_l="Şirket", email_l="Kurumsal e-posta", dest_l="Destinasyon",
    dest_ph="Destinasyon seçin", group_l="Yaklaşık kişi sayısı", group_ph="Kişi sayısı seçin",
    type_l="Proje türü", type_ph="Proje türü seçin", dates_l="Seyahat / etkinlik tarihleri", start="Başlangıç tarihi",
    end="Bitiş tarihi", unconf="Tarihler henüz kesin değil", brief_l="Kısa proje açıklaması", optional="isteğe bağlı",
    brief_ph="Antalya'da yaklaşık 120 kişilik 3 günlük bayi toplantısı ...",
    privacy='İletişim bilgilerinizi talebinizi yanıtlamak için, <a href="/privacy-policy/">gizlilik politikamızda</a> (İngilizce) açıklandığı şekilde kullanırız. Teklif bir rezervasyon değildir. Lütfen pasaport, kart veya hassas kişisel veri göndermeyin.',
    submit="Talebi Gönder", ok_h="Teşekkürler, talebinizi aldık.",
    ok_p="1 iş günü içinde dönüş yapıyor, ayrıntılı teklifi 3–5 iş günü içinde gönderiyoruz.",
    s0="20 kişiden az", s_nc="Henüz belli değil", cappadocia="Kapadokya", multi="Birden fazla destinasyon", nd="Henüz karar verilmedi",
    t_conf="Toplantı / kongre", t_inc="Incentive gezisi", t_corp="Kurumsal etkinlik", t_grp="Grup seyahati",
    t_wl="White-label DMC desteği", t_oth="Diğer",
    hidden_extra='<input type="hidden" name="locale" value="tr">',
    i18n={
        "sending": "Gönderiliyor…",
        "sent": "Talep gönderildi",
        "error": "Talebiniz gönderilemedi. Girdiğiniz bilgiler duruyor: lütfen tekrar deneyin veya hello@dmcturkeypartner.com adresine yazın.",
        "datesRequired": "Lütfen seyahat veya etkinlik tarihlerini girin ya da „Tarihler henüz kesin değil“ seçeneğini işaretleyin.",
        "dateOrder": "Bitiş tarihi başlangıç tarihinden önce olamaz.",
        "modalClose": "Kapat",
        "modalTitle": "Teşekkürler!",
        "modalSub": "Talebinizi aldık.",
        "modalDesc": "1 iş günü içinde dönüş yapıyor, ayrıntılı teklifi 3–5 iş günü içinde gönderiyoruz.",
        "modalFasterTitle": "Daha hızlı yanıt mı istiyorsunuz?",
        "modalFasterText": "Acil talepler için ekibimize doğrudan WhatsApp üzerinden de ulaşabilirsiniz.",
        "modalWhatsapp": "WhatsApp'tan devam et",
        "modalBack": "Siteye dön",
        "modalNote": "Talebiniz zaten gönderildi, tekrar göndermenize gerek yok.",
        "whatsappMessage": "Merhaba DMC Turkey Partner, web siteniz üzerinden bir etkinlik talebi gönderdim. Detayları ekibinizle görüşmek istiyorum.",
        "fieldRequired": "Lütfen bu alanı doldurun.",
        "emailInvalid": "Lütfen geçerli bir e-posta adresi girin.",
    },
    expect="<li>1 iş günü içinde dönüş</li><li>3–5 iş gününde ayrıntılı teklif</li><li>Onaydan sonra sabit proje sorumlusu</li>",
)

AGENCY = ("DMC Turkey Partner, Antalya Muratpaşa'da ofisi bulunan ve TÜRSAB'a 12434 belge numarasıyla kayıtlı "
          "ANTALYA GOLF MCD TRAVEL (PMR Turizm İnşaat Ticaret Ltd. Şti.) tarafından işletilmektedir.")
COST_NOTE = ('<p class="price-note">Kişi başı tahmini tutarlar; uçuş hariç, 50–150 kişilik gruplar için ara sezon '
             "(Nisan–Haziran, Eylül–Kasım) baz alınmıştır. Yüksek sezonda (Temmuz–Ağustos) %15–25 fark uygulanır.</p>")
PRICE_NOTE = ('<p class="price-note">Araç başı tahmini fiyatlar (EUR), varsa vergiler hariç. Kesin fiyat onaylanan '
              "güzergâh, tarih, bagaj ve araç müsaitliğine göre belirlenir.</p>")


def form(p):
    slug = p["path"].strip("/").split("/")[-1]
    L = dict(FORM, name="tr-%s-brief" % slug)
    return mp.form_html(L, "tr-" + slug[:12])


LABEL = {}  # filled after PAGES


def more_links(path, en):
    links = "".join('<a href="%s">%s</a>' % (u, t) for u, t in LABEL.items() if u != path)
    out = ('    <section class="page-section">\n      <h2>Türkçe diğer sayfalar</h2>\n'
           '      <p class="cluster-links">%s</p>\n' % links)
    if en:
        out += ('      <p class="section-more">Bu sayfanın İngilizcesi: <a href="%s" hreflang="en" lang="en">English version</a>.</p>\n' % en)
    return out + "    </section>"


def render(p, header, footer):
    crumbs = [("Ana Sayfa", "/"), ("DMC Türkiye", HUB)] + ([] if p["path"] == HUB else [(p["crumb"], p["path"])])
    blocks = mp.schema("tr", p["h1"], p["path"], p["description"], crumbs, p["faq"])
    blocks = blocks.replace('"dateModified":"%s"' % mp.UPDATED_ISO, '"dateModified":"%s"' % UPDATED_ISO)
    head = mp.head("tr", p["title"], p["description"], p["path"], p["lead"], p["interest"], blocks,
                   hc.block(p["path"]).rstrip("\n"))
    head = head.replace('  <meta property="og:site_name" content="DMC Turkey Partner">',
                        '  <meta property="og:site_name" content="DMC Turkey Partner">\n  <meta property="og:locale" content="tr_TR">')
    hero = "\n".join([
        mp.crumbs_html(crumbs),
        '    <section class="page-section" data-cta-location="hero">',
        "      <h1>%s</h1>" % p["h1"],
        '      <p class="reviewed-note">Güncelleme: <time datetime="2026-12">Aralık 2026</time></p>',
        '      <p class="page-section__lede">%s</p>' % p["lede"],
        '      <div class="hero-actions"><a class="btn btn--primary" href="#teklif">%s</a></div>' % p.get("cta", "Teklif İsteyin"),
        "    </section>",
    ])
    parts = [hero] + p["sections"]
    parts += [mp.faq_html("Sık Sorulan Sorular", p["faq"]), form(p), more_links(p["path"], p.get("en"))]
    footer = footer.replace('<a href="%s" hreflang="tr" lang="tr">Türkçe</a>' % HUB,
                            '<a href="%s" hreflang="en" lang="en">English</a>' % (p.get("en") or "/"))
    return head + "\n" + header + '<main id="main-content">\n' + "\n".join(parts) + "\n  </main>" + footer


# --- pages -----------------------------------------------------------------------

PAGES = []

PAGES.append(dict(
    path=HUB, en="/dmc-turkey/",
    title="DMC Türkiye | Kurumsal Etkinlik, Kongre ve Incentive",
    description="2006'dan beri Türkiye'de DMC: kurumsal etkinlik, kongre, incentive ve grup organizasyonu. Antalya, "
                "İstanbul, Kapadokya ve Bodrum'da yerel operasyon.",
    h1="DMC Türkiye: Kurumsal Etkinlik, Kongre ve Incentive Organizasyonu",
    crumb="DMC Türkiye", lead="TR Landing", interest="DMC Türkiye",
    lede="DMC Turkey Partner, merkezi Antalya'da bulunan ve 2006'dan beri Türkiye'de çalışan bir destinasyon yönetim "
         "şirketidir (DMC). Şirketler, etkinlik ajansları ve incentive firmaları için Antalya, Belek, İstanbul, "
         "Kapadokya ve Bodrum'da kongre, bayi toplantısı, lansman, incentive gezisi ve kurumsal etkinlik organize "
         "ediyoruz: otel ve mekândan transfer ve prodüksiyona, sahadaki operasyona kadar.",
    sections=[
        section("Türkiye'de DMC olarak neler yapıyoruz",
                mp.cards([
                    ("Otel ve konaklama", "Grup konaklaması, oda blokları, kongre otelleri ve resortlar."),
                    ('<a href="/tr/antalya-havalimani-transfer/">Transfer ve ulaşım</a>', "Havalimanı transferi, otobüs, şoförlü araç ve VIP ulaşım."),
                    ("Mekân tedariki", "Toplantı salonları, gala yemeği mekânları ve özel lokasyonlar."),
                    ('<a href="/tr/kongre-ve-toplanti-organizasyonu/">MICE ve kongre</a>', "Toplantı, kongre, incentive ve kurumsal etkinlikler."),
                    ('<a href="/tr/etkinlik-produksiyonu/">Etkinlik prodüksiyonu</a>', "Sahne, ışık, ses, LED ekran ve teknik koordinasyon."),
                    ("Personel ve kayıt", "Hostes, katılımcı kaydı ve tercümanlar."),
                ])),
        section("Destinasyonlarımız",
                mp.cards([
                    ('<a href="/tr/antalya-organizasyon-firmasi/">Antalya</a>', "Büyük gruplar, kongreler, incentive ve her şey dahil resortlar."),
                    ('<a href="/destinations/belek/">Belek</a>', "Kongre resortları ve golf; Antalya Havalimanı'na 30–45 dakika."),
                    ('<a href="/tr/istanbul-kongre-organizasyonu/">İstanbul</a>', "Kongreler, toplantılar ve şehirde kurumsal etkinlikler."),
                    ('<a href="/tr/kapadokya-kurumsal-gezi/">Kapadokya</a>', "Balon, mağara oteller ve küçük incentive grupları."),
                    ('<a href="/tr/bodrum-kurumsal-etkinlik/">Bodrum</a>', "Premium incentive, gulet turları ve yönetim toplantıları."),
                ]),
                '<p class="section-more">Belek sayfası İngilizcedir.</p>'),
        section("Tahmini bütçeler",
                "<p>Kişi başı yayımlanmış tutarlar; uçuş hariç, ara sezon (Nisan–Haziran, Eylül–Kasım):</p>",
                "<ul><li>Incentive gezisi, 4 gece, Antalya'da 5 yıldızlı her şey dahil resort (50–150 kişi): €500–750 – "
                '<a href="/tr/antalya-etkinlik-maliyetleri/">Antalya etkinlik maliyetleri</a></li>'
                "<li>Kurumsal toplantı, 3 gece, Antalya'da 5 yıldızlı her şey dahil resort: €400–600</li>"
                "<li>Kongre, 3 gece, İstanbul'da 4 yıldızlı şehir oteli: €350–500 – "
                '<a href="/tr/istanbul-kongre-organizasyonu/">İstanbul kongre organizasyonu</a></li>'
                "<li>Kapadokya programı, 3 gece mağara otel: €800–1.200 – "
                '<a href="/tr/kapadokya-kurumsal-gezi/">Kapadokya kurumsal gezi</a></li></ul>',
                COST_NOTE),
        section("Nasıl çalışıyoruz",
                mp.steps([
                    ("Talep", "Destinasyon, tarih, kişi sayısı ve proje türü."),
                    ("1 iş günü içinde dönüş", "Neyin mümkün olduğunu kontrol eder, doğru soruları sorarız."),
                    ("Ayrıntılı teklif", "3–5 iş günü içinde."),
                    ("Proje sorumlusu ve operasyon", "Onaydan sonra projeyi sahada sabit bir sorumlu yürütür."),
                ])),
        section("Sahadaki iş ortağınız",
                "<p>%s Fotoğraflı referanslar: <a href=\"/selected-works/\">Selected Works</a> (İngilizce).</p>" % AGENCY,
                "<ul><li>Anadolu Sigorta 100. Yıl Etkinliği – Kremlin Palace, Antalya</li>"
                "<li>VakıfBank Yönetim Zirvesi – Titanic Deluxe Golf Belek</li>"
                "<li>Türk Telekom İş Ortakları Toplantısı – Rixos Sungate</li>"
                "<li>TEMSA Kurumsal Etkinliği – Calista Luxury Resort, Belek</li></ul>"),
    ],
    faq=[
        ("DMC ne demek, ne iş yapar?",
         "DMC (destinasyon yönetim şirketi) bir projenin yerel tarafını yürütür: otel ve mekân, transfer ve ulaşım, "
         "etkinlik prodüksiyonu, personel ve sahadaki operasyon. Şirket veya ajans her tedarikçiyi ayrı ayrı "
         "koordine etmek zorunda kalmaz."),
        ("Türkiye'nin hangi bölgelerinde çalışıyorsunuz?",
         "Antalya, Belek, İstanbul, Kapadokya ve Bodrum'da. 2006'dan beri Türkiye'de faaliyet gösteriyoruz."),
        ("Teklifi ne kadar sürede alırız?",
         "1 iş günü içinde dönüş yapıyor, ayrıntılı teklifi 3–5 iş günü içinde gönderiyoruz."),
        ("Ajansımız için white-label çalışabilir misiniz?",
         "Evet. Müşteri ilişkisi ajansta kalır, Türkiye'deki operasyonu biz yürütürüz."),
    ],
))

PAGES.append(dict(
    path="/tr/kurumsal-etkinlik-organizasyonu/", en="/corporate-events-turkey/",
    title="Kurumsal Etkinlik Organizasyonu | Lansman, Gala ve Toplantı",
    description="Kurumsal etkinlik organizasyonu: 20–500 kişilik lansman, bayi toplantısı, gala yemeği ve yönetim "
                "toplantıları. Antalya, İstanbul, Bodrum ve Kapadokya'da.",
    h1="Kurumsal Etkinlik Organizasyonu: Planlama, Prodüksiyon ve Saha Operasyonu",
    crumb="Kurumsal etkinlik", lead="TR Kurumsal Etkinlik", interest="Corporate Events",
    lede="İstanbul, Antalya, Belek, Bodrum ve Kapadokya'da kurumsal etkinlikleri planlıyor ve hayata geçiriyoruz: "
         "mekân seçimi, otel anlaşmaları, grup ulaşımı, etkinlik prodüksiyonu ve sahada koordinasyon. 20 ile 500 "
         "kişi arasındaki gruplar için şirketlerle ve etkinlik ajanslarıyla çalışıyoruz.",
    sections=[
        section("Organize ettiğimiz etkinlik formatları",
                mp.cards([
                    ("Toplantı ve kongreler", "Mekân, konaklama, katılımcı ulaşımı ve program akışı."),
                    ("Lansman ve marka etkinlikleri", "Güçlü sunum gerektiren etkinlikler için mekân, prodüksiyon ve tedarikçiler."),
                    ("Bayi ve satış toplantıları", "Konaklama, salon, sahne ve akşam programı tek planda."),
                    ("Gala yemeği ve ödül törenleri", "Misafir deneyimi, mekân, teknik ve kritik anların koordinasyonu."),
                ])),
        section("Mekân, prodüksiyon ve misafir akışı",
                "<p>İyi bir etkinlik mekânı, senaryoyu ve misafirin yolunu birlikte düşünür. Varıştan ayrılışa kadar "
                "olan güzergâh teknik brief ile birlikte kontrol edilmeli: kayıt alanı, sahnenin görünürlüğü, ikram "
                "alanı ve otobüslerin yanaşması salonun çalışıp çalışmayacağını belirler. İki günlük bir programda "
                "kurulum, prova ve söküm açıkça planlanmalıdır.</p>"),
        section("Antalya, İstanbul, Kapadokya ve Bodrum'da kurumsal etkinlik",
                "<p>İstanbul şehirde toplantı ve kongreler için uygundur. Antalya ve Belek, büyük gruplar ve "
                "hospitality programları için resortlar sunar. Bodrum ve Kapadokya küçük yönetim etkinlikleri ve ödül "
                "galaları için idealdir.</p>",
                '<p>Antalya\'da ayrıca <a href="/tr/etkinlik-produksiyonu/">prodüksiyon ve AV</a>, fuar standı, '
                'personel ve tercüman, <a href="/tr/antalya-havalimani-transfer/">havalimanı transferi</a> ve son dakika '
                'destek sağlıyoruz: <a href="/tr/antalya-organizasyon-firmasi/">Antalya organizasyon firması</a>.</p>'),
        section("Sabit ve kişi sayısına bağlı maliyetler",
                "<p>Yemek ve konaklama kesinleşen kişi sayısına göre değişir; sahne, teknik ekipman veya salon kirası "
                "ise belirli bir aralıkta çoğunlukla aynı kalır. Tedarikçilerden fiyatlandırma birimini ve minimum "
                'sipariş miktarını istemek faydalıdır. Kişi başı tutarlar: <a href="/tr/antalya-etkinlik-maliyetleri/">Antalya etkinlik maliyetleri</a>.</p>'),
    ],
    faq=[
        ("Hangi kurumsal etkinlikleri organize ediyorsunuz?",
         "Toplantı ve kongreler, ürün lansmanları, marka etkinlikleri, bayi toplantıları, gala yemekleri ve ödül "
         "törenleri; İstanbul, Antalya, Belek, Bodrum ve Kapadokya'da."),
        ("Hangi grup büyüklükleriyle çalışıyorsunuz?",
         "20 ile 500 kişi arasındaki kurumsal gruplarla. Büyük kongreler için İstanbul, resort programları için "
         "Antalya ve Belek uygundur."),
        ("Bir kurumsal etkinlikte DMC ne yapar?",
         "Mekân anlaşmaları, oda blokları, transfer ve grup ulaşımı, prodüksiyon (AV, sahne, ışık), personel ve "
         "tedarikçi koordinasyonu. Müşteri ve bütçe sorumluluğu şirkette veya ajansta kalır."),
    ],
))

PAGES.append(dict(
    path="/tr/kongre-ve-toplanti-organizasyonu/", en="/mice-turkey/",
    title="Kongre ve Toplantı Organizasyonu | MICE Türkiye",
    description="MICE Türkiye: kongre, toplantı, incentive ve etkinlik organizasyonu. İstanbul, Antalya, Kapadokya ve "
                "Bodrum'da otel, salon, ulaşım ve prodüksiyon.",
    h1="Kongre ve Toplantı Organizasyonu: Türkiye'de MICE Hizmetleri",
    crumb="Kongre ve toplantı", lead="TR MICE", interest="MICE Turkey",
    lede="Bir MICE projesi; otel, salon, ulaşım, prodüksiyon ve saha ekipleri birlikte çalıştığında başarılı olur. "
         "Türkiye'de toplantı, kongre, incentive ve etkinlik düzenleyen şirketler ve ajanslar için bu alanları tek "
         "planda koordine ediyoruz.",
    sections=[
        section("MICE hizmetleri",
                mp.cards([
                    ("Otel ve konaklama", "Grup konaklaması, kongre otelleri ve oda blokları."),
                    ("Salon ve mekânlar", "Formata uygun kongre salonları, gala ve etkinlik mekânları."),
                    ("Ulaşım ve lojistik", "Geliş-gidiş, transferler ve katılımcıların günlük ulaşımı."),
                    ('<a href="/tr/etkinlik-produksiyonu/">Etkinlik prodüksiyonu</a>', "Sahne, ışık ve ses tedarikçilerinin teknik koordinasyonu."),
                ])),
        section("Türkiye'de kongre organizasyonu: hangi destinasyon?",
                "<p>İstanbul şehirde kongre ve toplantılar için; İstanbul Kongre Merkezi'nin genel oturum salonu "
                "5.000'den fazla kişi alır. Antalya ve Belek büyük salonlu resortlar sunar: en büyük resort salonları "
                "700–1.600 kişilik, Antalya EXPO Center ise 2.500 kişinin üzerinde. Kapadokya ve Bodrum küçük incentive "
                "programları ve yönetim toplantıları içindir; Kapadokya'da 100 kişiyi aşan genel oturumlar için kongre "
                "merkezi yoktur.</p>",
                '<p class="cluster-links"><a href="/tr/istanbul-kongre-organizasyonu/">İstanbul kongre organizasyonu</a>'
                '<a href="/tr/antalya-organizasyon-firmasi/">Antalya</a><a href="/tr/kapadokya-kurumsal-gezi/">Kapadokya</a>'
                '<a href="/tr/bodrum-kurumsal-etkinlik/">Bodrum</a></p>'),
        section("Brief'ten operasyona",
                mp.steps([
                    ("Program brief'i", "Tarihler, destinasyonlar, katılımcı profili, kişi sayısı, bütçe ve gereken hizmetler."),
                    ("Sahada kontrol", "Salon, konaklama, ulaşım, prodüksiyon ve program tek plan olarak kontrol edilir."),
                    ("Teklif ve koordinasyon", "Kapsam şirket veya ajans için özetlenir ve etkinliğe kadar koordine edilir."),
                ])),
        section("Rakamlarla konaklama ve transfer",
                "<p>Oda-gece sayısını katılımcı sayısından değil, oda doluluğu ve tarihlerden hesaplıyoruz: 100 kişi "
                "tek kişilik odalarda üç gece 300 oda-gece, çift kişilik odalarda 150 oda-gece eder – konuşmacı, ekip "
                "ve erken gelenlerin odaları hariç.</p>",
                "<p>Transferleri varış dalgalarına göre planlıyoruz: 120 kişi ve 40 kişilik araçlarla, herkes aynı anda "
                'geliyorsa en az üç araç gerekir. Bkz. <a href="/tr/antalya-havalimani-transfer/">Antalya havalimanı transferi</a>.</p>'),
    ],
    faq=[
        ("MICE ne demek?",
         "MICE; toplantı (meetings), incentive (ödül gezileri), kongre (conferences) ve fuarların (exhibitions) tek bir "
         "süreçte planlanmasıdır."),
        ("Türkiye'de kongre için en uygun yer neresi?",
         "Şehir kongreleri için İstanbul, resort programları ve büyük gruplar için Antalya ve Belek, küçük toplantı ve "
         "incentive programları için Kapadokya ve Bodrum."),
        ("Teklifi ne kadar sürede alırız?",
         "1 iş günü içinde dönüş yapıyor, ayrıntılı teklifi 3–5 iş günü içinde gönderiyoruz."),
    ],
))

PAGES.append(dict(
    path="/tr/incentive-odul-gezisi/", en="/incentive-travel-turkey/",
    title="Incentive Gezisi Türkiye | Ödül ve Motivasyon Gezileri",
    description="Türkiye'de incentive (ödül) gezisi: otel, transfer, aktivite ve gala. Antalya 4 gece €500–750, Belek "
                "€600–950 kişi başı. 2006'dan beri yerel operasyon.",
    h1="Incentive Gezisi: Türkiye'de Ödül ve Motivasyon Gezileri",
    crumb="Incentive gezisi", lead="TR Incentive", interest="Incentive Travel",
    lede="Bir incentive gezisi; konaklamayı, grup ulaşımını, aktiviteleri, ortak deneyimleri ve gala gecesindeki ödül "
         "anlarını birleştirir. Bizim işimiz, ödül fikrinizi sahada tutarlı ve uygulanabilir bir programa "
         "dönüştürmek.",
    sections=[
        section("Incentive programının kapsamı",
                mp.cards([
                    ("Destinasyon ve otel seçimi", "Resort, şehir veya özel bir mekân – grubun profiline uygun."),
                    ("Varış ve grup ulaşımı", "Havalimanı transferleri, otobüsler ve program boyunca ulaşım."),
                    ("Aktiviteler ve akşam yemekleri", "Gerçekçi bir akışla aktiviteler, yemekler ve ortak deneyimler."),
                    ("Gala ve ödül töreni", "Mekân, prodüksiyon, personel ve tedarikçi koordinasyonu."),
                ])),
        section("Antalya ve Belek'te incentive gezisi: kişi başı bütçe",
                "<p>Antalya ve Belek, 5 yıldızlı her şey dahil resortlar sayesinde bütçesi kolay planlanan, Türkiye'nin "
                "en çok tercih edilen incentive destinasyonlarıdır.</p>",
                table("Incentive gezileri için tahmini tutarlar", ["Program", "Gece", "Kişi başı"], [
                    ["Antalya, 5* her şey dahil resort", "4", "€500–750"],
                    ["Antalya, gala yemeği dahil", "4", "€600–900"],
                    ["Belek, 5* her şey dahil resort", "4", "€600–950"],
                    ["Belek, golf incentive", "4", "€750–1.100"]]),
                "<p>Örnek: 100 kişilik bir Antalya incentive gezisi 4 gece için yaklaşık €140.000–190.000 tutar.</p>",
                COST_NOTE),
        section("Incentive için destinasyonlar",
                "<p>Antalya ve Belek – resort programları. <a href=\"/tr/kapadokya-kurumsal-gezi/\">Kapadokya</a> – "
                "balon ve mağara oteller. <a href=\"/tr/bodrum-kurumsal-etkinlik/\">Bodrum</a> – premium gruplar ve "
                "Ege'de gulet turları. <a href=\"/tr/istanbul-kongre-organizasyonu/\">İstanbul</a> – Boğaz'da akşam "
                "yemeği teknesi, tarihi yarımada ve kültür.</p>",
                "<p>Üç gecelik bir gezide şunu karşılaştırmak gerekir: tek bir yerde ne kadar zaman kalıyor ve ikinci "
                "bir destinasyon transfer, giriş-çıkış ve bagaj olarak neye mal oluyor.</p>"),
        section("Incentive gezisini nasıl planlıyoruz",
                mp.steps([
                    ("Ödülün hedefi", "Hedef grup, tarih, kişi sayısı, tercih edilen destinasyonlar ve beklenen deneyim."),
                    ("Program tasarımı", "Konaklama, ulaşım, mekânlar ve aktiviteler tek teklifte."),
                    ("Sahada operasyon", "Tedarikçilerle iletişim, misafir hareketleri ve programın kritik anları."),
                ])),
    ],
    faq=[
        ("Türkiye'de incentive gezisi ne kadar tutar?",
         "5 yıldızlı her şey dahil resortta 4 gece için tahmini: Antalya kişi başı €500–750 (gala ile €600–900), Belek "
         "€600–950, Belek golf incentive €750–1.100 – uçuş hariç, ara sezon, 50–150 kişi."),
        ("Incentive gezisine toplantı eklenebilir mi?",
         "Evet. Salonu, prodüksiyonu ve ödül programını tek bir operasyon planında koordine ediyoruz."),
        ("Brief'te neler olmalı?",
         "Tercih edilen tarihler, kişi sayısı, kalkış şehirleri, otel kategorisi, destinasyonlar ve programın hedefleri."),
    ],
))

PAGES.append(dict(
    path="/tr/etkinlik-produksiyonu/", en="/services/event-production/",
    title="Etkinlik Prodüksiyonu | Sahne, Ses, Işık ve LED Ekran",
    description="Etkinlik prodüksiyonu: sahne, ses, ışık, LED ekran, truss ve marka uygulamaları. Antalya, İstanbul ve "
                "Belek'te kongre, lansman ve galalar için.",
    h1="Etkinlik Prodüksiyonu: Sahne, Ses-Işık, LED Ekran ve Saha Operasyonu",
    crumb="Etkinlik prodüksiyonu", lead="TR Produksiyon", interest="Event Production",
    cta="Prodüksiyon brief'i gönderin",
    lede="Türkiye'de şirketler ve ajanslar için etkinlik prodüksiyonunu ve yerel operasyonu koordine ediyoruz: ses, "
         "görüntü ve teknik ekipman, sahne, ışık, marka uygulamaları, mekân lojistiği, transfer ve sahada yönetim – "
         "ayrı bir teknik satın alma olarak değil, ortak bir program planının parçası olarak.",
    sections=[
        section("Prodüksiyon hizmetleri",
                "<ul><li><strong>Ses, görüntü ve teknik</strong> – ses sistemi, ekranlar, sunum sistemleri ve mikrofonlar, format ve mekâna göre</li>"
                "<li><strong>Sahne ve kurulum</strong> – sahne, fon, sunum alanları ve oturma düzeni akışa göre</li>"
                "<li><strong>Işık</strong> – salona ve programa uygun genel, etkinlik ve sahne ışığı</li>"
                "<li><strong>Marka uygulamaları</strong> – yönlendirme, sahne grafikleri ve markalı alanlar</li>"
                "<li><strong>Tedarikçi koordinasyonu</strong> – teknik ekip, mekân, ulaşım ve ikram ortak planla</li>"
                "<li><strong>Sahada prodüksiyon yönetimi</strong> – zaman planı, kurulum, teknik kontroller, uygulama ve söküm</li></ul>"),
        section("LED ekran, sahne ve ses-ışık: Türkiye'de neler yerel olarak bulunur?",
                table("MICE ve kurumsal etkinlikler için teknik kontrol listesi", ["Kalem", "Yerel olarak mevcut", "Not"], [
                    ["Standart AV (ses sistemi, mikrofon, ekran)", "Evet, her yerde", "Tüm büyük MICE destinasyonlarında yerelden temin edilir"],
                    ["LED ekran ve büyük ekranlar", "Evet – İstanbul, Antalya, Belek", "Piksel aralığı ve panel özellikleri brief'te netleşmeli"],
                    ["Sahne ve platformlar", "Evet", "Büyük gala sahneleri daha uzun hazırlık süresi isteyebilir"],
                    ["Rigging ve truss", "Evet – İstanbul ve Antalya", "Askı noktaları kontrol edilmeli; bazı resort salonlarında yük sınırı var"],
                    ["Robot ve akıllı ışık", "Evet – İstanbul ve Antalya", "Büyük etkinlikler için erken rezervasyon önerilir"],
                    ["Yayın ve canlı yayın", "Kısmen", "Çok kameralı yayın için uluslararası ekip gerekebilir"],
                    ["Simültane çeviri ekipmanı", "Evet", "Kabin, kulaklık ve tercüman yerelden temin edilir"],
                    ["Piroteknik ve özel efekt", "Kısmen", "İzin ve mekân kısıtlamalarına dikkat"],
                    ["Baskı ve yönlendirme", "Evet", "Kısa sürede mümkün; karmaşık yapılar daha uzun sürer"],
                    ["Etkinlik personeli ve hostes", "Evet", "Çok dilli; Türkçe/İngilizce standart, diğer diller talebe göre"]])),
        section("Prodüksiyon süreci",
                mp.steps([
                    ("Brief", "Destinasyon, tarih, mekân durumu, kişi sayısı, format, program, marka ve bilinen teknik ihtiyaçlar."),
                    ("Teknik inceleme", "Mekânın uygunluğu, kapsam, erişim, zamanlama ve tedarikçiler brief'e göre."),
                    ("Prodüksiyon planı", "Teknik kalemler, yerel tedarikçiler, kurulum süreleri ve akış tek operasyon planında."),
                    ("Etkinlik öncesi koordinasyon", "Mekân, ajans, ulaşım, tedarikçiler ve program ekibi aynı zaman planında."),
                    ("Sahada uygulama", "Kurulum, etkinlik ve söküm, onaylanan plana göre."),
                ])),
        section("Antalya, İstanbul, Belek, Kapadokya ve Bodrum'da prodüksiyon",
                "<p>İhtiyaçlar destinasyonun adından çok mekâna ve programa bağlıdır. İstanbul'da genellikle şehir "
                "kongreleri ve çok mekânlı programlar, Antalya ve Belek'te resort kongreleri, incentive ve galalar, "
                "Bodrum ve Kapadokya'da daha küçük, deneyim odaklı formatlar öne çıkar.</p>"),
    ],
    faq=[
        ("Türkiye'de LED ekran, sahne ve ses-ışık yerel olarak bulunuyor mu?",
         "Evet. Standart AV, LED ekran, sahne, rigging, robot ışık, simültane çeviri, baskı ve personel yerelden temin "
         "edilir – LED, rigging ve robot ışık özellikle İstanbul ve Antalya'da. Çok kameralı yayın ve bazı özel efektler "
         "uluslararası ekip veya izin gerektirebilir."),
        ("Prodüksiyon brief'i için neler gerekli?",
         "Destinasyon, tarih ve kişi sayısı; etkinlik formatı ve mekân durumu; akış ve sunumlar; sahne, ses ve ışık; "
         "marka ve yemek saatleri; ulaşım; kurulum ve söküm süreleri; bütçe ve teknik kısıtlar."),
        ("Neden yerel bir prodüksiyon ortağı?",
         "Yerel bir ortak; tedarikçiler, mekân, lojistik ve saha operasyonu için tek muhatap olur. Etkinliği uzaktan "
         "yöneten ajanslar için kopuklukları önler."),
    ],
))

PAGES.append(dict(
    path="/tr/antalya-organizasyon-firmasi/", en="/destinations/antalya/",
    title="Antalya Organizasyon Firması | Kongre, Incentive, Etkinlik",
    description="Antalya organizasyon firması: kongre otelleri, toplantı, incentive ve kurumsal etkinlik. Havalimanı "
                "merkeze 13 km, 700–1.600 kişilik resort salonları.",
    h1="Antalya Organizasyon Firması: Kongre, Incentive ve Kurumsal Etkinlik",
    crumb="Antalya", lead="TR DMC Antalya", interest="Antalya DMC",
    lede="Antalya; kongre, incentive ve kurumsal etkinlikler için Türkiye'nin önde gelen resort destinasyonudur. "
         "Ofisimiz Antalya'da: şirketler ve ajanslar için otel, mekân, transfer, prodüksiyon ve saha operasyonunu "
         "yürütüyoruz.",
    sections=[
        section("Bir bakışta Antalya",
                table("Organizatörler için temel bilgiler", ["Konu", "Antalya"], [
                    ["Havalimanı", "Antalya (AYT), şehir merkezine 13 km"],
                    ["En büyük etkinlik alanı", "EXPO Center, 2.500 kişinin üzerinde"],
                    ["En iyi dönem", "Mart–Haziran ve Eylül–Kasım (18–28 °C)"],
                    ["Incentive bütçesi", "Kişi başı €500–750 (4 gece, 5* her şey dahil resort)"]])),
        section("Antalya kongre otelleri ve resortlar",
                "<p>En büyük salonların kapasitesi (tiyatro düzeni), destinasyon bilgilerimize göre:</p>",
                table("Büyük salonlu resortlar", ["Otel", "Bölge", "Kişi"], [
                    ["Titanic Mardan Palace", "Lara / Kundu", "1.600"], ["Rixos Premium Belek", "Belek", "1.200"],
                    ["Barut Lara", "Lara", "1.000"], ["Cornelia Diamond", "Belek", "1.000"],
                    ["Rixos Premium Antalya", "Antalya", "800"], ["Regnum Carya", "Belek", "800"],
                    ["Gloria Golf", "Belek", "700"]]),
                "<p>Gerçek kapasite oturma düzenine, sahneye ve tekniğe bağlıdır – tarihleriniz için kontrol ediyoruz.</p>"),
        section("Antalya'da kongre ve etkinlik organizasyonu",
                mp.cards([
                    ("Otel ve oda blokları", "Lara, Kundu, Belek ve şehirde resortlar ve kongre otelleri."),
                    ('<a href="/tr/antalya-havalimani-transfer/">Havalimanı transferi</a>', "Karşılama, grup transferi, shuttle ve şoförlü araçlar."),
                    ('<a href="/tr/etkinlik-produksiyonu/">Prodüksiyon ve AV</a>', "Sahne, ışık, ses, LED ekran ve teknik koordinasyon."),
                    ("Fuar standları", "Stand yapımı, pavyon, marka ve baskı."),
                    ("Etkinlik personeli", "Hostes, kayıt ve tercümanlar."),
                    ("Son dakika destek", "Sahada eksik kaldığında hızlı çözümler."),
                ]),
                '<p>Kişi başı tutarlar: <a href="/tr/antalya-etkinlik-maliyetleri/">Antalya etkinlik maliyetleri</a>.</p>'),
        section("Antalya'daki referanslarımız",
                "<ul><li>Anadolu Sigorta 100. Yıl Etkinliği – Kremlin Palace, Antalya</li>"
                "<li>CW Enerji Bayi ve Satış Konferansı – Nirvana Cosmopolitan, Antalya</li>"
                "<li>VakıfBank Yönetim Zirvesi – Titanic Deluxe Golf Belek</li></ul>",
                "<p>%s</p>" % AGENCY),
    ],
    faq=[
        ("Antalya'da etkinlik için en iyi dönem hangisi?",
         "Mart–Haziran ve Eylül–Kasım, 18–28 °C. Bu dönemde büyük gruplar için fiyat ve müsaitlik genellikle Temmuz ve "
         "Ağustos'tan daha iyidir."),
        ("Antalya otelleri kaç kişi alır?",
         "En büyük resort salonları 700–1.600 kişilik, EXPO Center 2.500 kişinin üzerinde. Kesin kapasite oturma "
         "düzenine ve prodüksiyona bağlıdır."),
        ("Havalimanı otellere ne kadar uzaklıkta?",
         "Şehirdeki oteller 15–30 dakika, Belek resortları normal trafikte 30–45 dakika uzaklıktadır."),
    ],
))

PAGES.append(dict(
    path="/tr/antalya-havalimani-transfer/", en="/antalya-airport-transfers-group-transport/",
    title="Antalya Havalimanı Transfer | Gruplar İçin Araç Başı Fiyat",
    description="Antalya havalimanı transferi: binek €70, van €90, minibüs €160, otobüs €320 araç başı. Karşılama, "
                "grup transferi, shuttle ve şoförlü araç.",
    h1="Antalya Havalimanı Transferi: Grup Transferi, Shuttle ve Şoförlü Araç",
    crumb="Antalya havalimanı transfer", lead="TR Transfer Antalya", interest="Airport Transfers Antalya",
    lede="Kongre, incentive, fuar ve etkinlik ekipleri için Antalya'da havalimanı transferi, grup ulaşımı ve şoförlü "
         "araç organize ediyoruz – VIP binekten 50 kişilik otobüse, kişi başı değil araç başı fiyatla.",
    sections=[
        section("Antalya Havalimanı'na (AYT) varış",
                "<p>Havalimanı şehrin doğusunda, Lara, Kundu ve Belek resort bölgesine yakındır. Şehirdeki otellere "
                "15–30 dakika, Belek resortlarına normal trafikte 30–45 dakika sürer.</p>",
                "<ul><li>Kongre ve incentive varışları bir–iki güne yoğunlaşır; havalimanı en kalabalık o günlerdedir.</li>"
                "<li>Farklı uçuşlarla gelen grupları bir karşılama noktası ve zamana yayılmış araçlarla yönetmek daha kolaydır.</li>"
                "<li>Ekipmanlı ekipler kişi sayısına değil yüke göre araç ister.</li>"
                "<li>Dönüş günleri de aynı yoğunlukta; dönüş transferini varışla birlikte ayırtın.</li></ul>"),
        section("Antalya havalimanı transfer fiyatları (araç başı)",
                table("Antalya havalimanı transferi, araç başı fiyatlar (EUR)", ["Araç ve kapasite", "Tek yön transfer"], [
                    ["Binek araç, 3 kişiye kadar", "€70"], ["Van, 6 kişiye kadar", "€90"],
                    ["Minibüs, 19 kişiye kadar", "€160"], ["Midibüs, 27 kişiye kadar", "€240"],
                    ["Otobüs, 50 kişiye kadar*", "€320"]]),
                "<p><strong>Fiyata dahil:</strong> tek yön, tek varış noktası, 35 km'ye kadar; karşılama ve inişten sonra "
                "60 dakikaya kadar bekleme. Binek veya van için ek bekleme saati: €20. *Kesin kapasite bagaj ve rehber "
                "koltuğuna göre teyit edilir.</p>",
                PRICE_NOTE),
        section("Günlük shuttle ve şoförlü araç",
                table("Antalya'da shuttle ve tam gün araç (EUR)", ["Araç ve kapasite", "Günlük shuttle (gidiş-dönüş)", "Tam gün şoförlü araç"], [
                    ["Minibüs, 19 kişiye kadar", "€260", "€380"], ["Midibüs, 27 kişiye kadar", "€330", "€480"],
                    ["Otobüs, 50 kişiye kadar*", "€450", "€650"]]),
                "<p><strong>Günlük shuttle:</strong> bir gidiş ve bir dönüş, toplam 100 km ve 4 saat. <strong>Tam gün araç:</strong> "
                "10 saat ve 150 km, araç yalnızca programınıza tahsis edilir.</p>",
                PRICE_NOTE,
                '<p class="section-more">Tüm fiyatlar (İngilizce): <a href="/antalya-transfer-prices/">Antalya Transfer Prices</a>.</p>'),
        section("Havalimanında karşılama ve grup varışları",
                mp.steps([
                    ("Uçuş listesi", "Uçuş numaraları, varış saatleri, her uçuştaki kişi ve bagaj sayısı."),
                    ("Varış planı", "Buluşma noktası, sahada görevli ve zamana yayılmış araçlar."),
                    ("Karşılama", "Varış salonunda isimli karşılama, bagaj yardımı, erken gelenler için bekleme."),
                    ("Rötar takibi", "Uçuşlar izlenir; hiçbir araç erken ayrılmaz."),
                ])),
    ],
    faq=[
        ("Antalya havalimanı transferi ne kadar?",
         "Araç başı tek yön tahmini: 3 kişiye kadar binek €70, 6 kişiye kadar van €90, 19 kişiye kadar minibüs €160, 27 "
         "kişiye kadar midibüs €240, 50 kişiye kadar otobüs €320. 35 km, karşılama ve 60 dakikaya kadar bekleme dahil."),
        ("Havalimanından otellere ne kadar sürer?",
         "Şehirdeki oteller terminale 15–30 dakika, Belek resortları normal trafikte 30–45 dakika."),
        ("Kongre veya incentive boyunca araç sağlıyor musunuz?",
         "Evet – şoförlü binek, van, minibüs ve otobüs; transfer olarak veya tam gün tahsisli."),
    ],
))

PAGES.append(dict(
    path="/tr/antalya-etkinlik-maliyetleri/", en="/event-costs/antalya/",
    title="Antalya Etkinlik Maliyetleri | Kişi Başı Bütçe",
    description="Antalya'da kurumsal etkinlik ne kadar tutar? Toplantı 3 gece €400–600, incentive 4 gece €500–750 kişi "
                "başı. 60, 100 ve 200 kişilik örnek bütçeler.",
    h1="Antalya Etkinlik Maliyetleri: Kurumsal Etkinliğin Kişi Başı Bütçesi",
    crumb="Antalya etkinlik maliyetleri", lead="TR Maliyet Antalya", interest="Event Costs Antalya",
    cta="Bütçenizi konuşalım",
    lede="Antalya'da toplantı, incentive ve kurumsal etkinlikler için kişi başı tahmini tutarlar; kendi proje "
         "verilerimize dayanır. Resortların çoğu her şey dahil çalıştığı için otel kategorisi, kişi sayısı ve program "
         "seviyesi belli olduğunda bütçe kolay planlanır.",
    sections=[
        section("Antalya'da kişi başı etkinlik maliyeti",
                table("Kişi başı bütçe (EUR)", ["Program", "Kişi sayısı", "Gece", "Kişi başı"], [
                    ["Kurumsal toplantı, 5* her şey dahil", "50–150", "3", "€400–600"],
                    ["Kurumsal toplantı, 4* her şey dahil", "50–150", "3", "€300–450"],
                    ["Incentive gezisi, 5* her şey dahil", "50–150", "4", "€500–750"],
                    ["Incentive gezisi, gala dahil", "50–150", "4", "€600–900"],
                    ["Bayi / iş ortağı toplantısı, 5*", "100–300", "3", "€350–550"],
                    ["Programlı kurumsal etkinlik, 5*", "50–100", "5", "€700–1.100"]]),
                "<p>Kişi başı toplam fiyatlar: otel, salon, tam pansiyon (veya karşılığı), havalimanı transferleri, "
                "program aktiviteleri ve DMC ücreti. Uçuş hariç.</p>",
                COST_NOTE),
        section("Örnek bütçeler",
                table("Senaryolar", ["Senaryo", "Gece", "Tahmini toplam bütçe"], [
                    ["Kurumsal etkinlik, 60 kişi", "5", "€60.000–80.000"],
                    ["Incentive gezisi, 100 kişi", "4", "€140.000–190.000"],
                    ["Kongre, 200 kişi", "3", "€220.000–300.000"]])),
        section("Antalya'da maliyeti neler etkiler",
                "<p>En büyük etken otel kategorisi ve sezon; ardından kişi sayısı, program seviyesi ve konaklama süresi "
                "gelir. Yaz ortası (Temmuz–Ağustos) ve bayramlar fark demektir; ara sezon genellikle daha iyi fiyat ve "
                'müsaitlik sunar. Transfer fiyatları: <a href="/tr/antalya-havalimani-transfer/">Antalya havalimanı transferi</a>.</p>',
                '<p class="price-note">Tüm tutarlar tahminidir. Gerçek maliyet tarih, otel, kişi sayısı ve onaylanan '
                "kapsama göre değişir.</p>"),
    ],
    faq=[
        ("Antalya'da kurumsal etkinlik kişi başı ne kadar?",
         "5 yıldızlı her şey dahil resortta 3 gecelik toplantı kişi başı yaklaşık €400–600 (4 yıldızlıda €300–450); 4 "
         "gecelik incentive yaklaşık €500–750, gala ile €600–900. Uçuş hariç, 50–150 kişi, ara sezon."),
        ("100 kişilik Antalya incentive gezisi ne kadar tutar?",
         "Bu sayfadaki örnek senaryoda, her şey dahil resortta 4 gece için yaklaşık €140.000–190.000."),
        ("Antalya'da etkinlik en uygun ne zaman?",
         "Ara sezonda: Nisan–Haziran ve Eylül–Kasım. Temmuz ve Ağustos'ta %15–25 fark uygulanır."),
    ],
))

PAGES.append(dict(
    path="/tr/istanbul-kongre-organizasyonu/", en="/destinations/istanbul/",
    title="İstanbul Kongre Organizasyonu | Toplantı ve Incentive",
    description="İstanbul'da kongre ve toplantı organizasyonu: İstanbul Kongre Merkezi'nde 5.000+ katılımcı, 20–300 "
                "kişilik incentive programları. 2006'dan beri yerel DMC.",
    h1="İstanbul Kongre Organizasyonu: Kongre, Toplantı ve Incentive Programları",
    crumb="İstanbul kongre", lead="TR DMC Istanbul", interest="Istanbul DMC",
    lede="İstanbul, Türkiye'nin en büyük şehri ve uluslararası bağlantısı en güçlü MICE destinasyonudur. Şirketler ve "
         "ajanslar için İstanbul'da kongre, toplantı, incentive gezisi, kurumsal etkinlik ve grup seyahati organize "
         "ediyoruz – 20 kişiden 5.000'i aşan katılımcıya kadar, iki kıta arasında.",
    sections=[
        section("Bir bakışta İstanbul",
                table("MICE planlayıcıları için temel bilgiler", ["Konu", "İstanbul"], [
                    ["Ana havalimanı", "İstanbul Havalimanı (IST), merkeze 35–45 km, 40–60 dakika"],
                    ["İkinci havalimanı", "Sabiha Gökçen (SAW), Anadolu yakası; Avrupa yakasındaki otellere 40–70 dakika"],
                    ["En büyük kongre merkezi", "İstanbul Kongre Merkezi (ICC): genel oturumda 5.000+ kişi, 40+ toplantı salonu"],
                    ["Büyük salonlu oteller", "Hilton Istanbul Bomonti 2.000+; Grand Hyatt, Swissôtel, InterContinental 1.000–1.500"],
                    ["En iyi dönem", "Nisan–Haziran ve Eylül–Kasım"],
                    ["Grup büyüklüğü", "Incentive 20–300 kişi; kongre 50 ile 5.000+ arası"]])),
        section("İstanbul'da kongre ve toplantı",
                "<p>Kongre ve büyük toplantılar için İstanbul Kongre Merkezi; 500–2.000 kişi için otel balo salonları "
                "daha kolay lojistik sunar. Bunlara Boğaz kıyısında özel gala mekânları, tarihi yalılar ve teras "
                "mekânlar eklenir.</p>",
                "<p>Tahmini olarak, İstanbul'da 4 yıldızlı şehir otelinde 3 gecelik bir kongre kişi başı yaklaşık "
                "€350–500 tutar (50–150 kişi, uçuş hariç). Ayrıntılar: "
                '<a href="/event-costs/istanbul/" hreflang="en" lang="en">Istanbul Event Costs (İngilizce)</a>.</p>'),
        section("İstanbul'da incentive ve kurumsal gezi",
                "<ul><li>50–500 kişilik özel Boğaz akşam yemeği teknesi</li>"
                "<li>Tarihi yarımada günü: Ayasofya, Topkapı Sarayı, Kapalıçarşı ve Mısır Çarşısı, rehber eşliğinde</li>"
                "<li>20–80 kişilik gruplar için özel hamam deneyimi</li>"
                "<li>Boğaz'da özel bir yalıda 40–150 kişilik gala yemeği</li>"
                "<li>Osmanlı konağında 20–60 kişilik yemek atölyesi</li></ul>",
                "<p>Yaklaşık 300 kişinin üzerinde Antalya ve Belek resortları genellikle daha iyi grup fiyatı ve daha "
                'kolay lojistik sunar: <a href="/tr/antalya-organizasyon-firmasi/">Antalya organizasyon firması</a>.</p>'),
        section("İstanbul'da neleri üstleniyoruz",
                "<ul><li>5 yıldızlı şehir otellerinde (Taksim, Harbiye, Levent, Maslak) ve Sultanahmet'teki butik otellerde oda blokları</li>"
                "<li>IST ve SAW transferleri, otel otobüsleri, shuttle ve VIP araçlar</li>"
                '<li><a href="/tr/etkinlik-produksiyonu/">Etkinlik prodüksiyonu</a>: genel oturum ve gala için ses, ışık, sahne ve LED</li>'
                "<li>Sahada operasyon: varış, grup check-in'i, tedarikçiler ve program akışı</li></ul>"),
    ],
    faq=[
        ("İstanbul'da gruplar için hangi havalimanı daha uygun?",
         "Çoğunlukla İstanbul Havalimanı (IST); Taksim, Levent, Maslak ve Sultanahmet otellerine 40–60 dakika. Sabiha "
         "Gökçen (SAW) Anadolu yakasındadır, Avrupa yakasındaki otellere 40–70 dakika."),
        ("İstanbul Kongre Merkezi kaç kişilik?",
         "İstanbul Kongre Merkezi'nin genel oturum salonu 5.000'den fazla katılımcı alır ve 40'tan fazla toplantı salonu "
         "vardır. Otel balo salonları 500 ile 2.000'i aşan kişi arasındadır."),
        ("İstanbul'da kurumsal gezi için en iyi dönem hangisi?",
         "Nisan–Haziran ve Eylül–Kasım (15–25 °C). Aralık–Şubat daha uygun fiyatlıdır ama kapalı alan programlarına "
         "uygundur; Temmuz ve Ağustos kurumsal gruplar için en az tercih edilen aylardır."),
        ("İstanbul'da kongre ne kadar tutar?",
         "Tahmini olarak 4 yıldızlı şehir otelinde 3 gece için kişi başı €350–500; 50–150 kişi, uçuş hariç."),
    ],
))

PAGES.append(dict(
    path="/tr/kapadokya-kurumsal-gezi/", en="/destinations/cappadocia/",
    title="Kapadokya Kurumsal Gezi | Balon Turu, Mağara Otel, Incentive",
    description="Şirketler için Kapadokya: gün doğumunda balon turu, mağara oteller, vadilerde akşam yemeği. 15–100 "
                "kişilik gruplar, 3 gece kişi başı €800'den.",
    h1="Kapadokya Kurumsal Gezi: Balon Turu, Mağara Oteller ve Incentive",
    crumb="Kapadokya kurumsal gezi", lead="TR Kapadokya", interest="Cappadocia DMC",
    lede="Kapadokya, özel bir deneyim arayan küçük ve orta büyüklükteki gruplar (15–150 kişi) için uygundur: gün "
         "doğumunda balon turu, mağara otelde konaklama, vadilerde yürüyüş ve özel akşam yemekleri. Bölgenin "
         "sınırlarını bilerek planlamak hayal kırıklığını önler.",
    sections=[
        section("Kapadokya'da ne işe yarar, ne yaramaz",
                table("Kapadokya'da program planlama", ["Kalem", "Uygun", "Uygun değil"], [
                    ["Grup büyüklüğü", "15–100 kişi, birden fazla otelde 150'ye kadar", "200+ gruplar – mağara oteller butik ölçekte"],
                    ["Toplantı", "Otelde 10–30 kişilik yönetim toplantıları", "100+ genel oturum – kongre merkezi yok"],
                    ["Balon turu", "15–96 kişilik gruplar, erken rezervasyonla", "Yüksek sezonda son dakika rezervasyonu"],
                    ["Ulaşım", "Minibüs ve küçük otobüsler", "Göreme'nin dar sokaklarında 50+ koltuklu otobüsler"]])),
        section("Bir bakışta Kapadokya",
                table("Grup planlayıcıları için temel bilgiler", ["Konu", "Ayrıntı"], [
                    ["Havalimanı", "Nevşehir Kapadokya (NAV), Göreme / Ürgüp'e 45–60 dakika"],
                    ["Alternatif havalimanı", "Kayseri (ASR), Göreme'ye 75–90 dakika"],
                    ["Mağara oteller", "Genellikle 20–40 oda; tek otelde yaklaşık 80 kişiye kadar"],
                    ["En iyi dönem", "Nisan–Haziran ve Eylül–Ekim"],
                    ["Balon turu", "Otelden alış 04:30–05:00, gün doğumunda 30–60 dakika uçuş"],
                    ["Hava koşuluna bağlı iptaller", "%30–40 (Eki–Nis), %15–25 (May–Eyl) – her zaman yedek sabah planlıyoruz"]])),
        section("Kapadokya kurumsal gezi bütçesi",
                "<p>Mağara otelde 3 gece, balon turu ve vadide özel akşam yemeği için tahmini tutar: 15–100 kişilik "
                "gruplarda, Nisan–Haziran ve Eylül–Ekim döneminde kişi başı €800–1.200. Yalnızca balon turu: kişi başı "
                "€180–250.</p>"),
        section("Kapadokya'da neleri organize ediyoruz",
                "<ul><li>Göreme, Ürgüp ve Uçhisar'da mağara oteller ve butik oteller</li>"
                "<li>NAV ve ASR transferleri, geziler için minibüsler</li>"
                "<li>Kötü hava planıyla grup balon rezervasyonu</li>"
                "<li>Mağara restoranlarda (40–100 kişi) akşam yemekleri ve vadilerde gün batımı yemekleri</li>"
                '<li>Akşam yemekleri ve küçük oturumlar için ışık, ses ve dekor – <a href="/tr/etkinlik-produksiyonu/">etkinlik prodüksiyonu</a></li></ul>',
                '<p class="section-more">Incentive hakkında: <a href="/tr/incentive-odul-gezisi/">Incentive gezisi</a>.</p>'),
    ],
    faq=[
        ("Kapadokya için hangi havalimanı daha uygun?",
         "Nevşehir Kapadokya (NAV) Göreme ve Ürgüp'e 45–60 dakika. Kayseri (ASR) 75–90 dakika uzaklıkta ama yıl boyunca "
         "daha fazla tarifeli uçuşu var."),
        ("Kapadokya'ya kaç kişilik grup gidebilir?",
         "Mağara otellerin çoğu 20–40 odalıdır, yani tek otel yaklaşık 80 kişi alır. 150 kişiye kadar grubu birden fazla "
         "otele dağıtıyoruz."),
        ("Balon turu kesin yapılır mı?",
         "Her zaman değil – hava koşullarına bağlıdır. Ekim–Nisan arasında uçuşların %30–40'ı, Mayıs–Eylül arasında "
         "%15–25'i iptal olur. Bu yüzden her zaman yedek bir sabah planlıyoruz."),
        ("Gruplar için Kapadokya balon turu ne kadar?",
         "Kişi başı yaklaşık €180–250; mağara otel ve akşam yemeği dahil 3 gecelik bir programda kişi başı €800–1.200."),
    ],
))

PAGES.append(dict(
    path="/tr/bodrum-kurumsal-etkinlik/", en="/destinations/bodrum/",
    title="Bodrum Kurumsal Etkinlik | Incentive, Gulet ve Butik Otel",
    description="Bodrum'da incentive ve yönetim toplantıları: butik oteller, Ege'de özel gulet turları, gala "
                "yemekleri. 15–80 kişilik gruplar, 4 gece €700'den.",
    h1="Bodrum Kurumsal Etkinlik: Incentive, Gulet Turları ve Yönetim Toplantıları",
    crumb="Bodrum kurumsal etkinlik", lead="TR Bodrum", interest="Bodrum DMC",
    lede="Bodrum'da incentive gezileri, premium kurumsal etkinlikler ve yönetim toplantıları organize ediyoruz. Bodrum "
         "en çok 15–80 kişilik gruplara uyar: Ege'de özel gulet turları, butik oteller ve kültür. En iyi fiyat-değer "
         "dengesi Mayıs–Haziran ve Ekim'dedir.",
    sections=[
        section("Bodrum'da sezonlar",
                table("Bodrum'a ne zaman?", ["Sezon", "Aylar", "Sıcaklık", "Otel fiyatları"], [
                    ["Ara sezon (MICE için en iyi)", "Mayıs–Haziran, Ekim", "22–28 °C", "Yüksek sezonun %20–35 altında"],
                    ["Yüksek sezon", "Temmuz–Ağustos", "32–38 °C", "En yüksek"],
                    ["Geç sezon", "Eylül", "28–32 °C", "Yüksek sezonun %10–20 altında"],
                    ["Ön sezon", "Nisan", "17–22 °C", "Yüksek sezonun %25–40 altında"]])),
        section("Bir bakışta Bodrum",
                table("Grup planlayıcıları için temel bilgiler", ["Konu", "Ayrıntı"], [
                    ["Havalimanı", "Milas-Bodrum (BJV), Bodrum ve Yalıkavak Marina'ya 30–45 dakika"],
                    ["Tipik grup", "15–80 kişi; birden fazla otelde 120'ye kadar"],
                    ["Gulet", "8–12 kişi (standart), 20–40 kişi (büyük gulet), 80 kişiye kadar filo"],
                    ["Incentive bütçesi", "Kişi başı €700–1.200 (4 gece: butik otel, gulet günü, gala)"]])),
        section("Bodrum'da kurumsal etkinlik ve toplantı",
                "<p>Bodrum; yönetim toplantıları, kurumsal ağırlama ve 80 kişiye kadar incentive grupları için "
                "uygundur (birden fazla otelde yaklaşık 120 kişiye kadar). Yarımadanın en büyük resortu D-Maris Bay "
                "yaklaşık 350 odalıdır. Daha büyük genel oturumlu kongreleri Antalya'da veya İstanbul'da yapıp Bodrum'u "
                'incentive programı olarak eklemek daha doğru olur: <a href="/tr/istanbul-kongre-organizasyonu/">İstanbul</a>, '
                '<a href="/tr/antalya-organizasyon-firmasi/">Antalya</a>.</p>',
                "<ul><li>Yarımadanın her yerinde butik oteller, resortlar ve özel villalar</li>"
                "<li>Ege'de gulet turları ve filolar (Mayıs–Ekim)</li>"
                "<li>BJV transferleri ve VIP ulaşım</li>"
                "<li>Teraslarda, Bodrum Kalesi'nde gala yemekleri ve geleneksel meyhane akşamları</li></ul>"),
    ],
    faq=[
        ("Bodrum'a kurumsal gezi için en iyi dönem hangisi?",
         "Mayıs–Haziran ve Ekim: 22–28 °C, tüm oteller ve guletler çalışıyor ve fiyatlar Temmuz ve Ağustos'a göre "
         "%20–35 daha düşük."),
        ("Bodrum'a hangi grup büyüklüğü uygun?",
         "En iyisi 15–80 kişi. 80–120 kişilik grupları iki otele dağıtıyoruz. 120 kişinin üzerinde Antalya veya Belek "
         "daha iyi bir seçimdir."),
        ("Bodrum incentive gezisi ne kadar tutar?",
         "Ara sezonda 4 gece için kişi başı tahmini €700–1.200; butik otel, gulet günü ve gala yemeği dahil."),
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
