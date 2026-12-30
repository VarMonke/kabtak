# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Anyone in India tracking a government notice: citizens, students, journalists and businesses. They arrive with one question, usually "is this still open?" or "which last date holds now?", and need an answer they can act on and check.

Scholarship applicants are the first audience served in practice, because scholarship notices are the only dataset loaded today. Some of them know the scheme name; others only describe their situation ("i'm in grade 11 and can't pay my fees").

CodeSolstice 2026 judges are the audience for the current release. They try the live site themselves with their own questions.

## Product Purpose

KabTak (कब तक?, "until when?") answers a question about a government notice with today's last date, the dates it replaced, and the exact line on the official page that says so.

It exists because official deadlines move, extension notices often do not say what they replace, and a page with an expired date looks the same as a page with a current one.

Success for this release is a working, reproducible entry for CodeSolstice 2026 (theme: Decode the Boring). It is judged on innovation, problem impact, technical feasibility, working product and presentation. There are no commitments beyond the hackathon.

## Positioning

AI reads the notice; plain code decides what you see. A language model proposes dates from saved official pages, and code ships a date only when its sentence matches the saved page. Answering a question uses no AI: it is a database lookup over checked records.

Portals show a date. KabTak shows whether that date still holds, and the chain of dates it replaced, each linked to its own official notice.

## Operating Context

- One page: ask a question, read one answer, open the official page to confirm. Below it, the Ledger lists every scheme on record.
- Users are told to confirm on the official portal before acting. KabTak does not take applications.
- Shown to judges as a live site, a recorded demo of about four minutes, and a slide deck with screenshots of the answer card.

## Capabilities and Constraints

**An answer can contain:** open or closed status, the last date, days left or days since closing, the scheme name, the quoted official line, a link to the source page, when it was last checked, the replaced dates with links, other dates for the same scheme, and the eligibility phrases that matched the user's situation.

**When nothing matches,** KabTak says no checked notice covers the question and lists the schemes it does hold. It never guesses.

**Kinds of date:** student last date, institute verification, L2 verification, renewal last date, in force from. These are different deadlines and must not be presented as one another.

**Coverage today:** scholarship notices from the National Scholarship Portal (NSP) and Press Information Bureau (PIB) releases, covering a handful of schemes. Broader notices such as eGazette are planned, not available. The interface must not imply wider coverage than the Ledger holds.

**Technical:** a FastAPI service with SQLite (Postgres through `DATABASE_URL`). It serves one vanilla HTML/CSS/JS file, `backend/app/static/index.html`, with no build step. An empty database refills itself on first boot, so the Ledger can be briefly empty.

**Terms:** "the Ledger" (schemes on record), "the exact line" (the quoted official sentence), "what it replaced" (the chain of earlier dates), "checked" (when the source was last read).

**Undecided:** interface languages beyond English; any life after the hackathon.

## Brand Commitments

- Name: KabTak, paired with कब तक?. "Manthan" was the Round 1 working name and is retired.
- Line used in the pitch and deck: "You do the hard part. We do the boring part."
- Voice in the product: plain, short, and open about what it does not know.

## Evidence on Hand

- Live site: kabtak.varmonke.com. Public repo: github.com/VarMonke/kabtak.
- Screenshots of real answers: `final/shots/answer-csss.png`, `final/shots/answer-nmmss.png`, `final/shots/persona-grade11.png`.
- Real replaced-date chain for NMMSS 2026-27 student applications: 30 September, then 31 October, then 15 November 2026, each from its own PIB release.
- Notes on every data source: `docs/recon.md`.

**Check before reusing:**
- The README, deck and video script say the NMMSS deadline moved three times, starting from 31 August. The product records 31 August as the renewal last date, a different kind of deadline, and shows two moves for student applications.
- "11,085 students applied after the first deadline" has no source recorded in the repo.

**Not available, do not invent:** testimonials, user numbers, press coverage, or endorsement by any ministry or portal.

## Product Principles

1. Proof travels with the answer. No date appears without its official line and a link to the source.
2. "We don't know" is a valid answer. Say so plainly and show what is on record.
3. Today is the reference point. Open, closed and days left are always worked out against the current date.
4. Show what changed. A replaced date is useful evidence, not clutter to hide.
5. Accept the user's own words. Nobody should need a scheme's acronym to find it.

## Accessibility & Inclusion

No standard or specific user needs have been decided yet.
