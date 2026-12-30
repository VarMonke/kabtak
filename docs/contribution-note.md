# Contribution note: CodeSolstice Round 2

## Team roles

- **Devesh Kedia:** pitch narrative, presentation design, [fill in]
- **Sreyash Satpathy:** [fill in]
- **Varshith S Reddy:** product direction, source research, live deployment, demo recording
- **Yatharth Gupta:** [fill in]

## AI tools we used

**Devin (Cognition)** wrote most of the Round 2 code in pair-programming sessions with the team:

- NSP and PIB fetchers, SQLite storage, the FastAPI service and the first UI
- The extraction pipeline: Gemini suggestions, checking them against the page, and linking
  date changes. We tested and fixed this on real government notices.
- Deployment: VPS setup, systemd service, automatic database fill on first boot
- Matching a student's situation to the eligibility text in the notices
- First drafts of this note and the demo video script

**Claude Code (Anthropic)** redesigned the web page on 30 December. A team member chose the
visual direction and rejected earlier versions. It did:

- The current page: layout, light and dark themes, kolam artwork, keyboard and screen reader support
- The page text in English and Hindi, WhatsApp sharing and links to individual answers
- `DESIGN.md`, `PRODUCT.md`, and edits to the README and this note

**Gemini 3.5 Flash-Lite (Google)** runs inside the product. It reads saved official notices and
suggests the scheme, dates and sentences. Our code checks each suggestion against the page text
before saving it. Gemini isn't used when someone asks a question.

**ChatGPT, Claude and Gemini chat** were used by team members for copy editing and brainstorming
during the Round 1 pitch. [edit to taste]

## What we did ourselves

We chose which sources to trust, decided to drop any date that can't be found in the notice,
wrote the demo story, picked the visual direction, made the presentation and did the acceptance
testing. AI tools did most of the implementation and debugging.
