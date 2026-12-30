---
name: KabTak
description: A quiet, precise answer page with a kolam at its doorstep.
colors:
  rani: "#b0125b"
  rani-deep: "#8f0c49"
  open-green: "#18794e"
  soon-amber: "#8f5600"
  closed-red: "#c02a2f"
  focus-blue: "#0068d6"
  ground: "#ffffff"
  hover: "#f5f5f5"
  line: "#e8e8e8"
  line-strong: "#d4d4d4"
  text: "#171717"
  text-secondary: "#404040"
  text-muted: "#595959"
  rani-dark: "#f27bb0"
  rani-fill-dark: "#bd1a68"
  rani-fill-hover-dark: "#d02a7a"
  open-green-dark: "#4cc38a"
  soon-amber-dark: "#f0a83c"
  closed-red-dark: "#ff7b80"
  focus-blue-dark: "#52a8ff"
  ground-dark: "#0c0c0c"
  raised-dark: "#141414"
  hover-dark: "#1a1a1a"
  line-dark: "#262626"
  line-strong-dark: "#3a3a3a"
  text-dark: "#ededed"
  text-secondary-dark: "#c2c2c2"
  text-muted-dark: "#a3a3a3"
typography:
  date:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "44px"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.03em"
  date-narrow:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "36px"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.03em"
  intro:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "30px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  intro-narrow:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "28px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  message:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "-0.02em"
  reading:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.65
  body:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 500
    lineHeight: 1.33
  small:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
  key-hint:
    fontFamily: "Geist, Poppins, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 400
rounded:
  key: "4px"
  control: "6px"
  field: "10px"
components:
  button-ask:
    backgroundColor: "{colors.rani}"
    textColor: "{colors.ground}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    height: "36px"
    padding: "0 16px"
  button-ask-hover:
    backgroundColor: "{colors.rani-deep}"
  button-primary:
    backgroundColor: "{colors.rani}"
    textColor: "{colors.ground}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    height: "40px"
    padding: "0 16px"
  button-primary-hover:
    backgroundColor: "{colors.rani-deep}"
  button-quiet:
    textColor: "{colors.text}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    height: "40px"
    padding: "0 16px"
  button-quiet-hover:
    backgroundColor: "{colors.hover}"
  field-ask:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.text}"
    typography: "{typography.body}"
    rounded: "{rounded.field}"
    height: "52px"
    padding: "0 8px 0 16px"
  chip-example:
    textColor: "{colors.text-secondary}"
    typography: "{typography.small}"
    rounded: "{rounded.control}"
    padding: "6px 11px"
  proof:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.text}"
    typography: "{typography.reading}"
    rounded: "{rounded.field}"
    padding: "20px"
  ledger-row:
    textColor: "{colors.text}"
    rounded: "{rounded.control}"
    padding: "12px"
  ledger-row-hover:
    backgroundColor: "{colors.hover}"
---

# Design System: KabTak

## Overview

**Creative North Star: "The Morning Kolam"**

A kolam is drawn at the doorstep each morning, dot by dot, and by the next day it has to be drawn again. KabTak treats a deadline the same way: it is true today, and it gets checked again. The drawing sits at the edge of a very quiet page, and the page itself is all answer.

The interface takes its craft from Linear and Vercel: one narrow column, sharp small type, thin lines and almost no colour. What makes it Indian does a job. Hindi is a full second language, example questions are written the way people type, and answers are made to be sent on WhatsApp.

It is not an AI chatbot, so there are no bubbles, sparkles or typing effects. It is not a government site, so there is no tricolour, emblem or link wall. It is not a metrics dashboard, so there are no stat cards or decorative gradients. The earlier cream paper, serif type and stamp look is retired.

**Key Characteristics:**
- One 640px column, with the answer directly under the search field
- Neutral greys and one accent, rani pink
- Dots and thin lines shared by the kolam, the status marks and the date history
- English and Hindi as equals
- Light and dark themes, starting from the device setting

## Colors

Neutral greys carry the page. Rani pink marks what is KabTak's own, and three status colours say whether a date still holds.

### Primary
- **Rani** (`rani`; `rani-dark` for text and lines in dark mode): कब तक? in the wordmark, the kolam, the date inside the official line, the current date in the history, and the Ask and Open official page buttons. Hover deepens it to `rani-deep`. Dark mode fills the buttons with `rani-fill-dark`.

### Secondary
- **Open Green** (`open-green`): open, with more than a week left.
- **Soon Amber** (`soon-amber`): open, with seven days or fewer left.
- **Closed Red** (`closed-red`): closed, and error text.

### Tertiary
- **Focus Blue** (`focus-blue`): the keyboard focus ring, and nothing else.

### Neutral
- **Ground** (`ground`): the page. In dark mode, raised surfaces sit one step lighter (`raised-dark`).
- **Hover** (`hover`): row and quiet button hover, and loading bars.
- **Line** (`line`) and **Line Strong** (`line-strong`): dividers and borders; the stronger one is for the search field, buttons, examples and the history line.
- **Text** (`text`), **Text Secondary** (`text-secondary`), **Text Muted** (`text-muted`): three steps of emphasis. Muted is the lightest text allowed.

### Named Rules
**The One Accent Rule.** Rani is the only brand colour. A new element that needs emphasis uses weight or position first.

**The Say It Too Rule.** A status colour always comes with its words, and closed marks are hollow while open marks are solid. Colour never carries the status alone.

**The Readable Grey Rule.** Every text colour is at least 4.5:1 on the surface behind it, in light and dark, hover included. The two greys are at least 6:1.

## Typography

**Interface Font:** Geist, with the system sans as fallback
**Hindi Font:** Poppins, Devanagari characters only

One family does everything, ranked by size and weight. Both fonts are served from `backend/app/static/fonts`. Hindi characters load only when they appear on screen. Numerals are tabular so dates line up, except in the large answer date.

### Hierarchy
- **Date** (600, 44px, 1.15, -0.03em; 36px on phones): the answer. One per page.
- **Intro** (600, 30px, 1.2, -0.03em; 28px on phones): the opening line, before a question is asked.
- **Message** (600, 20px, 1.3): the no-match heading.
- **Scheme name** (500, 18px, 1.45): under the answer date.
- **Reading** (400, 17px, 1.65): the official line, in Text.
- **Body** (400, 16px, 1.55; 1.65 in Hindi): supporting sentences and the search field. The status above the date uses this size at 500, and the KabTak wordmark at 600.
- **Label** (15px): section headings at 600 in Text, buttons at 500, scheme rows and the date history at 400. Scheme names in the list are 16px on phones.
- **Small** (400, 14px): source details, example questions on wider screens and the footer. The time left in the list uses this size at 500.
- **Key hint** (400, 13px): the `/` shortcut mark only.

### Named Rules
**The Date First Rule.** Nothing on the page is larger than the answer date.

**The No Small Print Rule.** Nothing people need to read is smaller than 14px. If space runs short, trim the gaps, not the text.

**The Two Languages Rule.** Every interface string exists in English and Hindi. Scheme names and official lines stay exactly as published, in both.

**The Room for Matras Rule.** Hindi headings use a 1.4 line height and no negative tracking, and the Hindi answer date a 1.3 line height, so marks above and below the letters are not crowded.

## Layout

One centred column, 688px wide including 24px side padding. A 56px top bar holds the wordmark, the event note, the language switch and the theme button.

Before a question, the page shows the intro with the kolam beside it, the search field, example questions and the scheme list. After a question, the intro and examples leave and the answer takes their place, 40px below the field.

Parts of an answer sit 36px apart, and the scheme list 64px below. Groups are held together by space and thin lines, not boxes.

On screens wider than 600px, the start page fits the window without scrolling when the list is short, down to 640px tall. Its spacing and kolam shrink as the window gets shorter, and below 700px the border strip is left out.

There is one width breakpoint, at 600px. Below it, side padding drops to 16px, the kolam moves beside the intro heading and leaves the answer, the search field grows to 56px, buttons fill the width, notes in the date history move under their dates, scheme dates move under their names, and the event note and key hint are hidden. The page holds without sideways scrolling down to 320px.

## Elevation & Depth

Flat. Thin lines do the separating.

### Shadow Vocabulary
- **Field lift** (`box-shadow: 0 1px 2px rgba(0,0,0,.05), 0 4px 12px rgba(0,0,0,.04)`): the search field only. Dark mode uses `0 1px 2px rgba(0,0,0,.4)`.

### Named Rules
**The One Lift Rule.** Only the search field casts a shadow, because it is the one place to act.

## Shapes

Corners are gently rounded: 10px on the search field and the official line, 6px on buttons, examples and Scheme rows, 4px on the key hint. Borders are 1px.

The dot and the line are the shared form. A kolam is a grid of dots with looping lines around them. A status is an 8px dot. A date history is dots joined by a line.

## Components

### Buttons
Small and exact.
- **Ask:** Rani fill, white text, 36px tall, 6px corners, inside the search field. Hover deepens the fill. While an answer loads it drops to half opacity with a wait cursor and keeps keyboard focus.
- **Primary** (Open official page): Rani fill, white text, 40px tall, 48px and full width on phones. One per answer, first under the date. It is left out when a notice has no web address.
- **Quiet** (share, language, theme): 1px border, no fill; hover fills with Hover. Share matches the primary button in size. The language switch is 36px tall and always shows the other language's name in its own script. The theme button is a 36px square showing the theme it switches to: a moon in light, a sun in dark. Both are 44px on phones. A choice is remembered. Switching back to the device's own theme makes the page follow the device again.
- **Focus:** a 2px Focus Blue ring, 2px clear of the control.

### Chips
Example questions the visitor can press. 1px Line Strong border, Text Secondary, 14px; 15px and 44px tall on phones. Hover fills with Hover and darkens the text. At least one example is in Hinglish, and each should be a question KabTak can answer.

### Inputs
One search field, 52px tall, with a search icon, the `/` hint and the Ask button inside. Hover darkens the border. Focus turns the border to Text and doubles it to 2px. Pressing `/` anywhere moves focus here. Phones get a shorter hint so it is never cut off.

### Navigation
The wordmark returns to the start. Every question has its own address, so back, refresh and sharing work.

### The Kolam (signature)
A diamond of 25 dots with looping lines, 1.5 units thick on a 184-unit canvas.
- **Intro:** 120px to 168px depending on window height, drawn once in 1.2 seconds as the page opens. 88px on phones.
- **Answer:** 116px. Full colour while the scheme is open, faded to Line Strong once it has closed. It is decoration, so the words beside it always say the same thing.
- **Border:** a 48px repeating strip along the foot of the page, left out of the start page on windows under 700px tall.

### The Official Line (signature)
The quoted sentence in a bordered block, in Text, with the answer's date picked out in Rani at 600. A thin line divides it from the check mark, source and time checked. If the date's wording is not found in the sentence, nothing is picked out.

### Date History (signature)
Dates run downward, oldest first, joined by a line. Replaced dates are hollow dots and struck text. The current date is a solid Rani dot at 600. Each row says how many days the date moved and links to its own notice.

### Scheme List
A ruled list of every scheme, open ones first. Each row has a status dot, the scheme name, the date and the time left or passed in its status colour. Under an answer the list is titled "Other schemes we track" and leaves out the scheme on screen. A date that is not the student last date says what it is. The whole row is a button, and choosing one moves focus to the answer.

### Loading, Empty and Error
Three grey bars appear only if an answer takes longer than 0.2 seconds. No match says so plainly and points to the scheme list. Errors are one line of Closed Red text that says what to do next. All of them are announced to screen readers.

### Motion
An answer rises 4px as it fades in, over 0.18 seconds. Hover changes take 0.15 seconds. The kolam is the only drawn animation. All of it stops when the device asks for reduced motion.

## Do's and Don'ts

### Do:
- **Do** keep the answer directly under the search field, in the single 640px column.
- **Do** write every new interface string in both English and Hindi.
- **Do** quote official wording exactly, whichever language is on.
- **Do** include the date it was seen in anything made to be forwarded.
- **Do** pair every status colour with its words.
- **Do** build new drawings from kolam dots and lines, in Rani (#b0125b) and Text (#171717).

### Don't:
- **Don't** use the tricolour, national emblems or anything that suggests government endorsement.
- **Don't** use chat bubbles, sparkles, typing effects or anything that suggests an AI is answering.
- **Don't** add a second accent colour, or large blocks of saturated colour.
- **Don't** use weights above 600.
- **Don't** add stat cards, decorative gradients, or shadows beyond the search field.
- **Don't** bring back the cream paper, serif type, striped edge or stamp.
- **Don't** colour a kolam in full beside a scheme that has closed.
