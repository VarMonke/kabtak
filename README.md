# KabTak — कब तक?

**Ask about any scholarship or government notice. Get today's last date, what it replaced, and the exact line on the official page that says so.**

Built in 3 days for CodeSolstice 2026 (NSUT) · Theme: Decode the Boring

## Why

Indian government deadlines move. Extension notices don't say what they replace,
students land on stale pages, and a date that has passed looks identical to one that
hasn't. Example: the NMMSS 2026-27 deadline moved **three times** this year
(Aug 31 → Sep 30 → Oct 31 → Nov 15), each extension announced a day after the
previous one closed. 11,085 students applied *after* the first deadline because
they couldn't tell which date still held.

## The one rule

**AI reads the notice; plain code decides what you see.**

An LLM extracts candidate facts from official pages, but a date only ships if it
matches the saved page *word for word* — otherwise the record is dropped. Answering
a question uses **no AI at all**: it's a database search over verified records.
The model never supplies a date on its own.

## Architecture

```
1. COLLECT  Python + httpx      snapshot official pages (NSP, PIB), hash + store raw text
2. READ     Gemini Flash-Lite   extract scheme, dates, exact sentences as JSON proposals
3. LINK     plain code          same scheme across sources merged; newer replaces older
4. CHECK    plain code          verbatim must appear in the snapshot or the fact is dropped
5. ANSWER   FastAPI + vanilla   one dated answer: today's date, what it replaced, the proof
```

## What it answers today

- *"Is the Central Sector Scholarship still open?"* → yes, Dec 31 — with the verbatim line from scholarships.gov.in
- *"Did the NMMSS date move again?"* → closed Nov 15 — with the full replaced-chain (Sep 30, Oct 31) and per-release proof from PIB

## Made for how people ask here

- **Hindi and English:** one switch changes the whole interface. Scheme names and official lines stay exactly as published.
- **Hinglish works:** try *"csss form kab tak bhar sakte hain"*. Questions typed in Hindi script are not supported yet.
- **Share on WhatsApp:** the message carries the date it was seen and a link back, because forwards outlive deadlines.
- **Every answer has a link:** `/?q=...` can be shared, bookmarked or refreshed.

Design notes: [DESIGN.md](DESIGN.md) · Product notes: [PRODUCT.md](PRODUCT.md)

## Stack

FastAPI · SQLAlchemy + SQLite (Postgres-ready via `DATABASE_URL`) · Gemini 3.5 Flash-Lite
for extraction · vanilla JS single-page UI served by the same service · Render deploy
(`render.yaml` blueprint, self-healing: an empty database re-ingests on boot)

## Run it

```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements.txt
echo "GEMINI_API_KEY=..." > .env
.venv/bin/python -m uvicorn backend.app.main:app --port 8377
# open http://localhost:8377 — first boot ingests + extracts automatically
```

## Team

Devesh Kedia · Sreyash Satpathy · Varshith S Reddy · Yatharth Gupta
