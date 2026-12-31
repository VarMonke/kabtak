# KabTak (कब तक?)

**Find the current last date for a scholarship, any earlier dates it replaced, and the line from the official notice.**

Built in 3 days for CodeSolstice 2026 (NSUT). Theme: Decode the Boring.

<img src="final/shots/answer-nmmss.png" width="480" alt="KabTak's answer to: did the NMMSS date move again">

Live at [kabtak.varmonke.com](https://kabtak.varmonke.com). [Watch the demo](final/kabtak-demo.mp4) (3 min 23 s, with a code walkthrough).

## Why we built it

Government deadlines in India keep changing. Extension notices often don't mention the date
they replace, so students end up on old pages and can't tell whether a date still counts.
The last date for NMMSS 2026-27 moved **four times** (Aug 31 → Sep 30 → Oct 31 → Nov 15 → Dec 31).
The first two extensions came a day after the last date had passed, and the third on the last day itself.
Between 31 August and 30 October, 11,085 more students applied (79,398 to 90,483 fresh applications).

Sources: PIB releases [2305633](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2305633),
[2317657](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2317657) and
[2330936](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2330936), the
[NSP scheme list](https://scholarships.gov.in/All-Scholarships), and press reports for 31 August.

## How we keep the dates honest

An LLM reads official pages and suggests dates. Our code then looks for the same sentence in
the saved copy of the page, and drops the date if it isn't there.

There is no AI involved when someone asks a question. That part is a database search.

## How it works

```
1. COLLECT  Python + httpx      save official pages (NSP, PIB) every day, with a hash and the raw text
2. READ     Gemini Flash-Lite   suggest scheme, dates and sentences as JSON (the NSP scheme list needs no AI)
3. CHECK    plain code          drop any date whose sentence isn't in the saved page
4. LINK     plain code          group notices by scheme, newer dates replace older ones
5. ANSWER   FastAPI + JS        show the current date, the earlier ones and the notice
```

## Try these

- *"Is the Central Sector Scholarship still open?"* Open till Dec 31, with the line from scholarships.gov.in.
- *"Did the NMMSS date move again?"* Shows the date on the NSP scheme list, then Nov 15, Oct 31 and Sep 30, each linked to its PIB release. We have no official notice for Aug 31, so it isn't listed.
- *"csss form kab tak bhar sakte hain"* Hinglish works too. Hindi script doesn't yet.

You can switch the page to Hindi or a dark theme, share an answer on WhatsApp, or copy its link (`/?q=...`).

## Stack

FastAPI, SQLAlchemy and SQLite (or Postgres through `DATABASE_URL`). Gemini 3.5 Flash-Lite
reads the notices. The page is plain HTML, CSS and JS served by the same app. `render.yaml`
has the Render setup, and an empty database fills itself on first boot. The app then
checks every source once a day; `python -m backend.app.bootstrap` does it by hand.

## Run it

```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements.txt
echo "GEMINI_API_KEY=..." > .env
.venv/bin/python -m uvicorn backend.app.main:app --port 8377
# open http://localhost:8377 (the first boot takes a while to fetch and read the notices)
```

To use Postgres, add `DATABASE_URL=postgresql://...` to `.env`. Run the tests with `python -m unittest`.

More detail: [DESIGN.md](DESIGN.md), [PRODUCT.md](PRODUCT.md)

## Team

Devesh Kedia, Sreyash Satpathy, Varshith S Reddy, Yatharth Gupta
