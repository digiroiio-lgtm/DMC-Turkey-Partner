# Site tooling

The site is hand-written static HTML with no build step. These scripts cover
the parts that must stay identical across all pages — the global navigation,
the entity/measurement block and the sitemaps — where hand-editing every file
would guarantee drift.

All scripts are idempotent: re-running them is a no-op when nothing changed.

## Shared helpers

| File | Purpose |
| --- | --- |
| `cop31_common.py` | Historical name. `SITE`, `esc()`, WhatsApp/CTA URL builders used by most builders |
| `cop31_render.py` | Historical name. Page shell, content helpers (`section`, `cards`, `table`, …), JSON-LD, and the `HEADER`/`FOOTER` lifted from `services/event-production/index.html` |

## SEO checks and generators (December 2026)

| Command | What it does |
| --- | --- |
| `python3 tools/seo_audit.py [-v]` | Site-wide on-page/technical audit: title/description length and duplicates, one H1, H2 present, canonical, lang, hreflang reciprocity, visible breadcrumb vs BreadcrumbList, JSON-LD validity, broken links, links to redirects, orphan pages, image alt. `tests/test_seo_structure.py` fails on any error or warning. |
| `python3 tools/related_services.py` | "Related Services" link block on 36 commercial pages (see `TARGETS`); anchor text = the target's primary keyword. Re-run after `market_pages_build.py` (it rebuilds `/dmc-turkey-uk-agencies/`). |
| `python3 tools/llms_full_build.py` | Regenerates `llms-full.txt` from the published English pages. Run after any content change; a test fails if it is stale. |
| `python3 tools/notfound_build.py` | Writes `/404.html` (noindex) with the site header/footer. |
| `python3 tools/de_pages_build.py` | Thirteen German pages under `/de/` (transfer, DMC Antalya, MICE, incentives, group travel, corporate events, Belek, white-label, Antalya costs, Istanbul, Cappadocia, Bodrum, event production), chosen by Semrush "de" volume. German chrome is taken from `/de/dmc-tuerkei/`; writes reciprocal hreflang into the English originals (`<!-- hreflang:begin/end -->`) and the link block on the hub. Run `sitemaps.py` afterwards for new pages. Copy should get a native-speaker review. Do **not** re-run `market_pages_build.py` blindly: it rebuilds the hub/UK page without the later post-processing (icons, footer, CTA). Tested by `tests/test_german_pages.py`. |
| `python3 tools/pl_pages_build.py` | Polish hub `/pl/dmc-turcja/` + 11 pages (team-building trips, incentives, corporate events, MICE, group travel, DMC Antalya, Antalya transfer, Antalya costs, Cappadocia, Bodrum, white-label), chosen by GSC (Poland) and Semrush "pl" volume (e.g. *wyjazd integracyjny* 2,400). Chrome from the English pages via `CHROME_PL`; only facts already on the EN/DE pages. Keeps the news block on the hub, adds the site-identity block, then runs `hreflang_clusters`. Run `sitemaps.py` afterwards for new pages. Copy needs a native-speaker review. Tested by `tests/test_polish_pages.py`. |
| `python3 tools/tr_pages_build.py` | Turkish hub `/tr/dmc-turkiye/` + 10 pages (corporate events, congress/MICE, incentives, event production, Antalya, Antalya transfer, Antalya costs, Istanbul congress, Cappadocia, Bodrum), chosen by Semrush "tr" volume (e.g. *istanbul kongre merkezi* 9,900, *antalya havalimanı transfer* 3,600, *mice*/*incentive* 1,600, *led ekran kiralama* 720). Chrome from the English pages via `CHROME_TR`; only facts already on the EN/DE/PL pages. Then run `sitemaps.py`. Tested by `tests/test_turkish_pages.py`. |
| `python3 tools/hreflang_clusters.py [--check]` | One registry (`CLUSTERS`) of translated pages (EN/DE/PL/TR/CS). Writes the full hreflang set + x-default (English) between `<!-- hreflang:begin/end -->` on every member; the language builders use the same block. Every member also gets a visible "This page in other languages" line (`<!-- lang-links:begin/end -->`, last block in `<main>`). Add a new translation here first. |
| `python3 tools/seo_copy_gsc_dec2026.py` | English title/H1/H2 changes from GSC (UK queries at positions 40–70: event production, corporate event planner, conference organizer, DMC Antalya/Cappadocia) plus a corporate-events section on the Antalya page. Each change applies once. |
| `python3 tools/insights_build.py [--check]` | News hub: builds fact-locked Insights articles (EN `/insights/…`, DE `/de/einblicke/…`, PL `/pl/analizy/…`, TR `/tr/analizler/…`) from `content/insights/*.json`; every figure must be a cited fact from an allowed domain (`content/news-hub/sources.json`). Updates the hubs, `sitemap-insights.xml` and `llms.txt`. Runbook for the scheduled Tavily runs: `docs/news-hub.md`; research via `tools/tavily_client.py` (key injected by the environment proxy), falling back to the Exa and then the Firecrawl MCP tools. Tested by `tests/test_insights_hub.py`. |
| `python3 tools/business_travel_build.py` | Business & Trade Travel pilot (Dec 2026): `/business-travel/`, `/business-travel/olive-oil-sourcing-visits/`, `/experiences/aegean-olive-oil-tours/`, `/destinations/izmir/` from `tools/business_travel_data.py`; adds the "Business & Trade" menu group and an Izmir link to every English page (`<!-- business-nav:begin/end -->`, `<!-- izmir-nav -->`) and an Izmir card on `/destinations/`. DE/PL/CS chrome strips these via `strip_nav()`. No partnerships, prices or capacities are claimed; outside facts are cited on the page. Run `sitemaps.py` and `llms_full_build.py` afterwards. Tested by `tests/test_business_travel_pages.py`. |
| `python3 tools/gsc_content_dec2026.py` | Content for queries ranking 6–30 in the 21 Dec 2026 Search Console export: AV/sound/lighting/stage section and FAQs on `/antalya-event-production/`, Istanbul/Cappadocia/Bodrum incentive section on `/incentive-travel-turkey/`, MICE section on `/destinations/bodrum/`, event production section on `/destinations/cappadocia/` (visible FAQ + FAQPage JSON-LD), and the incentive guide title/link so it stops competing with the service page. Only figures already on the site. Marker-delimited, idempotent. |
| `python3 tools/seo_copy_dec2026.py` | Record of the December 2026 Semrush-led title/description/H1/H2 changes; idempotent. |

## COP31 retired (December 2026)

COP31 ran 9–20 November 2026. All COP31 pages (hub, participant guide, venue,
hotels, event services, news hub and articles, the exhibitor insight) were
removed and 301-redirected to permanent Antalya pages by
`python3 tools/cop31_retire.py` (see `REDIRECTS` there). The same script
replaced the "Antalya / COP31" mega menu with a plain Antalya dropdown
(`<!-- antalya-nav:begin -->`), removed COP31 footer items and sitemap, and
repoints any link that still targets a retired URL. Re-running it is safe.

The page generators and nav patcher for the cluster were deleted with it; some
section ids on the Antalya service pages still start with `cop31-` because
inbound links use them as anchors.


## Visual–text balance

```
python3 tools/visual_enhance.py
```

Adds visual structure without changing copy: original line icons
(`assets/img/icons.svg`) on text cards, question panels for planning Q&A
sections, one own project photo on 16 key pages, an "On this page" list on long
pages, and splits paragraphs over 80 words at a sentence boundary. Fully
generated pages (hotel offers, off-season, transfer prices, Fam Trip, Czech/German,
legal, showcase, calculator) are skipped. Idempotent. Image sources and licences:
`assets/ASSET_SOURCES.md`.


## Site-wide identity, analytics and verification

### Shared footer

```
python3 tools/site_footer.py          # synchronize the footer on all pages
python3 tools/site_footer.py --check  # audit without writing
```

`site_footer.py` owns the five-column navigation and separate registered agency
band. Link labels point to existing category pages; identity and contact values
come from `site_config.py`. It updates only the footer, preserving page content,
metadata and scripts. `site_seo.py` and `cop31_nav.py` use the same renderer, and generated pages
inherit it from the event-production reference page.

```
python3 tools/site_seo.py
```

Reads `tools/site_config.py` and applies to every page:

- **One canonical Organization + WebSite `@graph`** with a stable `@id`
  (`/#organization`). This replaced three different Organization names that
  previously appeared on a handful of pages and none on the rest. Google's
  Knowledge Graph and AI answer engines resolve an entity by consistent naming
  plus a stable `@id`; competing variants split one business into several weak
  entities. Per-page `Service`/`WebPage` schema references that `@id` rather
  than restating the organisation.
- **Consent-controlled GA4 or GTM**: a first-party loader receives configured IDs; Google tags are requested only after analytics acceptance. Refusal leaves the site and form usable. Advertising consent stays denied.
- **Search Console / Bing verification tags**, when tokens are set.

`trackEvent` in `assets/js/main.js` and `calculator.js` delegates to the
consent-aware dispatcher in `privacy.js`. No events are queued before consent.
Optional proposal-attribution storage is gated too; calculator session state
remains available as a requested feature. Every footer includes Cookie Settings.

## Privacy, cookies and website terms

```
python3 tools/legal_pages.py
python3 tools/site_seo.py
```

`legal_pages.py` renders the three legal pages using the registered agency and
company identity in `site_config.py`. Review the text when providers, contracts,
processing purposes or retention practices change. The explicit review date
must only change after an actual review. Provider contracts and international
transfer arrangements require account-level verification; publishing a policy
does not establish those arrangements. The proposal form links the privacy
notice without bundling the enquiry with marketing permission.

Note that the CSP in `_headers` and `vercel.json` explicitly allows
`googletagmanager.com` and the `google-analytics.com` endpoints. Without those
allowances the analytics beacon is blocked silently — the tag appears installed
and no data arrives.

## Sitemaps

```
python3 tools/sitemaps.py          # rewrite with fresh lastmod
python3 tools/sitemaps.py --check  # audit only; non-zero exit on a problem
```

Verifies that every indexable page appears in exactly one sitemap and that no
sitemap lists a noindex or missing page — both are Search Console errors — then
stamps `<lastmod>` from each file's last git commit date. The dates are taken
from git rather than invented, because a `lastmod` that is always "today"
teaches Google to ignore the signal.

## Order of operations

`cop31_build.py` regenerates COP31 pages from scratch, so it re-runs
`cop31_nav.py` and `site_seo.py` afterwards automatically. After any content
change, run `tools/sitemaps.py` last so `lastmod` reflects the final state.

## Antalya transfer prices

```
python3 tools/transfer_prices_build.py
```

Every transfer price on the site comes from `tools/transfer_prices.py`: vehicles,
the three services (airport one way, daily shuttle, full-day vehicle with
driver), what each includes, extra hours/kilometres and the disclaimer. Prices
are per vehicle in EUR — never per person.

To change a price, edit `transfer_prices.py`, bump `PRICES_REVIEWED`, then run
the script. It rewrites `/antalya-transfer-prices/` and refreshes the
`<!-- transfer-prices:NAME:begin/end -->` blocks on `/event-costs/`,
`/services/transportation-logistics/`, `/cop31-antalya-airport-transfer/`,
`/cop31-private-transfers/` and `/cop31-antalya-transport/` (see `TARGETS`).
`transfer_pricing.py` renders the fragments; the COP31 page sources include the
same blocks so a full `cop31_build.py` keeps them.

The script deliberately does not regenerate the COP31 cluster: several of those
pages were edited directly after generation, and a full rebuild would revert
those edits. Run `tools/sitemaps.py` afterwards for fresh `lastmod` dates.

## Production showcase

```
python3 tools/production_showcase_build.py
```

`tools/production_showcase_data.py` lists the categories and every showcase
photo (file name, category, alt text, caption). The script writes
`/production-showcase/` and refreshes the homepage "What We Build" section
between `<!-- production-showcase:begin/end -->` in `index.html`.

To add a photo: save it as `assets/img/showcase/<descriptive-name>.webp` (about
1024 px wide) plus a `-640.webp` copy, add a `PHOTOS` entry, and run the script.
Use English, descriptive file names, and alt text that describes what is
visible. Name a city only when the venue or campaign confirms it; otherwise say
Türkiye. `HOMEPAGE` picks the six homepage cards; the first one is the large
card.

## Off-season hub

```
python3 tools/off_season_build.py
```

`tools/off_season_data.py` holds the destinations, their off-peak windows, the
season label and last-updated date. The script writes
`/off-season-events-turkey/`, `/off-season-events-turkey/belek/`,
`/off-season-events-turkey/antalya/`, `/off-season-events-turkey/istanbul/` and
`/off-season-events-turkey/bodrum/` and `/off-season-events-turkey/cappadocia/` and rewrites
the pop-up's `OFFPEAK` block in `assets/js/main.js` between
`/* offseason-data:begin/end */`, so the pop-up, the hub table and the pages
cannot drift apart.

**Saving claim rule:** a percentage is published only when `QUOTE_COMPARISONS`
contains real like-for-like quotes (same scope, group size and nights; one
off-peak, one peak). While it is empty every page and the pop-up use the
percentage-free message. No saving is derived from the event-costs reference
ranges.

To add a destination page: set its `page` in `DESTINATIONS`, add a render
function modelled on `render_belek()` with its own content, and list it in
`sitemap-destinations.xml`.

## Market pages (UK agencies, German)

```
python3 tools/market_pages_build.py
```

Writes `/dmc-turkey-uk-agencies/` (English) and `/de/dmc-tuerkei/` (German,
`lang="de"`). Only facts that already exist on the site are used. The German page is
linked with hreflang (de / en / x-default) to `/dmc-turkey/`, which carries the
reciprocal tags. Have a native speaker review the German copy before promoting it.

Form and success-modal copy is English by default; a form can override it with a JSON
object in `data-i18n` (keys in `FORM_TEXT_DEFAULTS`, `assets/js/main.js`). The German page
uses this for the button states, validation/error messages, the modal and the WhatsApp message.

The German page also has a translated header and footer (`CHROME_DE` in the generator) and a
German cookie banner (`assets/js/privacy.js`, chosen by `<html lang="de">`). `tools/site_footer.py`,
`tools/cop31_nav.py` and `tools/site_seo.py` skip the chrome of `lang="de"` pages, so re-running
them will not overwrite it. Adding a nav item means adding its German label to `CHROME_DE`.

## Homepage reference cards

The Selected Works cards on `index.html` show category, venue, city and a scope line
(`work-card__services`). Participant numbers, outcomes and client quotes are not stored
anywhere in the repository; add them as a short `<p class="work-card__scale">` line (and
quote text on the project page) only once the client has approved them.

## Agency Fam Trip 2027 campaign (Europe + US)

Disabled by default. Settings live in `campaign/uk-fam-trip.json` (one file; the file name is kept for
history); after editing run `python3 tools/fam_trip_build.py && python3 tools/sitemaps.py`.

| Launch variable | JSON key | Default |
| --- | --- | --- |
| `CAMPAIGN_ENABLED` | `enabled` | `false` |
| `CAMPAIGN_NAME` | `campaignName` | `uk_fam_trip_2027` (kept so existing Formspree/GA4 reporting stays comparable) |
| `TARGET_COUNTRIES` | `targetCountries` | GB IE DE AT CH NL BE LU PL FR SE NO DK FI US |
| `POPUP_DELAY_MS` | `popupDelayMs` | `15000` |
| `POPUP_SCROLL_THRESHOLD` | `popupScrollThreshold` | `50` |
| `DISMISSAL_DAYS` | `dismissalDays` | `7` |
| `CAMPAIGN_PERIOD` | `campaignPeriod` | `January–March 2027 (proposed)` |
| `APPLICATION_STATUS` | `applicationStatus` | `Register Interest` |
| (Formspree form URL) | `formspreeEndpoint` | `https://formspree.io/f/mqpelgrv` |

* **Pop-up** (`assets/js/fam-trip-campaign.js`, loaded by `main.js` on every page): visitors from the target
  countries only, after a cookie choice, 15 s or 50% scroll, once per session, 7-day suppression after
  dismissal, permanent after an application, never on the landing page, COP31 pages, quotation/contact
  pages or while a field has focus. Pop-up is English, CTA "Register Your Interest".
* **Geo**: `/api/geo` returns Vercel's `x-vercel-ip-country` and `x-vercel-ip-timezone`. Unknown country =
  no automatic pop-up; the generic headline is shown on the landing page.
* **Bot / VPN / data-centre filtering is best-effort.** Filters in place: server-side bot user-agent list,
  `navigator.webdriver` and headless/bot user agents, and an IP-timezone vs browser-timezone continent
  mismatch (typical for VPNs). Vercel does not expose ASN/data-centre data, so data-centre IPs that
  present a normal browser cannot be recognised here. For stronger filtering enable Vercel Firewall /
  BotID (or put the site behind Cloudflare with bot score + ASN rules) and keep the same client logic.
* **Dynamic headline**: the pop-up title and the invitation line under the landing H1 read "Exclusive Invitation
  for [UK/Irish/German/…] MICE Agencies" (adjectives in `ADJECTIVE` in the JS), with the fixed sub-line
  "Experience Antalya & Belek in 2027. Discover Your Local DMC Partner." The server-rendered HTML is identical for
  everybody: title and H1 "Antalya & Belek Fam Trip 2027 for MICE Agencies", generic invitation line
  "Exclusive MICE Agency Fam Trip Invitation", canonical. Only that one line is swapped client-side, so there are no
  per-country indexable pages. Unknown/untargeted/suspect geo = generic line. The "Your Fam Trip at a Glance"
  panel under the hero shows "Proposed period: <campaignPeriod without '(proposed)'>", 3 nights, Antalya & Belek,
  MICE agencies, the proposed-hosted / flights-by-participants lines and the written-confirmation note. The form
  section's lede uses the same period text ("Proposed period: January–March 2027."), so "proposed" is never printed
  twice (`period_label()` in `fam_trip_build.py`).
* **Landing page photos** (`campaign/fam-trip-images.json`): 6 distinct photos (2 hero, 4 Why Join cards); the 4-stage
  programme timeline uses one icon system, no photos. Three photos are "illustrative" (resort aerial, meeting room,
  yacht; supplied images, not our projects) and three are "previous" (our MAPFRE / CW Enerji projects). The Local Team
  card is titled "On-the-Ground Operations" because its photo shows event staff at a registration desk, not a team
  portrait. `assets/img/fam-trip/antalya-mice-networking-event*.webp` is a spare (unused) illustrative photo. Every photo shows
  a badge saying which, and a line under "Why Join" states that hotels and venues are not yet confirmed.
  The hero image is the only eager one; the rest are lazy with explicit width/height; cards share one 4:3 box.
  To add or swap a photo: `python3 tools/optimize_fam_trip_images.py SOURCE.png` (writes the WebP pair into
  `assets/img/fam-trip/`), then edit that slot's `src`/`alt`/`width`/`height`/`label`/`pos` and run
  `python3 tools/fam_trip_build.py`. Do not commit original PNGs (they would be served publicly); the first uploads
  are kept in git history (commit `d06e8e1`). Describe only what the photo shows and never name a hotel as part of
  the programme.
* **Landing page** `/agency-fam-trip-2027/` (old `/uk-agency-fam-trip` redirects here): `noindex` and absent
  from the sitemap while disabled.
* **Form**: submits to Formspree with `fetch`; success is shown only after Formspree answers 2xx. Hidden
  fields: `campaign_source`, `lead_status=New`, `submitted_at`, `consent_timestamp`, `landing_page`, UTM
  (only with analytics consent), `marketing_optin_status`, `visitor_country` (IP country, 2-letter code; not
  the same as the user-entered company `country`). Spam control: Formspree honeypot (`_gotcha`),
  a 3-second minimum fill time and Formspree's own filtering.
* **Lead lifecycle** (maintained in Formspree or an exported sheet; no CRM is built):
  New → Qualified → Invited → Confirmed → Attended → RFP → Won.
* **GA4 events**: `fam_popup_view`, `fam_popup_click`, `fam_popup_dismiss`, `fam_landing_view`,
  `fam_form_start`, `fam_form_submit`, `fam_lead_success`, all with `campaign_name` and `visitor_country`
  (no personal data). Register `visitor_country` as an event-scoped custom dimension and mark
  `fam_lead_success` as a key event in GA4 admin (not configured by this repo).
* **Launch checklist**: submit one real test application and check the Formspree dashboard and the
  notification email; set `enabled` to `true`; run the two commands above; confirm hosted arrangements,
  eligibility wording for the broadened audience, privacy wording and the pop-up image licence; verify the
  events in GA4 DebugView and real geo on the Vercel deployment from a few target countries.
* The pop-up/landing image is an owned event photo (`assets/img/mapfre-sigorta-antalya-gala-dinner*.webp`);
  replace it with a licensed Antalya/Belek resort photo when available.

## Fam Trip search pages

```
python3 tools/fam_trip_pages_build.py && python3 tools/sitemaps.py
```

Writes `/antalya-fam-trips/` (permanent service page for agencies that want a fam trip organised) and
`/antalya-fam-trip-2027/` (proposed 2027 programme, eligibility, FAQ). The invitation/application page stays
`/agency-fam-trip-2027/` (`fam_trip_build.py`). Facts only: no dates, hotel names, prices, participant numbers or a
2026 programme (the FAQ states that none is published). Inbound links live in the body of `/incentive-travel-turkey/`,
the Antalya/Belek destination pages, `/agency-partners/`, `/white-label-dmc-turkey/` and the UK page (via
`market_pages_build.py`); `llms.txt` lists all three. Add a 2026 page only if a real 2026 programme exists.

## Czech page (`/cs/dmc-turecko/`)

```
python3 tools/cs_pages_build.py && python3 tools/sitemaps.py
```

Czech copy of the German market page for Czech travel agencies and MICE planners (`cs/dmc-turecko/`), plus Czech
privacy and cookie pages (`cs/zasady-ochrany-osobnich-udaju/`, `cs/zasady-cookies/`, translations in
`tools/cs_legal_text.py`; **legal translation, needs legal/GDPR review**). `/cs` and `/cs/` redirect to the page;
hreflang is cs / de / en / x-default on all three language pages. Header/footer are translated (`CHROME_CS`);
`site_footer.py`, `cop31_nav.py`, `site_seo.py` and `site_header_cta.py` skip `lang="cs"` pages, and the Czech
pages carry no Fam Trip CTA or pop-up (the Czech Republic is not a campaign target country).

* **Form**: same component and endpoint as the German form (`/api/request-proposal`), Czech labels and messages via
  `data-i18n`, plus an optional `phone` field (`+420 ` prefix on focus, cleared if untouched), hidden `locale=cs` and
  `reference` (`CS-YYMMDD-XXXX`), `lead_source="CS / Czech"` (email subject "CS / Czech Lead — company (destination)")
  and `source_page=/cs/dmc-turecko/` (`data-source-page`). The email adds Locale, Reference, Phone and the visitor
  country from `x-vercel-ip-country` (**reporting only, never used for routing**) and a line saying the lead came from
  the Czech page and was offered the Czech WhatsApp number.
* **WhatsApp**: the Czech Business number is chosen by the page's locale, not by IP. It lives only in
  `api/_whatsapp-config.js` (default) and the Vercel env variable `WHATSAPP_NUMBER_CS` (overrides the default); the
  page asks `GET /api/whatsapp?locale=cs`. The thank-you modal button (Czech text, `wa.me` link with the prefilled
  Czech message containing name, company, enquiry summary and the reference) and the floating button
  (`assets/js/cs-whatsapp.js`, loaded only by the Czech page) use it. No number in any HTML/JS/CSS file; if the endpoint
  fails the modal simply shows no WhatsApp block. The main-site and German number (`main.js`) is unchanged. A test
  scans the repository to make sure the Czech number appears nowhere else.
* **Czech copy**: formal "Vy", only facts already on the site, EUR reference ranges shown as "500–750 €", dates as
  `d. M. yyyy`. Have a native speaker review it before promoting the page (as for the German one).

## COP31 news layer

```
python3 tools/cop31_news.py             # hub + articles
python3 tools/cop31_evergreen_link.py   # news -> evergreen loop
```

Both run automatically as part of `cop31_build.py`, in that order — the build
regenerates the guide pages from scratch, so the evergreen linker has to run
after it or its edits are discarded.

`cop31_news_data.py` holds the sources and the articles. The rules it exists to
enforce, in order of importance:

1. **Never reproduce third-party text.** Read the source, extract and verify the
   facts, then write the article fresh. No sentence-level rewriting of someone
   else's copy, no copied headlines — the headline is written from the
   development, not from the source's title.
2. **Every article names its sources**, listed and linked at the foot of the
   page and attributed in the body where a specific claim rests on one.
   `S[...]` marks each source `official` or `media`, which drives the "Official"
   badge; official bodies outrank media for dates, venue, registration,
   programme, transport and accommodation.
3. **Separate fact from interpretation.** `changed` is what was reported;
   `means` is our own operational reading and is rendered under a heading that
   says so. Never let inference read as fact.
4. **No affiliation.** Nothing may imply UNFCCC or COP31-organiser status, and
   the independent-provider disclaimer renders on every article.

Where a figure could not be verified against an official publication — attendance
estimates, the EXPO renovation budget — the articles say that explicitly rather
than repeating a number from secondary coverage.

### Adding an update

Prefer editing an existing article and bumping its `updated` date over creating
a near-duplicate URL; a new URL is only justified by genuinely independent
search intent. One story gets one article however many outlets carry it. Each
article declares the `evergreen` guides it feeds, and the linker points those
guides at the newest article feeding them and refreshes their Last updated date.

## Group hotel offers cluster

`python3 tools/hotel_offers_build.py [--today YYYY-MM-DD]` builds `/group-hotel-offers-turkey/` (hub, `lara/`, `belek/` and one page per hotel) from `tools/hotel_offers_data.py`, and refreshes the managed `<!-- hotel-offers:begin/end -->` link blocks on the home page and related pages. No prices are published. Window status (open / upcoming / closed) is computed from the build date, so rebuild regularly and after every data change, then run `site_seo.py`, `site_footer.py` and `sitemaps.py`. Tests: `tests/test_hotel_offers.py`.

## After COP31 (21 November 2026)

COP31 ended on 20 November. The site does not claim it delivered COP31 work.

| Tool | What it does |
|---|---|
| `cop31_live_banner.py --remove` | Removed the live-period strip. |
| `cop31_post_event.py` (+ `cop31_post_event_copy.py`) | Moved the five COP31 service pages to permanent Antalya URLs (`/antalya-event-production/`, `/exhibition-stands-antalya/`, `/event-staff-antalya/`, `/antalya-airport-transfers-group-transport/`, `/last-minute-event-services-antalya/`), rewrote their COP31 copy, regenerated FAQ JSON-LD, relinked the site and tools, and added 301s. Refuses to finish if a moved page still mentions COP31. Safe to re-run. |
| `cop31_archive_note.py` | "COP31 took place… kept as an archive" note under the H1 of every remaining COP31 page. |
| `cop31_sitewide_after.py` | Past tense and no COP31 service claims on evergreen pages (Antalya, DMC Turkey, corporate events, events, request form). |
| `cop31_nav.py` / `site_footer.py` | Menu and footer now lead with Antalya event services; COP31 pages sit in a "COP31 2026 Archive" column. |

## Sprint 1 — internal links and quick wins (24 November 2026)

| Tool | What it does |
|---|---|
| `related_guides.py` | "Planning Guides" block (3–6 guide links) after the FAQ on 28 service, destination and Antalya pages. Idempotent. |
| `gsc_quickwins.py` | Titles and headings for queries already ranking 10–30 (Antalya AV rental, Bodrum incentive, Turkey incentive travel). |
| `site_footer.py` | New "Planning Guides" column; Deutsch · Čeština · Polski · Türkçe links in the brand column. |
| `legal_pages.py` | Privacy notice covers Calendly and Google Meet and UK/EU GDPR rights; review date is per notice. |

## Sprint 2 — FAQs, conference organizer, corporate events (30 November 2026)

| Tool | What it does |
|---|---|
| `aeo_faqs.py` (`HUBS`) | FAQ + FAQPage JSON-LD on request-proposal, contact, event-cost-calculator, selected-works, events, guides and insights. Answers restate what those pages, the contact page or the terms already say. |
| `sprint2_pages.py` | Meetings & Conferences retitled for "conference organizer turkey" (keyword_map owner) with a by-destination section; corporate events gets by-destination and by-sector sections; two FAQ items each. |
| Reply promise | One promise site-wide: "We reply within 1 business day" (EN), "innerhalb eines Werktags" (DE), "do 1 pracovního dne" (CS); itemised proposal in 3–5 business days. |

## Sprint 3 — industry pages and sector filter (7 December 2026)

| Tool | What it does |
|---|---|
| `industry_data.py` | Sector of every Selected Works project, and the copy for the four sector pages (facts from project pages, destination capacities and `/event-costs/` only). |
| `industry_pages_build.py` | Builds `/industries/` and four sector pages (banking & insurance, automotive & industry, healthcare & pharma, technology & telecom). Full builder; excluded from `site_cta.py` and `visual_enhance.py`. |
| `works_sector_filter.py` | `data-sector` on every `/selected-works/` card, a "By sector" filter row, and an industry link on project pages in those four sectors. |

## Sprint 4 — planning guides and 2027 calendar (7 December 2026)

| Tool | What it does |
|---|---|
| `guides_data.py` / `guides_build.py` | `/guides/corporate-retreats-team-building-turkey/` (EN peer of `/pl/wyjazdy-integracyjne-turcja/`) and `/guides/antalya-conference-venues/`. Full builder; figures only from published pages. Excluded from `site_cta.py` and `visual_enhance.py`. |
| `events_next_edition.py` | 2027 cards on `/events/` and a "Next edition" line on the 2026 show pages, from `guides_data.SHOWS_2027` (dates checked on organisers' sites; unannounced = "not yet announced"). |
| `site_cta.py` / `visual_enhance.py` | Skip insight articles rebuilt by `insights_build.py`. |

## Sprint 5 — project pages and testimonials (11 December 2026)

| Tool / file | What it does |
|---|---|
| `selected_works_enrich.py` | FAQ dates now read "On 05–07 March 2024" / "In May 2026" instead of ISO dates; a venue that repeats the district is no longer printed twice. |
| `content/selected-works-outcomes.csv` + `selected_works_outcomes.py` | The business fills guests, countries, nights, an outcome note and (with written permission) a client quote; the tool adds an "Outcome" section only for filled rows. Empty rows add nothing. |
| `docs/review-request-kit.md` | EN/TR email templates to ask past clients for results, a quote and a Google review, plus how to record replies in the CSV. Nothing is sent automatically. |
