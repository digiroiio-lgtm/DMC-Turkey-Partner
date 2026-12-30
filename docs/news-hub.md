# News Hub — runbook

## Özet (Türkçe)

Sektör haberleri Tavily ile taranır (Tavily limitteyse Exa, o da çalışmazsa Firecrawl ile); rakamlar kaynağına kilitlenir; DMC Turkey
Partner'a özgü bir analiz/rehber yazılır (önce İngilizce, sonra Almanca); site
araçlarıyla sayfa üretilir, testler çalışır ve **taslak PR** açılır. Yayına
almak = PR'ı birleştirmek (insan onayı). Hiçbir şey otomatik yayınlanmaz.

| Takvim | Ne üretir |
| --- | --- |
| Haftalık (Salı) | 1 haber analizi (EN + DE + PL + TR) — son 7 günün en önemli gelişmesi |
| Aylık (ayın 2'si) | 1 veri rehberi (EN + DE + PL + TR) — resmi aylık turizm verisi + eski yazılardaki rakamların kontrolü |
| Günlük | Kullanılmıyor: günlük yapay zekâ yazısı "ince içerik" riski taşır; tarama haftalık çalışmanın içinde yapılır |

---

The rest of this file is the instruction set for the scheduled runs.

## Files

| Path | Role |
| --- | --- |
| `content/news-hub/sources.json` | Allowed / blocked source domains, research themes and queries, cadence |
| `content/insights/*.json` | One spec per article per language (`key` pairs translations) |
| `tools/insights_build.py` | Validates (fact lock) and renders specs; updates hubs, `sitemap-insights.xml`, `llms.txt` |
| `tests/test_insights_hub.py` | Enforces the rules below |

## Research tools

Try them in this order:

1. **Tavily** – `tools/tavily_client.py` (`search`, `extract`, `theme <id>`), or the
   Tavily MCP tools (`tavily_search`, `tavily_extract`) when the session has them.
   The environment's network proxy adds the API key for `api.tavily.com`; never
   write a key into the repository.
2. **Exa** – if Tavily fails (HTTP 432 plan limit, 401, network error), use the Exa
   MCP tools: `web_search_exa` to find stories and `web_fetch_exa` to read every
   source page. At most about 40 calls per run; never start `agent_run`.
   `tavily_client.py` exits with code 3 and says so when the plan limit is hit.
3. **Firecrawl** – if Exa also fails (out of credit, 402/429, tools missing), use
   the Firecrawl MCP tools: `firecrawl_search` to find stories (`lane: "instant"`,
   `sources: ["web", "news"]`, a query per theme with `site:` or
   `includeDomains` from the `allowed` list, and `tbs: "qdr:w"` for the last
   week, `qdr:m` for the monthly run) and `firecrawl_scrape` (markdown) to read
   every source page. Same budget: at most about 40 calls per run. Never use the
   paid extras: `firecrawl_batch_*`, `alexandria_library_read`,
   `people_company_*`, or the default `ultra` search lane.
4. If none of the three works, publish nothing and say which tools failed.

The rules below apply to every tool. A search snippet, Exa highlight or
Firecrawl description is never a source: read the page itself (`tavily_extract`,
`web_fetch_exa` or `firecrawl_scrape`). Say in the pull request which tool the
run used.

## Rules (non-negotiable)

1. **Figures are fact-locked.** Every number from outside the site is a `facts`
   entry (`value`, `claim`, `source`) and appears in prose only as `{{fact_id}}`.
   Other digits are allowed only for years and `own_figures` that are already
   published on this site (e.g. `€500–750`). Write "five-star", not "5-star".
2. **Confirm every figure on the source page itself** with `tavily_extract`
   (or `web_fetch_exa` / `firecrawl_scrape` when the run uses the fallback).
   A search snippet is not a source. If the page cannot be read, drop the figure.
3. **Sources only from `allowed` domains**; never social media, forums or
   competitor DMC sites. Prefer the primary source (ministry, TurkStat, airport
   operator) over a report about it.
4. **Original work, not rewriting.** Each article adds our own angle: what the
   news means for group, MICE and incentive planners in Türkiye, linked to our
   published services and reference ranges. No copied sentences; short quotes
   only, attributed.
5. **No personal data.** Do not name private individuals or the people behind
   buyer/partner "intent" signals; write about trends and topics only.
6. **No forecasts or promises** presented as fact; label possibilities as such.
7. **Never merge, never push to `main`.** Open a draft pull request.
8. If nothing newsworthy and verifiable came out, publish nothing and say so in
   the run summary. A skipped week is better than a thin article.

## Weekly run (news analysis)

1. Read this file, `content/news-hub/sources.json` and the existing
   `content/insights/*.json` (do not repeat a topic from the last 8 weeks).
2. Research: for each theme in `sources.json`, run its queries with
   `tavily_search` (`time_range: "week"`, `exclude_domains`: the blocked list,
   `include_published_date: true`). Replace `{year}`, `{next_year}`, `{month}`.
   With a fallback tool, run the same queries with its search (see Research tools).
   Retry thin themes with `include_domains` set to the allowed list.
3. Choose **one** story that a group/MICE buyer for Türkiye would care about
   (arrivals data, new air routes to AYT/IST/BJV, hotel or venue openings,
   congress news, travel advice changes, buyer-trend reports).
4. Read the sources with `tavily_extract` (or the fallback tool's page reader);
   record each figure as a fact.
5. Write the English spec (`content/insights/YYYY-MM-<topic>-en.json`):
   type `News Analysis`; 600–1,100 words; title ≤ 65 characters; description
   70–160 characters; H2s that use the search terms a buyer would type;
   sections: headline figures → context → *What this means for group and MICE
   planning* → practical steps; 2–4 FAQs; `related` links to the matching
   service pages (buyer intent) — the page footer adds the agency-partner link
   (partner intent).
6. Write the German spec with the same `key` (`lang: "de"`, German slug,
   German number formats in `facts[*].value`, links to `/de/` pages).
   Then the Polish spec, same `key` (`lang: "pl"`, Polish slug, type
   `Analiza`, Polish number formats such as `5,4 mln`, `5,2%`, `933 165`,
   `51,3 mld USD`, Polish month names in source dates, links to `/pl/` pages,
   e.g. `/pl/dmc-turcja/`, `/pl/mice-turcja/`). Articles go to `/pl/analizy/…`
   and are listed on `/pl/dmc-turcja/`.
   Then the Turkish spec, same `key` (`lang: "tr"`, Turkish slug, type
   `Analiz`, Turkish number formats such as `5,4 milyon`, `%5,2`,
   `51,3 milyar dolar`, Turkish month names in source dates (`16 Aralık 2026`),
   links to `/tr/` pages, e.g. `/tr/dmc-turkiye/`,
   `/tr/kongre-ve-toplanti-organizasyonu/`). Write numbers that are not facts
   as words (`ilk on beş`). Articles go to `/tr/analizler/…` and are listed on
   `/tr/dmc-turkiye/`.
7. Build and check:
   ```
   python3 tools/insights_build.py --check
   python3 tools/insights_build.py
   python3 tools/sitemaps.py
   python3 tools/llms_full_build.py
   python3 tools/seo_audit.py
   cd tests && python3 -m unittest test_insights_hub test_seo_structure test_german_pages test_polish_pages test_turkish_pages
   ```
8. Branch `claude/news-hub-YYYY-MM-DD` from `main`, commit, push, open a
   **draft** PR titled `News hub: <headline>` with a table of every fact, its
   value and its source URL, so the reviewer can check them in one place.

## Monthly run (data guide)

As the weekly run, plus:

- Topic: the latest official monthly figures (Ministry of Culture and Tourism
  arrivals, TurkStat, DHMİ airport traffic) turned into a guide for planners:
  source markets, Antalya/Istanbul/Muğla volumes, seasonality, what to book when.
  Type `Data Guide`.
- Review older specs: if a newer official figure supersedes a fact, add the
  new fact and source, adjust the text, and set `updated` to today. Never
  silently change a published number.

## Adding a language

Add an entry to `LANGS` and `HUB_MARKERS` in `tools/insights_build.py`
(chrome template, path prefix, breadcrumbs, labels), then write specs with
that `lang`. Czech (`cs`) is the next candidate; its chrome is
`cs/dmc-turecko/index.html`.
