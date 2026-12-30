# Contribution note — CodeSolstice Round 2

## Team roles
*(edit the human parts — this is the honest skeleton)*

- **Devesh Kedia** — pitch narrative, presentation design, [fill in]
- **Sreyash Satpathy** — [fill in]
- **Varshith S Reddy** — product direction, source research, live deployment, demo recording
- **Yatharth Gupta** — [fill in]

## AI tools used, and exactly where

**Devin (Cognition) — primary development agent.** The bulk of the Round 2 codebase was written
by Devin in pair-programming sessions with the team:

- Architecture implementation: fetchers (NSP, PIB), SQLite storage layer, FastAPI service, UI
- The extraction pipeline: Gemini-backed proposal extraction, verbatim verification, supersession
  linking — iterated against real government notices
- Deployment: VPS provisioning, systemd service, self-healing bootstrap
- Persona/eligibility matching: natural-language situation queries matched to verbatim-verified eligibility phrases
- This contribution note's skeleton and the demo video script structure

**Claude Code (Anthropic) — interface redesign.** Used on 30 December for the current web interface,
directed by a team member who chose the visual direction and rejected earlier versions:

- The redesigned page: layout, light and dark themes, kolam artwork, keyboard and screen reader support
- The Hindi interface text, WhatsApp sharing and per-answer links
- `DESIGN.md` and `PRODUCT.md`

**Gemini 3.5 Flash-Lite (Google) — inside the product itself.** Used at runtime for exactly one
job: reading saved official notices and proposing structured facts (scheme, dates, verbatim
sentences). Proposals are accepted only if plain code verifies them against the source text;
the model is never in the answering path.

**ChatGPT/Claude/Gemini consumer chat** — used ad hoc by team members for copy editing and
brainstorming during Round 1 pitch preparation. [edit to taste]

## What humans did vs what AI did

The judgment calls were human: which sources to trust, the decision that verification must be
verbatim-or-drop, the demo narrative, all design and presentation work, and every acceptance
test. The typing was largely machine: implementation, debugging, and iteration speed came from
the AI pair-programmer. We consider this division — humans decide what's true, machines do the
boring part — to be the point of the product itself.
