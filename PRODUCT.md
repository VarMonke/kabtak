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

- One page: ask a question, read one answer, open the official page to confirm. Below it, a list shows every scheme on record.
- People ask in English or in Hinglish typed in English letters ("csss form kab tak bhar sakte hain").
- Answers can be sent on over WhatsApp. A shared message carries the date it was seen and a link back, because forwards outlive the dates in them.
- Users are told to confirm on the official portal before acting. KabTak does not take applications.
- Shown to judges as a live site, a recorded demo (`final/kabtak-demo.mp4`, 3 min 23 s), and a slide deck with screenshots of the answer card.

## Capabilities and Constraints

**An answer can contain:** open or closed status, the last date, days left or days since closing, the scheme name, the quoted official line, a link to the source page, when it was last checked, the replaced dates with links, other dates for the same scheme, and the eligibility phrases that matched the user's situation.

**When several schemes match equally,** KabTak lists them and asks which one, because similar names can have different dates.

**When nothing matches,** KabTak says it does not have that one yet and lists the schemes it does have. It never guesses.

**Kinds of date:** student last date, institute verification, L2 verification, renewal last date, in force from. These are different deadlines and must not be presented as one another.

**Coverage today:** every central scheme on the National Scholarship Portal (NSP) scheme list (31 on 31 December 2026), plus NSP announcements and four Press Information Bureau (PIB) releases. State schemes on NSP are not covered. Sources are checked once a day. Broader notices such as eGazette are planned, not available. The interface must not imply wider coverage than the scheme list holds.

**Technical:** a FastAPI service with SQLite (Postgres through `DATABASE_URL`). It serves one vanilla HTML/CSS/JS file, `backend/app/static/index.html`, with no build step. An empty database refills itself on first boot, so the scheme list can be briefly empty.

**Languages:** the interface is in English and Hindi, and remembers the choice. Scheme names and official lines stay as published. Questions must contain English letters or numbers: a question written only in Hindi script is not understood yet, and the page says so. The Hindi wording has not been reviewed by a fluent reader.

**Links:** each question has its own address (`/?q=...`), so an answer can be shared or refreshed.

**Terms:** "Schemes we track" (the scheme list, `ledger` in the code), "What the notice says" (the quoted official sentence), "Date changes" (the current date and the ones before it).

**Undecided:** languages beyond English and Hindi; any life after the hackathon.

## Brand Commitments

- Name: KabTak, paired with कब तक?. "Manthan" was the Round 1 working name and is retired.
- Line used in the pitch and deck: "You do the hard part. We do the boring part."
- Voice in the product: the way a helpful senior would text you. Short everyday words, "we" for the team, and open about what is missing. No em dashes, slogans, paired contrasts ("not X, but Y") or grand names for ordinary things.

## Evidence on Hand

- Live site: kabtak.varmonke.com. Public repo: github.com/VarMonke/kabtak.
- Screenshots of real answers: `final/shots/answer-csss.png`, `final/shots/answer-nmmss.png`, `final/shots/persona-grade11.png`. Taken from the live site on 31 December 2026.
- Real replaced-date chain for NMMSS 2026-27 student applications: 30 September, then 31 October, then 15 November 2026, each from its own PIB release. On 31 December 2026 the NSP scheme list showed it open till 31 December.
- Notes on every data source: `docs/recon.md`.

**Say it this way:**
- The NMMSS last date moved four times, starting from 31 August. That first date comes from press reports (Free Press Journal, Careers360, August 2026). We hold no official notice for it, so the product's history starts at 30 September and shows three moves. The scheme list also gives 31 August as the renewal last date.
- The first two extensions were announced the day after the last date passed. The third was posted at 5:57 PM on the last day itself.
- 11,085 more fresh applications came in between 31 August and 30 October 2026: 90,483 (PIB 2330936) minus 79,398 (PIB 2305633). The releases do not say why those students applied when they did.

**Not available, do not invent:** testimonials, user numbers, press coverage, or endorsement by any ministry or portal.

## Product Principles

1. Proof travels with the answer. No date appears without its official line and a link to the source.
2. "We don't know" is a valid answer. Say so plainly and show what is on record.
3. Today is the reference point. Open, closed and days left are always worked out against the current date.
4. Show what changed. A replaced date is useful evidence, not clutter to hide.
5. Accept the user's own words. Nobody should need a scheme's acronym to find it.

## Accessibility & Inclusion

No formal standard has been chosen. In practice the page works by keyboard, announces answers to screen readers, keeps text at 4.5:1 contrast or better, respects reduced motion, and holds down to 320px wide. New work should not fall below that.
