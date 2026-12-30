---
name: KabTak
description: An official notice, already read for you, with the line that matters highlighted.
colors:
  saffron: "#c8551b"
  highlighter: "#ffe9a8"
  verified-green: "#2e7d43"
  closed-red: "#b3382c"
  link-blue: "#2c5aa0"
  paper: "#f6f2e9"
  paper-shade: "#efe9db"
  sheet: "#fffdf7"
  ink: "#1c1913"
  ink-soft: "#4a4437"
  ink-faint: "#8a8172"
  rule: "#d8d0be"
typography:
  display:
    fontFamily: "'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif"
    fontSize: "52px"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "-1.5px"
  wordmark:
    fontFamily: "'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif"
    fontSize: "44px"
    fontWeight: 800
    letterSpacing: "-1px"
  title:
    fontFamily: "'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif"
    fontSize: "17px"
    fontWeight: 600
  body:
    fontFamily: "'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif"
    fontSize: "15.5px"
    fontWeight: 400
    lineHeight: 1.5
  note:
    fontFamily: "'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif"
    fontSize: "13px"
    fontWeight: 400
  label:
    fontFamily: "ui-monospace, Menlo, monospace"
    fontSize: "11px"
    fontWeight: 400
    letterSpacing: "2px"
rounded:
  sheet: "3px"
  control: "4px"
  pill: "999px"
components:
  button-ask:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    padding: "0 26px"
  button-ask-hover:
    backgroundColor: "{colors.saffron}"
    textColor: "{colors.paper}"
  input-ask:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "15px 16px"
  answer-card:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sheet}"
    padding: "30px 30px 24px"
  status-open:
    textColor: "{colors.verified-green}"
    rounded: "{rounded.sheet}"
    padding: "5px 12px"
  status-closed:
    textColor: "{colors.closed-red}"
    rounded: "{rounded.sheet}"
    padding: "5px 12px"
  exact-line:
    backgroundColor: "{colors.highlighter}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    padding: "10px 14px"
  verified-stamp:
    textColor: "{colors.verified-green}"
    rounded: "{rounded.sheet}"
    padding: "3px 10px"
  match-chip:
    backgroundColor: "{colors.paper-shade}"
    textColor: "{colors.ink-soft}"
    rounded: "{rounded.pill}"
    padding: "3px 12px"
  ledger-row:
    textColor: "{colors.ink}"
    padding: "13px 4px"
  ledger-row-hover:
    backgroundColor: "{colors.paper-shade}"
---

# Design System: KabTak

## Overview

**Creative North Star: "The Marked-Up Notice"**

KabTak looks like an official notice that someone careful has already read for you. The key line is highlighted, old dates are struck through but still legible, and a stamp shows the line was checked. Each mark does a job: the highlighter is the evidence, the strike is the history, the stamp is the check.

The page is warm paper with near-black ink and one bookish serif. A small monospace voice labels the parts, the way a form labels its fields. Colour is scarce and has fixed meanings, so a reader can tell open from closed, and proof from commentary, at a glance.

It rejects three looks. It is not an AI chatbot: no bubbles, sparkles or typing effects, because no AI answers the question. It is not a government portal: no link walls, scrolling tickers or emblems, and nothing that suggests official endorsement. It is not a SaaS dashboard: no cool greys, rounded metric cards or gradients used as decoration.

**Key Characteristics:**
- One narrow column on dotted warm paper
- The date is the largest thing on the page
- Highlighter yellow marks official words and the date that holds
- Replaced dates are struck through, never removed
- Hard paper shadows on two objects only

## Colors

Warm paper and ink, with a few working colours that each mean one thing.

### Primary
- **Saffron** (`saffron`): the brand accent. Used for कब तक?, days left, upcoming dates in the Ledger, the "today's date" tick, the card's striped top edge, and hover on buttons and links.

### Secondary
- **Highlighter** (`highlighter`): the marker pen. Sits behind the exact official line and the current date in the replaced-date chain.

### Tertiary
- **Verified Green** (`verified-green`): the Open status and the verified stamp.
- **Closed Red** (`closed-red`): the Closed status, days since closing, the strike through a replaced date, and error text.
- **Link Blue** (`link-blue`): anything that can be followed, including example questions and source links.

### Neutral
- **Paper** (`paper`): page background, under a faint dot grid (1px dots of `#00000008`, every 22px).
- **Paper Shade** (`paper-shade`): match chips and Ledger row hover.
- **Sheet** (`sheet`): the lighter surface of the ask bar and answer card. Written as a literal in the CSS, not yet a variable.
- **Ink** (`ink`): main text, the ask bar border and the button.
- **Ink Soft** (`ink-soft`): tagline, scheme name and supporting text.
- **Ink Faint** (`ink-faint`): labels, notes and timestamps.
- **Rule** (`rule`): hairlines, card border and the ask bar shadow.

### Named Rules
**The Highlighter Rule.** Highlighter marks only the official words or the date that holds today. If it is not evidence, it is not yellow.

**The Fixed Meaning Rule.** Green means open or verified, red means closed or replaced, blue means you can follow it. None of them is used for decoration.

**Known gap.** Two text colours fall below the WCAG AA contrast of 4.5:1 at the small sizes they are used: Ink Faint (3.4:1 on Paper, 3.8:1 on Sheet) and Saffron (3.9:1 on Paper, 4.3:1 on Sheet). No accessibility standard has been chosen, so this is recorded and not yet resolved.

## Typography

**Display and Body Font:** Iowan Old Style, then Palatino Linotype, Palatino, Georgia, and the system serif
**Label Font:** the system monospace (`ui-monospace`, then Menlo)

One old-style serif carries everything a person reads. Monospace is the clerk's voice: field labels, scheme keys and the stamp. No web fonts are loaded, so the serif changes by device. Apple devices show Iowan Old Style; phones and Linux machines without these fonts use their default serif.

### Hierarchy
- **Display** (800, 52px, 1.05, -1.5px): the answer date. One per answer.
- **Wordmark** (800, 44px, -1px): "KabTak", with कब तक? beside it in Saffron (400, 30px).
- **Title** (600, 17px): days left or days since closing.
- **Body** (400, 14.5px to 16.5px, line height 1.45 to 1.6): tagline, question field, exact line and Ledger names. The exact line is always italic, in quotation marks.
- **Note** (400, 12.5px to 13.5px, often italic): kind of date, source, last checked and footer.
- **Label** (400, 11px, 2px tracking, uppercase): names each part of the answer card. The Ledger heading is the larger version (600, 13px, 3px tracking).

### Named Rules
**The Date First Rule.** Nothing on the page is larger than the answer date.

**The Clerk's Voice Rule.** Monospace labels the record and never speaks to the reader. Sentences are always serif.

## Layout

A single centred column, 760px wide at most, with padding of 44px above, 22px at the sides and 90px below. The order is fixed: masthead, ask bar, example questions, answer, Ledger, footer.

Spacing is set by hand per element; there is no spacing scale. Parts inside the answer card sit 14px to 20px apart, and the Ledger starts 40px below the answer.

There are no breakpoints. Rows wrap as space runs out. At 375px wide the page holds without sideways scrolling, and the 52px date wraps to three lines.

## Elevation & Depth

Flat paper, with two objects lying on top of it. Their shadows are hard-edged and offset down and to the right, like a sheet on a desk. Everything else is separated by rules and borders.

### Shadow Vocabulary
- **Ask bar** (`box-shadow: 4px 4px 0 #d8d0be`): solid offset in the Rule colour.
- **Answer sheet** (`box-shadow: 0 1px 0 #d8d0be, 6px 8px 0 rgba(28,25,19,0.05)`): a thin bottom edge and a faint offset.

### Named Rules
**The Two Objects Rule.** Only the ask bar and the answer card cast a shadow. Everything else stays flat on the page.

**The No Blur Rule.** Shadows have hard edges. A soft, blurred shadow belongs to a different product.

## Shapes

Corners are nearly square, as if cut from paper: 3px on the answer card, status mark and stamp, 4px on the ask bar. The match chip is the only pill.

Lines carry meaning. A 3px double rule closes the masthead. Solid 1px rules divide Ledger rows. Dashed lines separate the date history and underline example questions. A 2px solid outline is kept for the ask bar, the status mark and the stamp.

Two details are signatures: the 5px striped edge along the top of the card, in 22px blocks of Saffron and Ink, and the stamp's slight tilt of -1.5 degrees.

## Components

### Buttons
Plain and heavy, joined to the field it acts on.
- **Shape:** fills the right end of the ask bar and takes its corners from it.
- **Default:** Ink background, Paper text (700, 16px), padding 0 26px.
- **Hover:** Saffron background, changing instantly.
- **Disabled:** half opacity with a wait cursor while an answer loads.
- **Focus:** browser default. No custom style exists.

### Inputs
One question field, drawn like a form box.
- **Style:** Sheet background, 2px Ink border around the field and button together, 4px corners, hard shadow.
- **Placeholder:** a real example question, in italic Ink Faint.
- **Focus:** the outline is removed and nothing replaces it. This is a gap, not a pattern to copy.

### Example Questions
Link Blue text with a dashed underline, turning Saffron on hover. Selecting one fills the field and asks it. They are not reachable by keyboard yet.

### Chips
Quiet quotations, not controls. The match chip shows an eligibility phrase copied from the notice, in italic and quotation marks, on Paper Shade with a 1px Rule border. It has no interactive states.

### Cards
The answer card is the marked-up notice itself.
- **Style:** Sheet background, 1px Rule border, 3px corners, striped top edge, answer sheet shadow, padding 30px 30px 24px.
- **Order:** status and kind of date, the date, days left, scheme name, why it matches, the exact line and stamp, source, what it replaced, other dates.
- **No match:** the same card with centred text that says no checked notice covers the question, then lists what the Ledger holds.

### Status Mark
OPEN or CLOSED in tracked capitals (800, 13px, 1.5px tracking) inside a 2px outline of the same colour. The word always appears; colour never carries the status alone.

### The Exact Line (signature)
The official sentence in italic on a highlighter strip that fades at both ends, like a marker stroke. The stamp sits directly beneath it: monospace capitals in a 2px Verified Green outline, slightly tilted.

### Replaced-Date Chain (signature)
Earlier dates run left to right, oldest first, joined by arrows. Each is Ink Faint with a 2px Closed Red strike, links to its own notice and carries a small "proof" tick. The chain ends on the current date, highlighted and unstruck.

### The Ledger
A ruled list with no boxes. The scheme name is on the left with its key beneath in monospace; the date is on the right. Upcoming dates are Saffron, past dates are struck through. Hover fills the row with Paper Shade. Selecting a row asks about that scheme. Rows are not reachable by keyboard yet.

### Loading and Errors
Loading is one line of italic Ink Faint text, such as "reading checked notices…". Errors are one line of Closed Red text. There are no spinners or skeletons, and nothing on the page animates.

## Do's and Don'ts

### Do:
- **Do** keep the answer date the largest element on the page (52px, 800).
- **Do** set official wording in italic, in quotation marks, on Highlighter (#ffe9a8).
- **Do** strike replaced dates in Closed Red (#b3382c) and keep them readable and linked.
- **Do** pair every status colour with its word: OPEN or CLOSED.
- **Do** label parts of a record in 11px uppercase monospace with 2px tracking.
- **Do** keep content in the single 760px column.

### Don't:
- **Don't** use chat bubbles, sparkles, typing effects or anything else that suggests an AI is answering.
- **Don't** use link walls, scrolling tickers, emblems or anything that suggests government endorsement.
- **Don't** use cool greys, rounded metric cards or decorative gradients.
- **Don't** put Highlighter (#ffe9a8) behind anything that is not official wording or the current date.
- **Don't** show the verified stamp on anything that has not passed the check against the saved page.
- **Don't** add shadows beyond the ask bar and answer card, or blur the ones there.
