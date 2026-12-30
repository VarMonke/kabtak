"""Round-2 final deck generator — content-complete, restyle in Keynote/Canva."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
try:
    from fix_keynote import patch_keynote_compat
except ImportError:
    def patch_keynote_compat(path): pass

DARK = RGBColor(0x12, 0x12, 0x1c)
SAFFRON = RGBColor(0xff, 0x99, 0x33)
WHITE = RGBColor(0xf2, 0xf2, 0xf2)
DIM = RGBColor(0xaa, 0xaa, 0xb8)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
blank = prs.slide_layouts[6]

def slide():
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = DARK
    return s

def text(s, x, y, w, h, content, size=20, color=WHITE, bold=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    lines = content if isinstance(content, list) else [content]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.bold = bold
    return tb

def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt

# 1 — title
s = slide()
text(s, 1, 2.2, 11, 1.2, "KabTak — कब तक?", 54, WHITE, True)
text(s, 1, 3.4, 11, 0.7, "You do the hard part. We do the boring part.", 26, SAFFRON)
text(s, 1, 4.6, 11, 1.6, [
    "Devesh Kedia · Sreyash Satpathy · Varshith S Reddy · Yatharth Gupta",
    "CodeSolstice 2026 · Round 2 · Theme: Decode the Boring",
    "live: kabtak.varmonke.com · github.com/VarMonke/kabtak"], 18, DIM)
notes(s, "KabTak means 'until when' — the question every applicant actually asks.")

# 2 — problem
s = slide()
text(s, 1, 0.6, 11, 0.9, "The problem, evidenced", 40, WHITE, True)
text(s, 1, 1.8, 11.3, 4.8, [
    "The NMMSS 2026-27 scholarship deadline moved three times:",
    "Aug 31 → Sep 30 → Oct 31 → Nov 15.",
    "Each extension was announced a day AFTER the previous deadline closed.",
    "",
    "11,085 students applied late — no page could tell them which date still counted.",
    "",
    "Portals show you a date. Nothing tells you if it's still true."], 22, WHITE)
notes(s, "Every fact on this slide is a real government notice — not a hypothetical.")

# 3 — what we built
s = slide()
text(s, 1, 0.6, 11, 0.9, "What we built", 40, WHITE, True)
text(s, 1, 1.7, 11.3, 2, [
    "Ask about any scholarship or government notice →",
    "today's last date, what it replaced, the exact official line proving it."], 24, WHITE)
text(s, 1, 3.2, 11.3, 3.4, [
    "[screenshot: 'did the NMMSS date move again' answer card —",
    "closed Nov 15, replaced-chain Sep 30 → Oct 31,",
    "verbatim proof lines, source links, last-checked timestamp]"], 18, DIM)
notes(s, "Paste a real screenshot of the answer card here.")

# 4 — the one rule
s = slide()
text(s, 1, 0.6, 11, 0.9, "The one rule: AI reads, code decides", 40, WHITE, True)
text(s, 1, 1.8, 11.3, 4.8, [
    "An LLM reads saved official pages and PROPOSES structured facts.",
    "Plain code VERIFIES: the sentence must match the saved page word-for-word —",
    "or the fact is dropped.",
    "",
    "Answering a question uses zero AI: a database lookup over verified records.",
    "",
    "The model can propose. Only the official page can dispose."], 22, WHITE)
notes(s, "Half the pipeline is AI, half is deliberately not. The boring half is the product.")

# 5 — architecture
s = slide()
text(s, 1, 0.6, 11, 0.9, "Architecture", 40, WHITE, True)
text(s, 1, 1.7, 11.3, 4.4, [
    "COLLECT   python + httpx      snapshot official pages (NSP, PIB), hash + store raw",
    "READ        gemini flash-lite      propose scheme, dates, verbatim sentences as JSON",
    "LINK         plain code               same scheme merged across sources; newer replaces older",
    "CHECK     plain code               verbatim-in-snapshot or dropped",
    "ANSWER  fastapi + sqlite      one dated answer, with proof and history"], 20, WHITE)
text(s, 1, 6.0, 11.3, 1.2, [
    "Self-healing deploy: an empty database re-ingests on boot — any fresh instance rebuilds itself.",
    "Live at kabtak.varmonke.com — you can query it right now."], 18, SAFFRON)
notes(s, "Emphasize: the verification step is what makes answers non-hallucinatable.")

# 6 — real today / next
s = slide()
text(s, 1, 0.6, 11, 0.9, "Real today — and next", 40, WHITE, True)
text(s, 1, 1.7, 5.8, 4.9, [
    "REAL NOW", "",
    "· NSP board + PIB releases ingested",
    "· full NMMSS 3-hop chain, per-release proof",
    "· Central Sector deadline + verification chain",
    "· beedi/cine/mine workers' pre-matric scheme",
    "· freshness timestamps, open/closed vs today"], 19, WHITE)
text(s, 7, 1.7, 5.8, 4.9, [
    "NEXT", "",
    "· eGazette ingestion (verified feasible:",
    "  direct PDF URLs, extractable text)",
    "· scheme discovery crawl",
    "· state portals",
    "· freshness re-check cron"], 19, DIM)
notes(s, "The next column is deliberately honest — this is a 3-day sprint artifact.")

# 7 — close
s = slide()
text(s, 1, 1.8, 11, 1, "Nobody needs one more confident chatbot.", 34, WHITE, True)
text(s, 1, 2.9, 11, 1, "Everyone needs a system that shows its work.", 34, SAFFRON, True)
text(s, 1, 4.4, 11.3, 2.2, [
    "Reproducible by any judge, live, against primary government sources —",
    "for the price of a team lunch.",
    "",
    "kabtak.varmonke.com · github.com/VarMonke/kabtak"], 20, DIM)
notes(s, "End on the live link. Invite judges to type their own query.")

out = "final/kabtak-round2.pptx"
prs.save(out)
patch_keynote_compat(out)
print("saved", out)
