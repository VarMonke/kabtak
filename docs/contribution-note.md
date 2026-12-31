# Contribution note: CodeSolstice Round 2

## Team roles

- **Devesh Kedia:** pitch narrative and the presentation
- **Sreyash Satpathy:** fixed questions matching the wrong scheme, added the daily refresh and the full list of
  31 central schemes, fixed setup from a fresh clone and with Postgres, wrote the tests
- **Varshith S Reddy:** product direction, source research, the first version of the pipeline, API and page,
  matching by a student's situation, live deployment, demo recording
- **Yatharth Gupta:** redesigned the page, added Hindi, the dark theme and WhatsApp sharing, rewrote the page text,
  fixed deadlines to use Indian time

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
- On 31 December: help with the matching fixes, daily refresh, full scheme list and tests
- On 31 December: the design of the Round 2 slides, date corrections in the slides and docs, and turning the
  Round 1 PDF back into PowerPoint

**Gemini 3.5 Flash-Lite (Google)** runs inside the product. It reads saved official notices and
suggests the scheme, dates and sentences. Our code checks each suggestion against the page text
before saving it. Gemini isn't used when someone asks a question.

**Kokoro**, an open text-to-speech model, speaks the narration in the demo video. It is not a team member's voice.

**ChatGPT, Claude and Gemini chat** were used by team members for copy editing and brainstorming
during the Round 1 pitch. They aren't part of the product.

## What we did ourselves

We chose which sources to trust, decided to drop any date that can't be found in the notice,
wrote the demo story, picked the visual direction, made the presentation and did the acceptance
testing. AI tools did most of the implementation and debugging.
