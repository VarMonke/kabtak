# KabTak (कब तक?)

**Find the current last date for a scholarship, any earlier dates it replaced, and the line from the official notice.**

Built in 3 days for CodeSolstice 2026 (NSUT). Theme: Decode the Boring.

**[Live site](https://kabtak.varmonke.com)** · **[Final presentation (PPT)](final/kabtak-round2.pptx)** · **[Demo video, 3:23](final/kabtak-demo.mp4)** · **[Contribution note and AI tools used](docs/contribution-note.md)**

<img src="final/shots/answer-nmmss.png" width="480" alt="KabTak's answer to: did the NMMSS date move again">

## The problem

Government deadlines in India keep changing, and extension notices often don't mention the date they replace.
Students end up on old pages and can't tell whether a date still counts.

The last date for the NMMSS 2026-27 scholarship moved **four times**: Aug 31 → Sep 30 → Oct 31 → Nov 15 → Dec 31.
Between 31 August and 30 October, 11,085 more students applied.

<sub>Sources: PIB releases [2305633](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2305633), [2317657](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2317657) and [2330936](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2330936), the [NSP scheme list](https://scholarships.gov.in/All-Scholarships), and press reports for 31 August.</sub>

## How it works

1. **Collect:** save official pages from the National Scholarship Portal (NSP) and the Press Information Bureau (PIB) every day.
2. **Read:** Gemini suggests the scheme, dates and sentences in each notice. The NSP scheme list needs no AI.
3. **Check:** our code drops any date whose sentence isn't in the saved page.
4. **Link:** notices are grouped by scheme, and newer dates replace older ones.
5. **Answer:** a database search shows the current date, the earlier ones and the notice. No AI is involved when someone asks a question.

## Try these

- *"Is the Central Sector Scholarship still open?"* shows the current last date, with the line from the official site.
- *"Did the NMMSS date move again?"* shows each official date, linked to its source.
- *"csss form kab tak bhar sakte hain"* works too, because KabTak understands Hinglish.

You can also switch the page to Hindi or share an answer on WhatsApp.

## Run it

Built with FastAPI, SQLite, Gemini 3.5 Flash-Lite and plain HTML, CSS and JS.

```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements.txt
echo "GEMINI_API_KEY=..." > .env
.venv/bin/python -m uvicorn backend.app.main:app --port 8377
```

Open http://localhost:8377. The first boot takes a while to fetch and read the notices.
Run the tests with `.venv/bin/python -m unittest`.

## Team

Devesh Kedia, Sreyash Satpathy, Varshith S Reddy, Yatharth Gupta
