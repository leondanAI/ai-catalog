# AItoolFit — Project Instructions for Claude Code

## Core Idea
AItoolFit is NOT a catalog. It is a task-based AI tool finder.

The core problem: there are tens of thousands of AI tools, hundreds added every day. Finding the right one for a specific task wastes hours — registration, tutorials, wrong turns, starting over.

The core solution: describe your task in plain language → get 3 curated AI tools that actually fit, with explanation of why each one works for that specific task.

This positioning is the foundation of every product and content decision. When in doubt, ask: "does this help the user find the right tool faster?" If yes — do it. If not — skip it.

---

## What We Measure
- Number of prompt submissions on the main page (primary metric)
- Click-throughs on affiliate/tool links (Visit → buttons)
- Time to first result after prompt submission

---

## Monetization Direction
- Affiliate links (primary)
- Sponsorships (secondary)
- No paid placements in recommendations — recommendations are always ranked by relevance and community ratings only

---

## Tech Stack
- Frontend: Static HTML + CSS + JS (no framework)
- Backend: Supabase (PostgreSQL)
- AI recommendations: Cloudflare Workers → Anthropic Claude API
- Hosting: GitHub Pages / static deployment
- Analytics: Google Analytics 4

---

## Languages
Site runs in 8 active languages. Every content update MUST be applied to ALL 8:
- 🇬🇧 EN — primary, always first
- 🇪🇸 ES — Spanish
- 🇩🇪 DE — German
- 🇷🇺 RU — Russian
- 🇺🇦 UA — Ukrainian
- 🇮🇱 HE — Hebrew (RTL — ensure dir="rtl" on html tag)
- 🇫🇷 FR — French (activated 2026-05-04)
- 🇧🇷 PT — Portuguese (activated 2026-05-04)

**Rule:** never update EN only. If content changes in EN, translate and update all 7 other active languages in the same operation.

---

## Supabase Database — 10 tables

### 1. tools (PK: slug + lang)
134 tools × 8 languages (Dec 2026), 17 categories. What stays: the strongest in each category by
number of users and by user reviews — reasons, numbers and the reserve list are in
`scripts/category_order.md`. Full review once a quarter (last: 2026-12-28).

| Field | Type | Notes |
|---|---|---|
| slug | text | URL identifier, lowercase-hyphenated |
| lang | text | en, ru, es, fr, pt, de, ua, he |
| name | text | Tool display name |
| url | text | Official tool URL |
| domain | text | domain.com (for favicon) |
| category | text | category slug |
| badge | text | free / freemium / paid |
| users | text | "200M+" display string |
| best_for | text | Short use case tag |
| description | text | Short (1-2 sentences, shown in cards) |
| description_long | text | Full review (plain text, no markdown) |
| pros | TEXT[] | Array of advantages |
| cons | TEXT[] | Array of disadvantages |
| rating | numeric | Aggregate rating |
| also_consider | TEXT[] | Related tool slugs |
| choose_if | JSONB | Array of strings — "Choose X if…" block on the tool page |
| faq | JSONB | Array of {q, a} — FAQ block on the tool page |
| published | boolean | true = visible in catalog |
| last_updated | date | Date the card's facts were last verified |
| created_at | timestamp | |

**`choose_if` and `faq` are translated per language and carry facts** — model
versions, prices, competitor names. A content update that touches versions or
pricing must update them too, not just `description` / `description_long` /
`pros`. They are rendered into the static tool pages, so stale claims there are
indexed like any other text.

**A tool's facts live in five places, not one.** When a version, name or price
changes, check all of them:
1. `tools` table — card fields above.
2. `scripts/seo_all_languages.json` (then `seo_fr_pt.json`, `seo_missing_tools.json`) —
   `<title>` and meta description per tool and language. The first file that has
   the slug wins.
3. `comparisons` table — `tool_a`/`tool_b` display names, `choose_a`/`choose_b`,
   `faq` on every comparison that includes the tool.
4. `COMPARISONS` list hardcoded in `scripts/generate-compare-pages.py` — which
   slug each comparison page uses.
5. `pricing` table (via `scripts/drafts/prices/prices.json`) — plans and prices on
   /ai-pricing.html; a price change also gets a `history` entry.

### 2. news (PK: id)
| Field | Type |
|---|---|
| id, slug, lang | identifiers |
| category, cat_label, cat_color | categorization |
| source, date | metadata |
| title, summary | content |
| image_url, published | display |

### 3. comments (PK: id)
| Field | Type |
|---|---|
| id, tool_slug | identifiers |
| author_name, author_email | user info |
| content | text |
| rating | 1-5 |
| approved | boolean — must be true to show |
| created_at | timestamp |

There is no `status` column. `admin-comments.html` moderates by `approved`: false =
Pending, true = Approved, Reject = delete the row (only while unapproved). Ids 3–39
are seeded placeholder reviews (`seed-reviews.sql`): the page hides them and they
must never be published.

### 4. subscribers (PK: email)
| Field | Type |
|---|---|
| email, name | user info |
| topics | JSONB |
| lang | language preference |

### 5. comparisons (UNIQUE: slug + lang)
| Field | Type |
|---|---|
| id, slug, lang | identifiers |
| tool_a, tool_b | display names |
| tool_a_slug, tool_b_slug | slugs for linking |
| tool_a_url, tool_b_url | external URLs |
| title, meta_desc | SEO fields |
| intro | text |
| table_data | JSONB — comparison table rows |
| best_a, best_b | use case text |
| verdict_a, verdict_b | verdict text |

### 6. tool_translations (LEGACY)
Data migrated into `tools` table by lang. Do not write new data here.

### 8. ai_for (PK: slug + lang) — section «AI for…» (/ai-for/<slug>.html)
One row per task and language: `grp`, `sort`, `title` (H1, search phrasing — RU
«Нейросеть для…»), `tile`, `meta_desc`, `answer` (with `<b>` around tool names),
`picks` JSONB [{slug,label,why}], `choose` JSONB [{icon,text,slug}], `steps`,
`faq`, `also`, `compare`, `query` (finder prefill), `image_url`.
**Task text never contains prices, versions, dates or user counts** — those come
from `tools` at build time (`ai_for.py` refuses them), so pages stay fresh when
cards change. The «free?» FAQ is built from `badge`. If a picked tool is
unpublished, `generate-ai-for-pages.py` stops: revise the task. Brief for new
tasks: `scripts/ai_for_brief.json`; covers: ElevenLabs brand kit «AItoolFit»,
`media/ai-for/<slug>.jpg/.webp`.

### 9. categories (PK: slug + lang) — category pages (/best/<slug>.html)
`h1` (search phrasing — RU «Лучшие нейросети для …»), `meta_desc`, `intro`, `sort`.
Same rule as ai_for: no prices, versions, dates or numbers (`categories.py` refuses
them). The tool list (in `category_order.json` order = popularity), «which are free»
FAQ, comparisons and AI-for links are built from the DB by
`generate-category-pages.py`. Category display names stay in `js/i18n.js` (`cat.*`).
The catalog filter `directory.html?cat=` is JS-only and disallowed in robots.txt —
all category links (footer, breadcrumbs, homepage tiles) point to `/best/`.

### 10. pricing (PK: slug) — page «AI subscription prices» (/ai-pricing.html)
One row per tool, not per language (prices are the same everywhere): `plans` JSONB
[{name, usd, unit: mo|user_mo|sec|mtok|usage, annual_usd?, from?, cur?, usage?, note?}], `history`
JSONB [{date, plan, old, new, source_url}] — only vendor changes with the vendor's date and
link, never our own corrections; `source_url` (vendor pricing page), `checked`, `sort`.
Source of truth: `scripts/drafts/prices/prices.json` → `scripts/prices.py sql` → run_sql →
`generate-prices-page.py`. Tool pages and /best/ pages link to it (`scripts/prices_links.py`).
`prices_links.offer_price` also feeds schema.org `offers` on tool and comparison pages: after a price change rerun
`generate-pages.py`, `generate-lang-tool-pages.py`, `generate-compare-pages.py`.

### 7. toolbox (10 utilities)
IDs: token-counter, json-formatter, case-converter, text-diff, word-counter, regex-tester, csv-json, markdown-preview, password-generator, base64
Fields: id, lang, title, description, description_long

---

## DB Rules
- Always update ALL 8 active languages: en, ru, es, de, ua, he, fr, pt
- Never write to `tool_translations` — it's legacy
- `published = true` required for tool to appear in catalog
- `approved = true` required for comment to appear
- To remove a tool, set `published = false` — do not delete rows

---

## Publishing changes (how content reaches the site)

**The database is the only source of content. Pages are printed from it.**
GitHub Pages has no server, so every content page (tools, comparisons, news
articles, news lists, catalog, homepage blocks) is static HTML generated from
Supabase by `scripts/sync.py`. Pages do not re-fetch or re-draw content in
the browser. Only interactive features talk to the DB at runtime: the AI
finder (worker), `compare.html?a=&b=` (any pair), comments and ratings,
newsletter signup, click tracking.
GA4 event parameters must not be named `source`, `medium`, `campaign`, `term` or
`content`: GA4 reads them as the traffic source of the visit.

**Rule: after ANY content change in the DB, rebuild the affected pages in the
same session, then deploy and verify.** Content changes about once a week and
only through Claude — there is no scheduled rebuild (decision 2026-10-12). The
GitHub Action `Rebuild site from database` exists only as a manual fallback.

| Changed | Run |
|---|---|
| Tool card (any field) | `generate-pages.py`, `generate-lang-tool-pages.py`, `gen_data_js.py`, `generate-lang-pages.py`, `generate-static-content.py`, `generate-compare-pages.py` (comparisons embed tool data), `generate-ai-for-pages.py` (AI for… pages embed tool data), `generate-category-pages.py` |
| New tools / comparisons | JSON in a folder → `scripts/import_cards.py <folder> <file>.sql --seo --prices` → run_sql; add slugs to `category_order.json` and pairs to `COMPARISONS` first |
| Tool unpublished | the above + `generate-retired-pages.py` (service closed → `ALTS`; service works but we dropped it → `DROPPED`, the text then says it is our choice, not a shutdown) |
| New category | `cat.<slug>` in `js/i18n.js`, empty block in `js/data.js`, `category_order.json`, `categories.py` ORDER, and the category lists in `generate-pages.py`, `generate-lang-tool-pages.py`, `generate-prices-page.py`, `generate-static-content.py`, `generate-compare-pages.py` |
| A page/URL removed (comparison, utility, language) | add it to `MOVED` in `generate-redirects.py` (redirect stub, so Google gets no 404) |
| AI for… page (new or edited) | `scripts/ai_for.py draft/translate/sql` → run_sql → `generate-ai-for-pages.py` |
| Prices (/ai-pricing.html) | edit `scripts/drafts/prices/prices.json` → `scripts/prices.py sql` → run_sql → `generate-prices-page.py` (+ `generate-pages.py`, `generate-lang-tool-pages.py`, `generate-category-pages.py` if a tool was added or removed) |
| Category page text / category order | edit `scripts/drafts/categories/<lang>.json` → `scripts/categories.py sql` → run_sql → `generate-category-pages.py`; order lives in `category_order.json` (also rerun `gen_data_js.py`, `generate-static-content.py`) |
| News (new or edited) | `generate-news-pages.py`, `generate-news-snapshot.py` (news lists + homepage block) |
| Comparison content | `generate-compare-pages.py` |
| Comment approved or unapproved (`aggregateRating` is embedded at build time) | `generate-pages.py`, `generate-lang-tool-pages.py` |
| Templates (`index.html`, `news.html`, …) | `generate-lang-pages.py`, then `generate-static-content.py`, `generate-news-snapshot.py`, `generate-ai-for-pages.py` (homepage block), `generate-redirects.py` (the first script overwrites both) |
| Unsure / many things | `python3 scripts/sync.py` (all steps, ~22 min) |

**Indexing rules (2026-11-26).** Google crawls ~36 pages/day, 98% of it refresh,
so: sitemap `lastmod` changes only when a page's text changes — dates are stripped
before hashing, hashes live in `scripts/page_dates.json` (commit it with the pages).
News older than 60 days get `noindex, follow` and drop out of the sitemap
(`NEWS_INDEX_DAYS` in `generate-news-pages.py`). Tool pages link to the «AI for…»
pages that pick them (`scripts/ai_for_links.py`).

Then always: `check_lang_links.py` (fails on links to the wrong language),
`find_broken_links.py`, `generate-sitemap.py`, commit, push, `indexnow.py`
for the changed URLs, and **check the live pages as a visitor in all 8
languages** (`scripts/verify_live.py` + a look in Leon's browser) before
saying "done".

Step-by-step commands: `/publish-changes` (any content change) and `/add-news`
(news and stories: topic → facts → draft → ElevenLabs cover → translations →
publish → verify; helper `scripts/news_story.py`).

Never hand-write content into JS files or templates (`js/data.js`,
`js/translations.js` are generated; homepage "Popular" is only a slug list).

---

## Content Rules

### Tool descriptions
- `description` (short): 1-2 sentences, factual, no hype
- `description_long`: 4-6 paragraphs plain text. Structure: what it is → current version/status → key capabilities → pricing → limitations → who should use it
- Always include current version and pricing
- Never invent features — only verified facts
- Pros/cons: 4-5 items each, specific and honest

### Pricing accuracy
Check pricing pages before updating. Common mistakes to avoid:
- ChatGPT: Free / Go $8 / Plus $20 / Pro $100, $200 or $500 / Business $25 monthly ($20 annual) (as of Oct 2026)
- Claude: Free / Pro $20 ($17 annual) / Max $100 (5x) / Ultra $200 (10x weekly, no 5-hour limit; replaced "Max 20x") — Max and Ultra monthly only (Nov 2026)
- Gemini: Free / AI Plus $4.99 / AI Pro $19.99 / AI Ultra $99.99 (5x) or $199.99 (20x) (Oct 2026)
- These go stale fast — always re-check the vendor's pricing page.

### Adding new tools
Only add tools that are:
1. Actively maintained and publicly available
2. Relevant to the "find the right tool for a task" use case
3. Have enough users/traction to be worth recommending

---

## File Structure
```
/                    — main EN pages
/es/                 — Spanish
/de/                 — German
/ru/                 — Russian
/ua/                 — Ukrainian
/he/                 — Hebrew (RTL)
/tools/              — individual tool pages (EN)
/es/tools/           — tool pages (Spanish)
... etc for all languages
/css/                — stylesheets
/js/                 — scripts
/scripts/            — Python generators, SQL scripts
```

---

## SEO Rules
Every page must have:
- `<title>` — unique, contains tool name or category + "AItoolFit"
- `<meta name="description">` — unique, 150-160 chars, contains keyword
- `<link rel="canonical">` — absolute URL
- `<link rel="alternate" hreflang>` — for all 6 languages + x-default
- Schema.org JSON-LD — SoftwareApplication on tool pages, WebSite on homepage

Never use emojis in `<title>` tags (OK in `<h1>` only).

---

## Comparison Pages
- `/compare/<a>-vs-<b>.html` (+ 7 languages): static pages printed by
  `generate-compare-pages.py` from the `comparisons` table and the tool cards.
  The list of pairs is `COMPARISONS` in that script.
- `compare.html?a=slug-a&b=slug-b`: interactive tool for any pair, reads the DB
  in the browser. Not meant for indexing.

---

## Navigation (current labels)
- Find a Tool → /
- AI Catalog → /directory.html
- AI for… → /ai-for.html (RU «ИИ для…»; key `nav.aifor` in i18n.js)
- Compare → /compare.html
- News → /news.html
- ~~Toolbox → /tools.html~~ — страница удалена (2026-07), ссылок в навигации быть не должно
- Newsletter → /newsletter.html

Must be consistent across ALL pages and ALL language versions.

---

## Design System
Dark theme. CSS custom properties in `:root`:

| Variable | Value | Usage |
|---|---|---|
| `--bg` | `#0a0a0a` | Page background |
| `--bg2` | `#141414` | Card background |
| `--bg3` | `#1c1c1c` | Card hover background |
| `--accent` | `#7c6af7` | Primary accent (purple) |
| `--green` | `#2dd4a0` | Free badge |
| `--amber` | `#f59e0b` | Paid badge |
| `--text` | `#f0f0f0` | Primary text |
| `--text2` | `#888` | Secondary text |
| `--text3` | `#555` | Muted text / labels |
| `--border` | `rgba(255,255,255,0.08)` | Default borders |
| `--border2` | `rgba(255,255,255,0.14)` | Hover borders |
| `--radius` | `12px` | Card border-radius |
| `--radius-sm` | `8px` | Small element border-radius |

Fonts: `DM Sans` (body), `Space Grotesk` (headings/display)

---

## Key Principles
1. **Accuracy over completeness** — better to have 100 accurate tool entries than 5000 outdated ones
2. **User first** — every change should make it faster/easier to find the right tool
3. **No fake data** — never add placeholder ratings, fake reviews, or invented features
4. **Mobile first** — majority of users come from mobile (Facebook, LinkedIn referrals)
5. **All languages always** — never ship EN-only updates

---

## Current Priorities (April 2026)
1. Increase prompt submissions on homepage
2. Increase click-throughs on Visit → buttons
3. Google indexing of tool pages
4. Schema.org AggregateRating when real ratings exist in Supabase
5. Static HTML content on comparison pages (currently JS-rendered)
