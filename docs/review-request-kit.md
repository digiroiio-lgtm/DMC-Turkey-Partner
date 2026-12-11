# Review & testimonial request kit

This kit collects verified results and quotes from past clients. Those results feed the Outcome sections on the
Selected Works pages and build Google reviews.

Nothing here is sent automatically. Send the emails yourself, from your own inbox, to people you have worked with.

## 1. Before you send

- [ ] Google Business Profile review link: GBP → "Ask for reviews" → copy the link → paste it in place of `{{REVIEW_LINK}}`.
- [ ] Pick the client and the project page, e.g. `https://dmcturkeypartner.com/selected-works/bellona-dealer-meeting/`.
- [ ] Only write to the contact who actually ran the project with you.

## 2. Email (English)

**Subject:** A quick favour about {{PROJECT_NAME}}

> Dear {{FIRST_NAME}},
>
> Thank you again for trusting us with {{PROJECT_NAME}} in {{DESTINATION}}. We are updating our project pages and
> would value two minutes of your time:
>
> 1. **The numbers:** roughly how many guests attended, from how many countries, and how many nights?
> 2. **One or two sentences** on how the event went for you. May we quote you on our website with your name and
>    role? (Yes / No / Yes, without my name)
> 3. If you are happy to, a short Google review helps other planners find us: {{REVIEW_LINK}}
>
> Thank you — and we would be glad to help with your next programme in Türkiye.
>
> Kind regards,
> {{YOUR_NAME}} · DMC Turkey Partner

## 3. E-posta (Türkçe)

**Konu:** {{PROJECT_NAME}} hakkında kısa bir rica

> Sayın {{FIRST_NAME}},
>
> {{DESTINATION}}'daki {{PROJECT_NAME}} için bize güvendiğiniz için tekrar teşekkür ederiz. Proje sayfalarımızı
> güncelliyoruz ve iki dakikanızı rica ediyoruz:
>
> 1. **Rakamlar:** Yaklaşık kaç misafir, kaç ülkeden katıldı ve kaç gece sürdü?
> 2. Etkinliğin sizin için nasıl geçtiğine dair **bir-iki cümle**. Adınız ve unvanınızla web sitemizde alıntılamamıza
>    izin verir misiniz? (Evet / Hayır / Evet, ama isimsiz)
> 3. Uygun görürseniz kısa bir Google yorumu, diğer planlamacıların bizi bulmasına yardımcı olur: {{REVIEW_LINK}}
>
> Teşekkür eder, bir sonraki programınızda da yanınızda olmaktan memnuniyet duyarız.
>
> Saygılarımızla,
> {{YOUR_NAME}} · DMC Turkey Partner

## 4. When a reply comes in

1. Open `content/selected-works-outcomes.csv` and fill the project's row:

   | Column | Example |
   |---|---|
   | `guests` | `220` |
   | `countries` | `6` |
   | `nights` | `3` |
   | `outcome_note` | `Dealer network from six countries; awards gala on the final night.` |
   | `quote` | `Everything ran to the minute.` |
   | `quote_name_role` | `Ayşe Yılmaz, Marketing Director, Bellona` |
   | `quote_permission` | `yes` (only with written permission; otherwise `no` and the quote is not published) |

2. Run the tool: `python3 tools/selected_works_outcomes.py`. It adds an "Outcome" section to that project's page.
3. Open a PR, check that CI is green, then merge.

## 5. Rules

- Only publish what the client wrote, and only with permission. Never estimate or round up numbers.
- Do not offer incentives or discounts in exchange for Google reviews; this is against Google's policies.
- Follow up at most once, after one week.
