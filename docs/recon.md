# API Recon — what's actually pullable (verified 17-18 Dec 2026)

Live probing of every major source. Verdicts are empirical, not docs-conjecture.

## Verdict table

| Source | Access | Friction | Sprint strategy |
|---|---|---|---|
| data.gov.in | free API key (signup) | low once keyed | primary source |
| myScheme | no public API key; client-side authed | medium | Kaggle bootstrap + Playwright |
| eGazette | open, no protection | low-medium | agent extraction showcase |
| NDAP | registration-gated | medium | opportunistic |
| State portals | bespoke per-portal | high | stretch goal, pick max one |
| API Setu | catalog public; APIs are integrations not data dumps | n/a | deprioritize |
| RBI DBIE | structured portal, exportable | medium | opportunistic |

## data.gov.in
- `api.data.gov.in/resource/<id>` returns **400 "Authorization field missing"** without key.
  Keys are free but need account registration → **register before the sprint, not during**.
- Frontend is a Nuxt SPA (`window.__NUXT__`); catalog listing is client-rendered, no clean
  unauthenticated catalog-index endpoint found at the obvious paths (`/backend/dms/v1/catalogs` → 302 not-found).
- RSS channel exists at `/backend/dms/v1/rss.xml` (thin, "new datasets" — usable as a freshness signal).
- 162k+ advertised APIs all flow through the keyed api.data.gov.in gateway.
- **Implication:** key unlocks the canonical structured path. Discovery can ride the keyed catalog
  endpoints (verify post-registration) or the sitemap/HTML. Resource files themselves are direct downloads.

## myScheme
- Next.js **static export** (`nextExport: true`) — page HTML has EMPTY `pageProps`; data is fetched
  client-side at runtime. HTML scraping yields nothing.
- Real search API exists: `api.myscheme.gov.in/search/v4/schemes` — returns **401** without whatever
  key the frontend embeds. `POST` → `{"message":"Forbidden"}`. Root is Cloudflare-protected
  (curl 403 without browser UA, 200 with).
- BUT: **Kaggle dataset "MyScheme India: 4670 Govt Welfare Schemes"** (scraped March 2026 from the
  public API, scraper supports incremental updates) — perfect day-1 bootstrap: 4,670 rows with slugs,
  level, state, department, eligibility, benefits.
- Fallback for fresh data: Playwright-render scheme pages / replicate frontend API calls from the JS bundle.
- **Implication:** solved problem — bootstrap from Kaggle, refresh selectively. Don't burn sprint
  time reverse-engineering auth on day 1.

## eGazette — VERIFIED GOLDMINE (updated with live extraction test)
- Ancient ASP.NET app, **no bot protection at all** (curl 200, plain HTML).
- **PDFs have direct predictable URLs**: `https://egazette.gov.in/WriteReadData/<year>/<numeric_id>.pdf`
  — verified live: `/WriteReadData/2026/278907.pdf` → 200, 1.2MB PDF. The listing pages use ASP.NET
  postbacks, but they're irrelevant since IDs can be scraped from the homepage HTML / enumerated.
  Gazette IDs look like `CG-DL-E-17122026-278907` where the trailing number is the PDF id.
- **PDFs are REAL TEXT, not scans** — verified with pypdf: clean bilingual (Hindi+English) extraction,
  no OCR needed. Structure is highly regular: ministry, department, notification type, date,
  S.O./G.S.R. citation, subject, body. Halfway to regex-able before an LLM even touches it.
- `StateGazette.aspx` indexes state gazettes too.
- Volume: a handful of extraordinary gazettes/day → few thousand PDFs/year → multi-year backfill
  is tens of thousands of PDFs at most. Extraction cost at cheap-model prices: tens of dollars.
- **Architecture rule: crawl politely ONCE into a local mirror; agents operate on the mirror.
  Never let parallel agents hit egazette.gov.in live.**
- **This is the centerpiece source** — see AGENTS.md strategy. Demo queries it enables:
  "what came into force this week", "what did ministry X change this month".

## NDAP
- JS app shell; no public unauthenticated API at obvious paths (404s).
- API access exists but is registration-gated → register before sprint if wanted. Lower priority.

## State portals
- Karnataka (`karnataka.data.gov.in`): Nuxt SPA, `/api/3/action/*` redirects to not-found — **not CKAN**, bespoke.
- Telangana (`data.telangana.gov.in`): custom React frontend, no standard CKAN either.
- **Implication:** every state portal is bespoke reverse-engineering. Pick ZERO or ONE for the sprint.
  Breadth is not what wins the demo — reconciliation depth is.

## API Setu / RBI DBIE
- API Setu is an integration gateway (CoWIN-style), not a dataset dump — deprioritize for this product.
- RBI DBIE well-structured, exportable — nice-to-have if time permits.

## Recommended sprint scope (revised day-1)
1. **data.gov.in** via keyed API — central datasets (the bulk)
2. **myScheme** via Kaggle bootstrap — schemes + eligibility + the "open right now" demo query
3. **eGazette** recent PDFs — agent extraction, temporal reconciliation showcase
That's the demo triangle: datasets × schemes × legal-temporal. State portal = stretch only.

## Pre-sprint action items (account setup, NOT product code — legal under rules)
- [ ] Register data.gov.in account + API key
- [ ] Register NDAP account (optional)
- [ ] Download Kaggle myScheme dataset (needs Kaggle login)
- [ ] Decide LLM provider + budget for agent extraction
- [ ] Confirm team roster for slide 1
