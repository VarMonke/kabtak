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
- `pitch/outline.md` — early Manthan draft of the Round 1 pitch, kept for history
- `pitch/kabtak-pitch.pptx` — Round 1 KabTak deck, converted from the submitted PDF next to it
- `scripts/build_deck.py` — builds the old Manthan deck; not used for KabTak
- `final/round2-deck-outline.md` + `scripts/build_final_deck.py` — copy and generator for `final/kabtak-round2.pptx`
  (`pip install python-pptx && python scripts/build_final_deck.py`; it overwrites hand edits to the pptx)
- `docs/recon.md` — VERIFIED API access recon for every data source (read before sprint planning);
  includes pre-sprint action items: register data.gov.in API key, download Kaggle myScheme bootstrap

## Open questions for the team
- final team roster + names on slide 1
- LLM API access/budget for the sprint


## ROUND 2 BUILD — STATUS (30 Dec, evening)
Product name: **KabTak** (कब तक?). Live stack: FastAPI+SQLite+vanilla JS single service.
- Deployed on user VPS root@62.238.43.159 (Ubuntu 24.04, /opt/kabtak, systemd unit `kabtak`,
  uvicorn on 127.0.0.1:8377). Caddy runs in docker container `caddy-caddy-1`, config
  /opt/caddy/Caddyfile — reload with `docker exec caddy-caddy-1 caddy reload --config
  /etc/caddy/Caddyfile --adapter caddyfile`. Public URL: kabtak.varmonke.com (via Cloudflare,
  needs the DNS A record for `kabtak` -> 62.238.43.159, proxied).
- Repo: github.com/VarMonke/kabtak (public). gemini.key is local-only, NEVER commit it.
  Gemini model: gemini-3.5-flash-lite (older names removed by Google).
- Pipeline: LLM proposes, verify.py accepts only verbatim-in-snapshot. Answering is pure DB.
- Schemes in corpus: all 31 on scholarships.gov.in/All-Scholarships (parsed by plain code, no Gemini), incl. nmmss
  (chain 9/30→10/31→11/15→12/31; the first last date, 8/31, is only in press reports) and beedi pre matric (9/30→10/31). PIB PRIDs seeded: 2305633, 2317657, 2330936, 2307444.
- `bootstrap.py` refreshes every source once per IST day from a thread inside the app. Portal schemes are never
  merged by similar name; add a `SAME_SCHEME` rule in `pipeline.py` when a press release names one differently.
- Query matching: key + extraction scheme names (acronyms alone don't match). No notice titles: their extra words
  ("workers", "timelines") break ties the wrong way.
- Matching rules are in `backend/app/match.py`: words many schemes share ("national", "matric") only count as a phrase,
  and a tie returns `matches` for the user to pick from.
- Deliverables state: demo script docs/demo-video-script.md, contribution note skeleton
  docs/contribution-note.md, round-2 deck final/kabtak-round2.pptx (user restyles),
  demo video final/kabtak-demo.mp4 (3:23, live site, synthetic voice) with subtitles in final/kabtak-demo.srt.
- UI: single file `backend/app/static/index.html`, English + Hindi strings in the `EN` / `HI` objects (add
  every new string to both). Fonts are self-hosted and served at `/fonts`. Read DESIGN.md before changing the
  look and PRODUCT.md before changing copy. `final/shots` was taken from the live site on 31 Dec 2026.
