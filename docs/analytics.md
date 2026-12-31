# GA4 analytics: events and property settings

GA4 property **DMC Turkey Partner** (`553404475`, measurement ID in `tools/site_config.py`).
Analytics loads only after the visitor accepts it (`assets/js/privacy.js`) and only on
`dmcturkeypartner.com` / `www.dmcturkeypartner.com`.

## Özet (Türkçe)

- **Ana dönüşüm tek olay:** `generate_lead`. Teklif formu, Fam Trip formu ve maliyet hesaplayıcısının e-posta formu bunu gönderir; `lead_type` hangisinin olduğunu söyler.
- **İkincil dönüşümler:** `whatsapp_click`, `phone_click`, `email_click`, `book_partner_call_click`.
- **Diğer olaylar ölçüm içindir, dönüşüm değildir:** `page_view`, `form_start`, `proposal_form_view` gibi olaylar dönüşüm olarak işaretlenmemelidir.
- **Dil karşılaştırması:** her olay `page_language` (en, de, pl, tr, cs) taşır.

## Key events (mark these in GA4, and only these)

| Event | When | Main parameters |
|---|---|---|
| `generate_lead` | A lead form was accepted by the server | `lead_type` (`proposal_form`, `fam_trip`, `estimate_email`), `form_source`, `lead_source`, `service_interest`, `page_path` |
| `whatsapp_click` | Any WhatsApp link | `href`, `page_path` |
| `phone_click` | Any `tel:` link | `page_path` |
| `email_click` | Any `mailto:` link | `page_path` |
| `book_partner_call_click` | Partner-call (Calendly) button | `page_path` |

## Funnel and engagement events (not key events)

| Area | Events |
|---|---|
| Proposal form | `request_proposal_click`, `proposal_form_view`, `form_start`, `proposal_form_submit`, `proposal_form_error`, `success_modal_view`, `success_modal_close`, `whatsapp_click_after_lead` |
| Cost calculator | `calculator_view`, `calculator_started`, `calculator_completed`, `calculator_refined`, `calculator_proposal_clicked`, `calculator_email_submit`, `calculator_email_error`, … |
| Event cost pages | `event_cost_page_view`, `event_cost_scenario_view`, `event_cost_calculator_cta_click` |
| Fam Trip campaign | `fam_landing_view`, `fam_header_click`, `fam_popup_view`, `fam_popup_click`, `fam_popup_dismiss`, `fam_form_start`, `fam_form_submit`, `fam_lead_success` |
| Other | `offpeak_popup_*`, `selected_works_filter_use`, `calendar_filter_use` |

## Parameter rules (enforced in `privacy.js`)

GA4 reads event parameters named `source`, `medium`, `campaign`, `term`, `content`,
`utm_*` and `campaign_*` as traffic-source fields: sending them with an event
overwrites the session's source. That is why sessions appeared as "Unassigned" with
sources such as `/cs/dmc-turecko/` or `venue-sourcing`. `dmcPrivacy.trackEvent` renames
them before sending: `source` → `form_source`, `campaign` → `form_campaign`,
`utm_source` → `lead_utm_source`, `campaign_name` → `promo_name`, and so on. The
landing page's own UTM parameters are still read by GA4 from the URL as usual.
Tested by `tests/test_analytics.py`.

## Property settings to change in GA4 (Admin) — done by the owner

1. **Admin → Events / Key events:**
   - unmark `page_view`, `session_start`, `first_visit`, `proposal_form_view`, `form_start`, `request_proposal_click`, `click`, `event_cost_scenario_view` and `event_cost_calculator_cta_click`;
   - mark `generate_lead`, `whatsapp_click`, `phone_click`, `email_click` and `book_partner_call_click`.
2. **Admin → Property details:**
   - set the time zone to Europe/Istanbul (currently America/Los_Angeles);
   - set the currency to EUR (currently USD).
3. **Admin → Custom definitions:** create event-scoped custom dimensions for `page_language`, `lead_type`, `form_source`, `lead_source` and `service_interest`.
4. **Admin → Data streams → Configure tag settings → List unwanted referrals:** add `resend.com`, `vercel.com` and `calendly.com`.
5. **Admin → Data retention:** set it to 14 months (the default is 2).
6. Optional: **Admin → Data filters → Internal traffic**, to exclude the office IP.
