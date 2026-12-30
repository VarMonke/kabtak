# KabTak demo video — script + shot list (target: ~4 min)

Record at 1080p, fullscreen browser, hide bookmarks bar. Read the bold parts as voiceover
(ad-lib is fine, hit the beats). Timings are targets, not law.

## 0:00–0:30 — the problem (no screen needed, or the NSP homepage)
**"Government deadlines move, and the notices don't tell you what they replaced. This year the
NMMSS scholarship deadline moved three times — August 31st, then September 30th, then October
31st, then November 15th. Each extension was announced after the previous one had already closed.
Eleven thousand students applied late because they couldn't tell which date still counted.
Existing portals show you a date. They don't tell you if it's still true."**
Shot: optionally scroll scholarships.gov.in showing the wall of undated announcements.

## 0:30–0:55 — the idea
**"KabTak — 'kab tak' means 'until when'. You ask about a scholarship or a government notice.
You get today's last date, what it replaced, and the exact line on the official page that says
so. The core rule: AI reads the notice, but plain code decides what you see — a date only ships
if it matches the saved official page word for word."**
Shot: the KabTak homepage, empty query box.

## 0:55–1:50 — live demo part 1: the simple query
- Type: "is the central sector scholarship still open"
**"Still open — December 31st, with one day left. Underneath: the verbatim sentence from
scholarships.gov.in, the institute and L2 verification dates, when we last checked, and a link
straight to the official notice."**
- Click the source link to prove it's real. Come back.

## 1:50–2:20 — live demo part 2: the money query
- Type: "did the NMMSS date move again"
**"Closed — November 15th. But here's what no portal shows you: the chain. It replaced October
31st, which replaced September 30th. Every step has its own verbatim proof from its own Press
Information Bureau release — three different official pages, reconciled into one timeline.
Click any proof line, you're on the ministry's own press release."**
- Click one of the replaced-date source links, show the PIB page, come back.

## 2:20–2:50 — live demo part 3: ask like a human
- Type: "i'm in grade 11 and can't pay my fees"
**"No scheme names, no jargon — just a kid describing their situation. KabTak matches it to
NMMSS because the eligibility was extracted the same way the dates were: copied verbatim from
the ministry's own words. Look — 'why this matches you': meritorious students from economically
weaker sections. Even the match-making is evidence."**
- Optional contrast: type "i'm an arts student, anything for me" — the index honestly says it
  doesn't know. **"A system that admits what it doesn't know. That's the whole point."**

## 2:50–3:50 — the code walkthrough (screen-share the repo in editor)
Walk these files in order, one sentence each:
1. `backend/app/ingest/nsp.py` — "collect: fetch official pages, store raw snapshots"
2. `backend/app/extract/llm.py` — "read: Gemini extracts candidate facts as structured JSON"
3. `backend/app/extract/verify.py` — **linger here** — "check: the extracted sentence must appear
   in the snapshot word for word, or the fact is dropped. The model can propose; only the
   official page can dispose. This is why the answers can't hallucinate."
4. `backend/app/extract/pipeline.py` — "link: same scheme across sources merges, newer dates
   replace older ones in a chain"
5. `backend/app/main.py` — "answer: a database lookup. No AI in the answering path at all."
**"Half the pipeline is AI, half is deliberately not. The boring, verifiable half is the product."**

## 3:50–4:10 — close
**"Half a million government datasets, and the ones that matter most — the deadlines — are
buried in notices nobody reconciles. KabTak is a working proof that you can automate the boring
part without trusting the AI part. You do the hard part. We do the boring part."**
End card: GitHub link + live link on screen.
