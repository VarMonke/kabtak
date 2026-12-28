# CodeSolstice 2026 — Project Context

Hackathon at NSUT (online, via Unstop). Prize ₹30k. Team 2-4, cross-college/year OK.

## Timeline (IST)
- Round 1 pitch deck (5-6 slides): due **24 Dec 2026, 10:00 AM**
- Round 2 build sprint: **28 Dec – 30 Dec 2026** (code MUST be written inside this window — no product code before it)
- Round 2 deliverables: final presentation, 3-5 min demo video with code walkthrough, public GitHub repo, live project link, contribution note incl. AI tools used

## Judging
Innovation, problem impact, technical feasibility, working product, presentation.

## Themes
Think Don't Just Ask · Trust Issues · Decode the Boring · Worst Day Ever · Wildcard.
Chosen: **Decode the Boring** (Trust Issues as secondary flavor).

## The idea (from Var)
Indian government data is scattered across 50+ portals/silos, time-sensitive in ways nobody
tracks (deadlines, commencement dates, valid-till), and full of dead links. Use LLM agents as a
data pipeline that continuously discovers, verifies, reconciles and serves it — with freshness
scores and citations. Working product name: **Manthan** (placeholder, swappable).

## Key data-landscape numbers (verified Dec 2026)
- data.gov.in: ~358k resources, 12.7k catalogs, 162k APIs — has CKAN-style API
- NDAP (NITI Aayog): 6,362 datasets, 53 ministries, 31 sectors
- API Setu: 6,400+ govt APIs, ~80M transactions/month
- myScheme: 5,020+ schemes (740 central / 4,280 state+UT)
- RBI DBIE: 2,000+ tables / 20,000+ series
- ~12 state open-data portals (Karnataka ~80k resources, Odisha ~46k, TN ~44k)
- eGazette: PDF-only daily gazettes (the "dates matter" pain, purest form)

## Architecture decision
Hybrid: polite-mirror crawler + LLM agent mesh (embarrassingly parallel, one agent per
ministry-month for gazette backfill) + connector layer for structured sources (data.gov.in keyed
API, myScheme Kaggle bootstrap). **eGazette is the demo centerpiece** — verified directly
downloadable PDFs with extractable text (docs/recon.md). Positioning: "You do the hard part.
We do the boring part." — business compliance pain (commercial credibility) + citizen deadline
pain (relatability). Differentiators: temporal reconciliation, continuous liveness verification,
cross-source identity resolution.
Planned stack: Python/FastAPI, Postgres+pgvector, Playwright+httpx, pdfplumber/pypdf, Next.js,
Vercel+Render/Fly deploy.

## Files
- `pitch/outline.md` — canonical slide copy + speaker notes (edit this, then regenerate)
- `pitch/manthan-pitch.pptx` — generated deck
- `scripts/build_deck.py` — regenerates pptx (run with any python that has python-pptx:
  `pip install python-pptx && python scripts/build_deck.py`)
- `docs/recon.md` — VERIFIED API access recon for every data source (read before sprint planning);
  includes pre-sprint action items: register data.gov.in API key, download Kaggle myScheme bootstrap

## Open questions for the team
- final team roster + names on slide 1
- product name (Manthan vs alternative)
- LLM API access/budget for the sprint
