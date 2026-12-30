# Round 2 final presentation — outline (7 slides)

## 1. Title
**KabTak — कब तक?**
"You do the hard part. We do the boring part."
Team: Devesh Kedia · Sreyash Satpathy · Varshith S Reddy · Yatharth Gupta
CodeSolstice Round 2 · Theme: Decode the Boring
[QR/link: kabtak.varmonke.com + github.com/VarMonke/kabtak]

## 2. The problem, evidenced
- The NMMSS 2026-27 deadline moved 3 times: Aug 31 → Sep 30 → Oct 31 → Nov 15.
  Each extension announced a day AFTER the previous deadline closed.
- 11,085 students applied late — because no page could tell them which date still counted.
- Portals show you A date. Nothing tells you if it's still true.
Speaker note: this isn't hypothetical — every fact on this slide is a real government notice.

## 3. What we built (live demo screenshots)
Ask about any scholarship or government notice →
**today's last date, what it replaced, the exact official line proving it.**
[Screenshot: "did the NMMSS date move again" answer card — closed Nov 15, chain Sep 30 → Oct 31,
verbatim proofs, source links, last-checked timestamp]

## 4. The one rule: AI reads, code decides
- LLM (Gemini) reads saved official pages and PROPOSES structured facts
- Plain code VERIFIES: the sentence must match the snapshot word-for-word, or the fact is dropped
- Answering a question: zero AI — a database lookup over verified records
- The model can propose; only the official page can dispose
Speaker note: half the pipeline is AI, half is deliberately not. The boring half is the product.

## 5. Architecture
```
COLLECT  python+httpx    snapshot official pages (NSP, PIB), hash + store raw text
READ     gemini flash    propose scheme, dates, verbatim sentences as JSON
LINK     plain code      same scheme merged across sources; newer replaces older
CHECK    plain code      verbatim-in-snapshot or dropped
ANSWER   fastapi+sqlite  one dated answer with proof + history
```
- Self-healing deploy: empty database re-ingests on boot; any fresh instance rebuilds itself
- Live at kabtak.varmonke.com — judges can query it right now

## 6. What's real today, what's next
Real now: NSP announcement board + PIB press releases ingested; the full NMMSS 3-hop chain
with per-release proof; Central Sector deadline + verification chain; freshness timestamps;
open/closed status computed against today.
Next: eGazette ingestion (verified feasible: direct PDF URLs, extractable text), scheme
discovery crawl, state portals, freshness re-check cron.

## 7. Why this wins the boring theme
The extraction problem looks like an AI problem. It isn't — it's a trust problem.
Nobody needs one more confident chatbot. Everyone needs a system that shows its work.
KabTak's demo is reproducible by any judge, live, against primary government sources,
for the price of a team lunch.
