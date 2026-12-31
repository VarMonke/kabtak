# Manthan — Pitch Deck Outline (CodeSolstice Round 1)

> **Early draft, kept for history.** The product became KabTak, and the deck we submitted is `kabtak-pitch.pptx`.
> Don't reuse names, numbers or claims from this file.

### Theme: Decode the Boring (with a Trust Issues aftertaste)
> Working name — swap freely. "Manthan" = churning: we churn the ocean of
> scattered government data and extract the nectar.

Deck constraint: 5–6 slides. Required coverage: problem statement, target
users, proposed solution, innovation, chosen theme, tech stack, feasible
4-day plan. Judging: innovation, problem impact, technical feasibility,
working product, presentation.

---

## Slide 1 — Title / Hook

**Manthan** — churning India's scattered government data into answers you can trust.

Tagline:
> **You do the hard part. We do the boring part.**

Hook:
> India publishes half a million open datasets — and the legal record of everything
> the government does sits in unsearchable PDFs. Good luck using any of it.

- Theme: Decode the Boring
- Team: [names], [colleges]
- One-liner: an agent-driven pipeline that continuously discovers, verifies
  and reconciles government data into one freshness-scored, citable index.

*Speaker notes: the tagline IS the theme — the boring part is the product.
Open with the hook: everyone has hit a dead government link or a scheme page
with no deadline. Then the twist — the deadlines exist, they're just buried
in gazette PDFs nobody can search.*

---

## Slide 2 — Problem Statement

**The data exists. Using it is a nightmare.**

The scatter (as of Dec 2026):
- data.gov.in — 358k+ resources, 162k APIs, 12.7k catalogs
- NDAP (NITI Aayog) — 6,362 datasets across 53 ministries
- myScheme — 5,020+ central/state schemes
- API Setu — 6,400+ government APIs
- RBI DBIE — 20,000+ economic series
- ~12 separate state open-data portals (Karnataka alone: ~80k resources)
- eGazette — the legal record of what government actually did, published
  as PDF-only files every day

Three ways it breaks:
1. **Siloed** — 50+ portals, each with its own search, format and metadata.
   Nothing reconciles across them.
2. **Time-blind** — deadlines, commencement dates and "valid till" live
   inside PDFs or are missing entirely. Stale datasets look identical to
   fresh ones.
3. **Rotting** — portals restructure, links die, nobody tells you. The only
   way to reconcile it all without going crazy is manual labour nobody has.

*Speaker notes: the numbers matter — this is not a small niche problem, it's
half a million resources. The third-party Tathya catalogue indexes 411k+
links across these sources just trying to map the mess. Emphasize: the data
is open but functionally inaccessible.*

---

## Slide 3 — Target Users + Proposed Solution

**Who hurts:**
- **Businesses — the sharpest pain:** every company must track gazette
  notifications in its sector (tax, trade, labour, environment). Miss one and
  it's a legal liability. Today's fix: pay lawyers to manually read PDFs, or
  buy monitoring services that cost lakhs.
- Journalists — fact-checks and deadline tracking against primary sources
- Students & researchers — one dataset hunt becomes a week of portal-hopping
- Startups & analysts — building on govt data means writing scrapers that break
- Citizens — missing scheme benefits because the deadline was in a PDF

**Manthan:** a living index of Indian government data with a natural-language
front door.

- Ask in plain English: "which scholarships are open in Delhi *right now*?"
- Every answer cites the canonical source and carries a **freshness score**:
  when it was published, when we last verified it, whether the link is alive.
- Not a chatbot that guesses — a pipeline that *checks*.

*Speaker notes: "right now" is the operative phrase — no existing portal can
answer time-aware questions. Position against hallucinating chatbots: we
never invent data, every claim is backed by a verified source link.*

---

## Slide 4 — How It Works + Innovation

**Architecture: hybrid ingestion, not blind crawling.**
- **Polite mirror** — a respectful crawler pulls gazette PDFs (direct URLs,
  no auth) and open datasets into local storage ONCE. Government servers
  never see agent traffic; agents chew on the mirror.
- **Agent mesh, embarrassingly parallel** — one LLM agent per ministry-month
  extracts structured records from PDFs: ministry, citation (S.O./G.S.R.
  number), dates, subject, effective clauses. A multi-year backfill of the
  entire gazette costs tens of dollars, not thousands — *the legal memory of
  the republic, indexed, for the price of a team lunch.*
- **Connector layer** (structured breadth): data.gov.in APIs (keyed),
  myScheme — normalized into the same temporal schema.

**Innovation — the three things nobody else does:**
1. **Temporal reconciliation** — every record carries valid-from / valid-till /
   last-verified. Queries are date-aware; expired schemes are marked dead, not
   silently served.
2. **Continuous liveness verification** — agents re-check source links on a
   schedule; dead links are flagged and auto-healed where a replacement exists.
3. **Cross-source identity resolution** — the same dataset published on three
   portals is merged into one record, with conflicts surfaced instead of hidden.

*Speaker notes: existing portals are single-source silos with static metadata.
data.gov.in doesn't know what NDAP has; neither knows the gazette exists.
We're not another portal — we're the reconciliation layer above all of them.*

---

## Slide 5 — Technology Stack

| Layer | Choice | Why |
|---|---|---|
| Ingestion | Python, httpx + Playwright, CKAN/NDAP/myScheme APIs, pdfplumber | structured where possible, browser agents where forced |
| Agents | LLM function-calling loop (LangGraph-style), cheap extraction model + embeddings | cost-feasible at hackathon scale, semantic dedupe |
| Storage | Postgres + pgvector | relational truth + vector search in one |
| Serving | FastAPI, hybrid retrieval (keyword + vector) with RAG answers | citations come free from retrieved records |
| Frontend | Next.js, freshness badges, source-linked answers | demo-first UI |
| Deploy | Vercel + Render/Fly, public GitHub repo | live link required by round 2 |

AI tools used are disclosed in the contribution note, per rules.

*Speaker notes: boring proven stack on purpose — the innovation is in the
agent logic and reconciliation, not in exotic infra. Everything here is
buildable by a small team in 4 days.*

---

## Slide 6 — 4-Day Build Plan + Close

- **Day 1** — mirror + schema: polite gazette crawler, unified temporal record
  format, myScheme bootstrap ingested, first PDFs extracted end-to-end.
- **Day 2** — agent mesh at scale: parallel ministry-month extraction,
  cross-source reconciliation (gazette citations ↔ schemes ↔ datasets),
  freshness + liveness scoring.
- **Day 3** — retrieval + chat UI: hybrid search, RAG answers with citations,
  freshness badges, "in force right now" and sector filtering.
- **Day 4** — polish + hardening: live deploy, demo video with real queries,
  backfill running visibly in the background as the scale proof.

**Demo closer:** a judge types *"what did the commerce ministry change this
month?"* or *"what came into force this week?"* — and gets dated, cited,
structured answers extracted live from gazette PDFs. Then the kill shot:
*"show me central scholarships still open this month"* — deadlines that only
exist inside those PDFs, cross-referenced against scheme pages.

*Speaker notes: the demo is designed to be undeniable. Judges can type any
time-aware question themselves. Measurable outcomes: notifications extracted,
dates recovered, dead links caught, cost of the entire backfill — a number
small enough to get a laugh.*
