#!/usr/bin/env python3
"""Generate the Manthan pitch deck (CodeSolstice Round 1)."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# --- palette ---
INK = RGBColor(0x0D, 0x13, 0x21)       # deep navy background
INK2 = RGBColor(0x16, 0x1F, 0x33)      # panel navy
SAFFRON = RGBColor(0xF4, 0x9C, 0x2B)   # accent
TEAL = RGBColor(0x3F, 0xC1, 0xC9)      # secondary accent
WHITE = RGBColor(0xF2, 0xF4, 0xF8)
GREY = RGBColor(0x9A, 0xA5, 0xB8)
RED = RGBColor(0xE8, 0x5D, 0x5D)
FONT = "Arial"

SW, SH = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width = SW
prs.slide_height = SH
BLANK = prs.slide_layouts[6]


def slide():
    s = prs.slides.add_slide(BLANK)
    bg = s.shapes.add_shape(1, 0, 0, SW, SH)  # rectangle
    bg.fill.solid()
    bg.fill.fore_color.rgb = INK
    bg.line.fill.background()
    bg.shadow.inherit = False
    return s


def box(s, x, y, w, h):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.text_frame.word_wrap = True
    return tb.text_frame


def para(tf, text, size, color=WHITE, bold=False, first=False, align=PP_ALIGN.LEFT,
         space_after=6, bullet=False, italic=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    run = p.add_run()
    run.text = ("•  " if bullet else "") + text
    f = run.font
    f.size = Pt(size)
    f.color.rgb = color
    f.bold = bold
    f.italic = italic
    f.name = FONT
    return p


def kicker(s, text):
    tf = box(s, 0.9, 0.45, 11.5, 0.4)
    para(tf, text.upper(), 13, SAFFRON, bold=True, first=True)


def title(s, text, y=0.8, size=32):
    tf = box(s, 0.9, y, 11.5, 1.0)
    para(tf, text, size, WHITE, bold=True, first=True)


def rule(s, y=1.55):
    ln = s.shapes.add_shape(1, Inches(0.92), Inches(y), Inches(1.6), Pt(3))
    ln.fill.solid()
    ln.fill.fore_color.rgb = SAFFRON
    ln.line.fill.background()
    ln.shadow.inherit = False


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def footer(s, n):
    tf = box(s, 11.6, 7.0, 1.4, 0.35)
    para(tf, f"manthan · {n}/6", 10, GREY, first=True, align=PP_ALIGN.RIGHT)


# ============ SLIDE 1 — TITLE ============
s = slide()
accent = s.shapes.add_shape(1, 0, 0, Inches(0.18), SH)
accent.fill.solid(); accent.fill.fore_color.rgb = SAFFRON; accent.line.fill.background()
accent.shadow.inherit = False

tf = box(s, 1.0, 1.1, 11.3, 1.1)
para(tf, "MANTHAN", 54, WHITE, bold=True, first=True)
tf = box(s, 1.05, 2.15, 11.3, 0.6)
para(tf, "You do the hard part. We do the boring part.", 22, SAFFRON, bold=True, first=True)

tf = box(s, 1.05, 3.15, 11.3, 1.4)
para(tf, "“India publishes half a million open datasets — and the legal record of everything", 20, WHITE, italic=True, first=True)
para(tf, "the government does sits in unsearchable PDFs. Good luck using any of it.”", 20, WHITE, italic=True)

tf = box(s, 1.05, 5.1, 11.3, 1.6)
para(tf, "CodeSolstice 2026 · Theme: Decode the Boring", 15, TEAL, bold=True, first=True)
para(tf, "Team: [name 1 · name 2 · name 3 · name 4]", 14, GREY)
para(tf, "An agent-driven pipeline that discovers, verifies and reconciles government data — continuously.", 14, GREY)
notes(s, "The tagline IS the theme — the boring part is the product. Open with the hook: everyone has "
         "hit a dead government link or a scheme page with no deadline. Then the twist — the deadlines "
         "exist, they're just buried in gazette PDFs nobody can search.")
footer(s, 1)

# ============ SLIDE 2 — PROBLEM ============
s = slide()
kicker(s, "Problem statement")
title(s, "The data exists. Using it is a nightmare.")
rule(s)

tf = box(s, 0.9, 1.8, 5.9, 3.1)
para(tf, "The scatter — as of Dec 2026:", 15, TEAL, bold=True, first=True)
for t in [
    "data.gov.in — 358k+ resources, 162k APIs",
    "NDAP (NITI Aayog) — 6,362 datasets, 53 ministries",
    "myScheme — 5,020+ central & state schemes",
    "API Setu — 6,400+ government APIs",
    "RBI DBIE — 20,000+ economic series",
    "~12 separate state portals (Karnataka: ~80k)",
    "eGazette — the legal record, as daily PDFs",
]:
    para(tf, t, 13.5, WHITE, bullet=True, space_after=4)

tf = box(s, 7.1, 1.8, 5.4, 4.6)
para(tf, "Three ways it breaks:", 15, RED, bold=True, first=True)
para(tf, "Siloed — 50+ portals, each with its own search, format and metadata. Nothing reconciles across them.", 13.5, WHITE, bullet=True, space_after=8)
para(tf, "Time-blind — deadlines, commencement dates and “valid till” live inside PDFs or are missing entirely. Stale data looks identical to fresh data.", 13.5, WHITE, bullet=True, space_after=8)
para(tf, "Rotting — portals restructure, links die, nobody tells you. Reconciling it all by hand is a full-time job nobody has.", 13.5, WHITE, bullet=True, space_after=8)
notes(s, "Half a million+ resources — not a niche problem. The third-party Tathya catalogue indexes "
         "411k+ links just trying to map the mess. Key line: the data is open but functionally inaccessible.")
footer(s, 2)

# ============ SLIDE 3 — USERS + SOLUTION ============
s = slide()
kicker(s, "Target users · Proposed solution")
title(s, "A living index, with a natural-language front door.")
rule(s)

tf = box(s, 0.9, 1.85, 5.9, 4.4)
para(tf, "Who hurts:", 15, TEAL, bold=True, first=True)
para(tf, "Businesses — miss one gazette notification in your sector and it's a legal liability. Today's fix: lawyers reading PDFs, or services costing lakhs", 13.5, WHITE, bullet=True, space_after=7)
para(tf, "Journalists — fact-checks and deadline tracking against primary sources", 13.5, WHITE, bullet=True, space_after=7)
para(tf, "Students & researchers — one dataset hunt becomes a week of portal-hopping", 13.5, WHITE, bullet=True, space_after=7)
para(tf, "Citizens — missing scheme benefits because the deadline was buried in a PDF", 13.5, WHITE, bullet=True, space_after=7)

tf = box(s, 7.1, 1.85, 5.4, 4.4)
para(tf, "Manthan answers in plain English:", 15, SAFFRON, bold=True, first=True)
para(tf, "“Which scholarships are open in Delhi right now?”", 15, WHITE, italic=True, space_after=10)
para(tf, "Every answer cites the canonical source and carries a freshness score — when it was published, when we last verified it, whether the link is alive.", 13.5, WHITE, bullet=True, space_after=8)
para(tf, "Not a chatbot that guesses — a pipeline that checks.", 14, TEAL, bold=True, space_after=8)
notes(s, "“Right now” is the operative phrase — no existing portal can answer time-aware questions. "
         "Position against hallucinating chatbots: we never invent data, every claim is backed by a "
         "verified source link.")
footer(s, 3)

# ============ SLIDE 4 — HOW IT WORKS / INNOVATION ============
s = slide()
kicker(s, "How it works · Innovation")
title(s, "Hybrid ingestion. Agents for the mess.")
rule(s)

tf = box(s, 0.9, 1.85, 11.5, 1.9)
para(tf, "Polite mirror — a respectful crawler pulls gazette PDFs (direct URLs, no auth) and open datasets into local storage once. Government servers never see agent traffic.", 13.5, WHITE, bullet=True, first=True, space_after=6)
para(tf, "Agent mesh, embarrassingly parallel — one LLM agent per ministry-month extracts structured records: ministry, citation, dates, subject, effective clauses. A multi-year backfill costs tens of dollars — the legal memory of the republic, indexed, for the price of a team lunch.", 13.5, WHITE, bullet=True, space_after=6)
para(tf, "Connector layer — data.gov.in keyed APIs + myScheme, normalized into the same temporal schema.", 13.5, WHITE, bullet=True, space_after=6)

tf = box(s, 0.9, 3.75, 11.5, 0.5)
para(tf, "Three things nobody else does:", 15, SAFFRON, bold=True, first=True)

tf = box(s, 0.9, 4.3, 3.7, 2.4)
para(tf, "1 · Temporal reconciliation", 14, TEAL, bold=True, first=True)
para(tf, "Every record carries valid-from / valid-till / last-verified. Queries are date-aware — expired schemes are marked dead, not silently served.", 12.5, WHITE, space_after=4)

tf = box(s, 4.85, 4.3, 3.7, 2.4)
para(tf, "2 · Continuous liveness", 14, TEAL, bold=True, first=True)
para(tf, "Agents re-verify source links on a schedule. Dead links are flagged — and auto-healed when a replacement exists.", 12.5, WHITE, space_after=4)

tf = box(s, 8.8, 4.3, 3.7, 2.4)
para(tf, "3 · Cross-source identity", 14, TEAL, bold=True, first=True)
para(tf, "The same dataset on three portals is merged into one record — conflicts surfaced, not hidden.", 12.5, WHITE, space_after=4)
notes(s, "Existing portals are single-source silos with static metadata. data.gov.in doesn't know what "
         "NDAP has; neither knows the gazette exists. We're not another portal — we're the "
         "reconciliation layer above all of them.")
footer(s, 4)

# ============ SLIDE 5 — TECH STACK ============
s = slide()
kicker(s, "Technology stack")
title(s, "Boring proven infra. Novel agent logic.")
rule(s)

rows = [
    ("Ingestion", "Python · httpx + Playwright · CKAN/NDAP/myScheme APIs · pdfplumber",
     "structured where possible, browser agents where forced"),
    ("Agents", "LLM function-calling loop · cheap extraction model + embeddings",
     "cost-feasible at hackathon scale, semantic dedupe"),
    ("Storage", "Postgres + pgvector", "relational truth and vector search in one"),
    ("Serving", "FastAPI · hybrid retrieval (keyword + vector) · RAG answers",
     "citations come free from retrieved records"),
    ("Frontend", "Next.js · freshness badges · source-linked answers", "demo-first UI"),
    ("Deploy", "Vercel + Render/Fly · public GitHub repo", "live link required by round 2"),
]
y = 1.95
for layer, stack, why in rows:
    tf = box(s, 0.9, y, 2.0, 0.5)
    para(tf, layer, 14, SAFFRON, bold=True, first=True)
    tf = box(s, 3.0, y, 6.1, 0.62)
    para(tf, stack, 12.5, WHITE, first=True)
    tf = box(s, 9.3, y, 3.4, 0.62)
    para(tf, why, 11.5, GREY, italic=True, first=True)
    y += 0.72

tf = box(s, 0.9, 6.45, 11.5, 0.5)
para(tf, "All AI tooling disclosed in the contribution note, per rules.", 12, GREY, italic=True, first=True)
notes(s, "Boring stack on purpose — the innovation is in the agent logic and reconciliation, not "
         "exotic infra. Everything here is buildable by a small team in 4 days.")
footer(s, 5)

# ============ SLIDE 6 — PLAN + CLOSE ============
s = slide()
kicker(s, "Four-day build plan")
title(s, "Four days. One undeniable demo.")
rule(s)

days = [
    ("Day 1", "Mirror + schema: polite gazette crawler, unified temporal record format, myScheme bootstrap ingested, first PDFs extracted end-to-end."),
    ("Day 2", "Agent mesh at scale: parallel ministry-month extraction, cross-source reconciliation (gazette citations ↔ schemes ↔ datasets), freshness + liveness scoring."),
    ("Day 3", "Retrieval + chat UI: hybrid search, cited RAG answers, freshness badges, “in force right now” and sector filtering."),
    ("Day 4", "Polish + hardening: live deploy, demo video with real queries, backfill running visibly in the background as the scale proof."),
]
y = 1.9
for d, txt in days:
    tf = box(s, 0.9, y, 1.4, 0.5)
    para(tf, d, 14, SAFFRON, bold=True, first=True)
    tf = box(s, 2.5, y, 10.0, 0.85)
    para(tf, txt, 12.5, WHITE, first=True)
    y += 0.95

panel = s.shapes.add_shape(1, Inches(0.9), Inches(5.85), Inches(11.5), Inches(1.05))
panel.fill.solid(); panel.fill.fore_color.rgb = INK2; panel.line.color.rgb = SAFFRON
panel.line.width = Pt(1.2); panel.shadow.inherit = False
tf = box(s, 1.15, 5.98, 11.0, 0.85)
para(tf, "Demo closer: “what came into force this week?” — dated, cited answers extracted live from gazette PDFs.", 14, WHITE, bold=True, first=True)
para(tf, "Then the kill shot: “central scholarships still open this month” — deadlines that only exist inside those PDFs.", 12.5, SAFFRON, bold=True)
notes(s, "The demo is designed to be undeniable — judges can type any time-aware question themselves. "
         "Measurable outcomes: notifications extracted, dates recovered, dead links caught, cost of the "
         "entire backfill — a number small enough to get a laugh.")
footer(s, 6)

out = "/Users/varmonke/Development/nsut-CodeSolstice/pitch/manthan-pitch.pptx"
prs.save(out)
print("saved:", out)

# Keynote rejects python-pptx speaker notes unless presentation.xml registers the
# notes master — patch it every time (idempotent). See scripts/fix_keynote.py.
import subprocess, sys
subprocess.run([sys.executable,
                "/Users/varmonke/Development/nsut-CodeSolstice/scripts/fix_keynote.py",
                out], check=True)
