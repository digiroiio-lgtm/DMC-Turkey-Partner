# İngilizce Site SEO Raporu: Aralık 2026

**Kapsam:** dmcturkeypartner.com İngilizce sayfaları (98 sayfa)
**Veri:** Semrush (UK, US, DE, NL, PL, FR, RU veritabanları), sitenin kendi kodu ve otomatik testler
**Durum:** Tüm değişiklikler PR #93'te. 162 otomatik testin hepsi geçti.

---

## 1. Özet

| Alan | Önce | Sonra |
|---|---|---|
| COP31 sayfaları | 13 sayfa yayındaydı, her sayfanın menüsünde ve footer'ında linkleri vardı | Hepsi kaldırıldı, her biri en yakın kalıcı Antalya sayfasına kalıcı olarak (301) yönlendirildi |
| Teknik denetim hataları | Footer'da her sayfada 4–5 gereksiz H2 vardı; 4 uzun açıklama, 4 breadcrumb uyumsuzluğu, 1 eksik breadcrumb schema vardı | **0 hata, 0 uyarı** (1 bilinçli istisna: fam trip başlığı) |
| Ana sayfalara içerikten gelen link | /dmc-turkey/ 16, white-label 10, UK acenteleri 3, havalimanı transferi 8 | Her biri en az 10; 36 sayfaya "İlgili Hizmetler" bloğu eklendi |
| Yapay zekâ özet dosyası (llms-full.txt) | Elle güncelleniyordu, COP31'i hâlâ "yaklaşan etkinlik" olarak anlatıyordu | Yayındaki sayfalardan otomatik üretiliyor, test ile güncel tutuluyor |
| 404 sayfası | Yoktu (Vercel'in boş sayfası çıkıyordu) | Site tasarımında, ana bölümlere linkli |
| Otomatik SEO testleri | Yoktu | 19 iç test + 6 tarayıcı (smoke) testi |

---

## 2. COP31 askıya alma

| Kaldırılan sayfa | Yönlendirildiği sayfa |
|---|---|
| /cop31-antalya/ | /destinations/antalya/ |
| /cop31-antalya-participant-guide/ | /destinations/antalya/ |
| /cop31-antalya-venue/ | /destinations/antalya/ |
| /cop31-antalya-hotels/ | /group-hotel-offers-turkey/ |
| /cop31-event-services/ | /antalya-event-production/ |
| /cop31-news/ (haber merkezi) | /insights/ |
| 5 COP31 haber yazısı | Konusuna göre: fuar standları, otel teklifleri, transferler veya Antalya sayfası |
| /insights/cop31-exhibitor-guide-2026/ | /exhibition-stands-antalya/ |
| /cop31-antalya-services/ (eski) | /destinations/antalya/ |

Ayrıca:
- Menüdeki "Antalya / COP31" büyük menüsü yerine sade bir **Antalya** menüsü geldi (Almanca ve Çekçe sayfalar dahil).
- Footer'daki COP31 linkleri, COP31 site haritası, robots.txt'deki kaydı ve llms dosyalarındaki COP31 bölümleri kaldırıldı.
- Eski yönlendirmeler artık zincir oluşturmuyor; her eski adres tek adımda hedefe gidiyor.
- Ana sayfadaki COP31 bölümü "Antalya Konferans ve Fuar Hizmetleri" bölümüne çevrildi.
- **Bilerek bırakılanlar:** /destinations/antalya/ sayfasında "EXPO Center, COP31'e ev sahipliği yaptı" bilgisi (referans olarak değerli) ve Şartlar sayfasındaki yasal not.

---

## 3. Semrush verisi ve yapılan başlık değişiklikleri

### Hedef kelimeler (UK, aylık arama)

| Kelime | Hacim | Sahip sayfa |
|---|---|---|
| antalya airport transfer(s) | 1.600 + 1.000 | /antalya-airport-transfers-group-transport/ |
| destination management company antalya | 110 | /destinations/antalya/ |
| mice antalya | 90 | /destinations/antalya/ (yeni H2) |
| corporate events turkey | 90 | /corporate-events-turkey/ |
| event production turkey | 90 | /services/event-production/ |
| antalya dmc | 70 | /destinations/antalya/ |
| corporate event management turkey | 70 | /corporate-events-turkey/ |
| destination management company turkey | 50 | /dmc-turkey/ |
| mice turkey | 50 | /mice-turkey/ |
| bodrum dmc / cappadocia dmc / istanbul dmc | 40 / 30 / 30 | ilgili destinasyon sayfaları |

### Değişen H1'ler

| Sayfa | Önce | Sonra |
|---|---|---|
| /dmc-turkey/ | DMC Turkey — Your Local Execution Partner | DMC Turkey: Destination Management Company for International Agencies |
| /mice-turkey/ | MICE Turkey | MICE Turkey: Meetings, Incentives, Conferences & Events |
| /about/ | About DmcTurkeyPartner.com | About DMC Turkey Partner: Local DMC in Turkey Since 2006 |
| /white-label-dmc-turkey/ | White-Label DMC Turkey | … for Travel Agencies & Event Planners |
| /destinations/istanbul/ | Istanbul MICE Destination — … | DMC Istanbul: MICE, Conferences & Group Operations |
| /destinations/belek/ | Belek Golf & Resort Destination — … | DMC Belek: Golf Resort MICE, Conference Hotels & Incentives |
| /destinations/cappadocia/ | DMC Cappadocia — … What Works for Groups | DMC Cappadocia: Incentives, Balloon Programmes & Corporate Groups |
| /selected-works/ | Selected Works | Selected Works: Events Delivered in Turkey |
| /production-showcase/ | Event Production Showcase | … Stages, LED & Branding in Türkiye |
| Fuar sayfaları (IBTM, ITB, IMEX) | Sadece etkinlik adı | Adı + "Dates, Venue & Who Attends" |
| /de/dmc-tuerkei/ | …Eventmanagement… | …Eventagentur… Gruppenreisen… |

### Değişen başlık (title) ve açıklamalar

- **/destinations/**: "Destinations | Turkey DMC Coverage" → "Turkey MICE Destinations | Istanbul, Antalya, Belek & More"; açıklama yeniden yazıldı
- **/destinations/istanbul/**: title "DMC Istanbul | …" ile başlıyor (anahtar kelime sahipliği)
- **/destinations/antalya/**: açıklama "Destination management company in Antalya…" ile başlıyor; H2'ler "MICE Antalya", "DMC Antalya FAQ"
- **Teşvik rehberi**: title, H1'in kopyası değil artık, karşılaştırma sorgusunu hedefliyor ("Costs vs Spain, Portugal & UAE")
- **160 karakteri aşan 5 açıklama kısaltıldı**: etkinlik prodüksiyonu, etkinlik personeli, fuar standları, otel teklifleri, MICE Turkey
- **Ana sayfa H2'leri** anahtar kelime içerecek şekilde güncellendi (PR'ın ilk bölümünde)

---

## 4. Breadcrumb (sayfa yolu) ve yapısal veri

- 97 sayfada görünür breadcrumb var. Ana sayfada yok, bu normal.
- 4 sayfada görünen yol ile Google'a verilen yol farklıydı (ör. "Corporate Events" ↔ "Corporate Events Turkey"); eşitlendi.
- Gizlilik politikası sayfasına eksik BreadcrumbList eklendi.
- Tüm JSON-LD blokları geçerli (test ediliyor).

---

## 5. İç linkleme

- 36 ticari sayfanın SSS bölümünden sonrasına **"Related Services"** bloğu eklendi. Link metni, hedef sayfanın ana anahtar kelimesi.
- İçerikten gelen link sayısı en az 10 olacak şekilde güçlendirildi: /dmc-turkey/, white-label, UK acenteleri, Antalya havalimanı transferi, fuar standları, etkinlik personeli, DMC Antalya, MICE Turkey. Bu eşik test ile korunuyor.
- Kırık iç link: **0**. Yönlendirilen adrese giden link: **0**. Hiç link almayan (öksüz) sayfa: **0**.
- Footer sütun başlıkları H2 olmaktan çıkarıldı; görünüm aynı.

---

## 6. Teknik kontroller

| Kontrol | Sonuç |
|---|---|
| Hreflang (EN/DE/CS kümesi) | Karşılıklı, kendini gösteriyor, x-default var ✅ |
| Canonical (kendi adresini gösteriyor mu) | 98/98 ✅ |
| Sitemap kapsamı | Tüm indekslenebilir sayfalar var, silinenler yok ✅ |
| Her sayfada tek H1 | 98/98 ✅ |
| Görsel alt metni | Eksik yok ✅ |
| Mobilde yatay kayma (375 px) | Yok ✅ |
| JavaScript/CSP hatası (23 ana sayfa) | Yok ✅ |
| Anahtar kelime çakışması (bir kelime, bir sayfa) | 0 ✅ |

### Sizin bilmeniz gereken açık noktalar

| # | Konu | Neden önemli | Öneri |
|---|---|---|---|
| 1 | **Grup otel teklifleri Ekim–Aralık 2026 tarihli** | Sayfadaki teklifler birkaç hafta içinde geçmiş olacak | 2027 tekliflerini girin ya da sayfayı genel "Group Hotel Rates" sayfasına çevirelim |
| 2 | Ana sayfada "10+ Years of company operations" yazıyor, başka yerlerde "Since 2006" | Tutarsız (2006 = 20 yıl) | "20 years" olarak düzeltelim mi? |
| 3 | Vercel güvenlik ekranı bot erişimini engelleyebiliyor | Bulut sunucudan siteyi açamadım. Google büyük ihtimalle etkilenmiyor; Semrush/Ahrefs botları etkilenebilir | Search Console → URL Denetimi ile test edin |
| 4 | Fam trip sayfa başlığı 68 karakter | Google'da sonu biraz kesilebilir | Kampanya metni olduğu için bilerek bırakıldı |
| 5 | Semrush'ta bu site için proje yok | Düzenli teknik tarama ve sıralama takibi yapılmıyor | Site Audit + Position Tracking projesi kuralım |

---

## 7. Sıradaki adım: hangi dil önce?

### Semrush pazar karşılaştırması (aylık arama)

| Dil / pazar | B2B kelimeler (DMC, etkinlik, grup) | Transfer kelimeleri | Mevcut durum | Skor |
|---|---|---|---|---|
| **Almanca (DE)** | ~140 (dmc türkei 30, eventagentur türkei 40, gruppenreisen türkei 40, mice türkei 30) | **4.300** (antalya flughafen transfer 2.400 + transfer flughafen antalya 1.900) | 1 sayfa hazır, hreflang kurulu | ⭐⭐⭐⭐⭐ |
| **Hollandaca (NL)** | ~280 (groepsreis turkije 210, groepsreizen turkije 70) | 140 | Yok | ⭐⭐⭐⭐ |
| Rusça (RU) | ~0 | 170 | Yok; ödeme ve yaptırım riski var | ⭐⭐ |
| Fransızca (FR) | ~10 | 80 | Yok | ⭐ |
| Lehçe (PL) | ~0 | 30 | Yok | ⭐ |

### Öneri: **Almanca ile başlayalım**

1. En büyük hacim Almancada: transfer aramalarında İngiltere'nin 1,6 katı.
2. Almanya, Antalya'nın en büyük kaynak pazarı. Etkinlik ajansları ve teşvik şirketleri de var.
3. Altyapı hazır: /de/dmc-tuerkei/ sayfası ve hreflang zaten çalışıyor, sadece genişletmek gerekiyor.
4. Rekabet çok düşük (anahtar kelime zorluğu 0–16).

**İkinci dil: Hollandaca.** Grup seyahati aramaları güçlü (210/ay).

### Almanca için önerilen ilk 10 sayfa

| Öncelik | İngilizce sayfa | Almanca hedef kelime |
|---|---|---|
| 1 | /antalya-airport-transfers-group-transport/ | antalya flughafen transfer |
| 2 | /destinations/antalya/ | dmc antalya / eventagentur antalya |
| 3 | /mice-turkey/ | mice türkei |
| 4 | /incentive-travel-turkey/ | incentive reisen türkei |
| 5 | /group-travel-turkey/ | gruppenreisen türkei |
| 6 | /corporate-events-turkey/ | firmenevent türkei |
| 7 | /destinations/belek/ | tagungshotel belek |
| 8 | /white-label-dmc-turkey/ | white label dmc türkei |
| 9 | /event-costs/antalya/ | eventkosten antalya |
| 10 | /request-proposal/ + /contact/ | Anfrage / Kontakt |

Her Almanca sayfa İngilizce karşılığıyla hreflang ile bağlanacak, Almanca menü ve footer alacak, kendi site haritasında olacak. Yeni testler de hreflang'in karşılıklı olduğunu otomatik kontrol edecek.
