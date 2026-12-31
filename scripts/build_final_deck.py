"""Round-2 final deck generator. Copy lives in final/round2-deck-outline.md; keep the two in step.

    pip install python-pptx && python scripts/build_final_deck.py

Colours and fonts are set once, in the deck's theme, so the whole deck can be restyled from there.
"""
import re
import subprocess
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.dml import MSO_THEME_COLOR as C
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "final" / "kabtak-round2.pptx"

# the product's palette (DESIGN.md)
THEME = {"dk1": "171717", "lt1": "FFFFFF", "dk2": "595959", "lt2": "F5F5F5",
         "accent1": "B0125B", "accent2": "18794E", "accent3": "8F5600", "accent4": "C02A2F",
         "accent5": "D4D4D4", "accent6": "404040", "hlink": "B0125B", "folHlink": "8F0C49"}
FONT = "Arial"
TEXT, MUTED, GROUND, SOFT = C.TEXT_1, C.TEXT_2, C.BACKGROUND_1, C.BACKGROUND_2
RANI, GREEN, AMBER, LINE = C.ACCENT_1, C.ACCENT_2, C.ACCENT_3, C.ACCENT_5
LEFT, WIDTH = 0.8, 11.73

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)


def set_theme():
    part = prs.slide_master.part.part_related_by(RT.THEME)
    xml = part.blob.decode("utf-8")
    for slot, value in THEME.items():
        xml = re.sub(rf"<a:{slot}>.*?</a:{slot}>", f'<a:{slot}><a:srgbClr val="{value}"/></a:{slot}>', xml, flags=re.S)
    xml = re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=)"[^"]*"', rf'\1"{FONT}"', xml)
    part._blob = xml.encode("utf-8")


def set_layout():
    """One layout for every slide: a title in a fixed place."""
    layout = next(l for l in prs.slide_layouts if l.name == "Title Only")
    for other in [l for l in prs.slide_layouts if l is not layout]:
        prs.slide_layouts.remove(other)
    for owner in (prs.slide_master, layout):
        for ph in list(owner.placeholders):
            if ph.placeholder_format.type is not None and "TITLE" in str(ph.placeholder_format.type):
                ph.left, ph.top, ph.width, ph.height = (Inches(v) for v in (LEFT, 0.6, WIDTH, 0.8))
                tf = ph.text_frame
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                tf.vertical_anchor = MSO_ANCHOR.TOP
            elif owner is layout or "BODY" not in str(ph.placeholder_format.type):
                ph._element.getparent().remove(ph._element)
            else:
                ph.left, ph.top, ph.width, ph.height = (Inches(v) for v in (LEFT, 1.7, WIDTH, 5))
    title = prs.slide_master._element.find(qn("p:txStyles")).find(qn("p:titleStyle")).find(qn("a:lvl1pPr"))
    title.set("algn", "l")
    title.find(qn("a:defRPr")).set("sz", "3600")
    title.find(qn("a:defRPr")).set("b", "1")
    return layout


set_theme()
LAYOUT = set_layout()


def slide(title, notes):
    s = prs.slides.add_slide(LAYOUT)
    s.shapes.title.text = title
    s.notes_slide.notes_text_frame.text = notes
    return s


def style(run, size, color=TEXT, bold=False):
    run.font.size, run.font.bold = Pt(size), bold
    run.font.color.theme_color = color
    if re.search(r"[\u0900-\u097f]", run.text):
        run._r.get_or_add_rPr().append(run._r.makeelement(qn("a:cs"), {"typeface": "Nirmala UI"}))


def text(s, x, y, w, h, paras, size=18, color=TEXT, bold=False, align=None, gap=0, anchor=MSO_ANCHOR.TOP):
    """paras: a string, or a list of paragraphs; a paragraph is a string or a list of (text, overrides)."""
    box = s.shapes.add_textbox(*(Inches(v) for v in (x, y, w, h)))
    tf = box.text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate([paras] if isinstance(paras, str) else paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        if align:
            p.alignment = align
        for words, extra in [(para, {})] if isinstance(para, str) else para:
            r = p.add_run()
            r.text = words
            style(r, **{"size": size, "color": color, "bold": bold, **extra})
    return box


def box(s, x, y, w, h, fill=GROUND, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, weight=1):
    b = s.shapes.add_shape(shape, *(Inches(v) for v in (x, y, w, h)))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        b.adjustments[0] = 0.1 / min(w, h)
    b.shadow.inherit = False
    b.fill.solid()
    b.fill.fore_color.theme_color = fill
    if line is None:
        b.line.fill.background()
    else:
        b.line.color.theme_color, b.line.width = line, Pt(weight)
    return b


def bullets(tb, char=None, color=RANI):
    """Real list markers with a hanging indent; numbers when no character is given."""
    for p in tb.text_frame.paragraphs:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", "285750")
        pPr.set("indent", "-285750")
        clr = pPr.makeelement(qn("a:buClr"), {})
        clr.append(clr.makeelement(qn("a:schemeClr"), {"val": "accent1" if color == RANI else "tx2"}))
        font = pPr.makeelement(qn("a:buFont"), {"typeface": FONT})
        mark = (pPr.makeelement(qn("a:buChar"), {"char": char}) if char
                else pPr.makeelement(qn("a:buAutoNum"), {"type": "arabicPeriod"}))
        pPr.extend([clr, font, mark])


def rule(s, x1, y1, x2, y2, color=LINE, weight=1):
    l = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *(Inches(v) for v in (x1, y1, x2, y2)))
    l.line.color.theme_color, l.line.width = color, Pt(weight)


def dot(s, cx, cy, d, solid=True, color=RANI):
    box(s, cx - d / 2, cy - d / 2, d, d, color if solid else GROUND, color, MSO_SHAPE.OVAL, 2)


def kolam(s, x, y, size):
    """The drawing from the web page, as editable shapes."""
    html = (ROOT / "backend/app/static/index.html").read_text(encoding="utf-8")
    svg = re.search(r'<svg class="kolam".*?</svg>', html, re.S).group()
    unit = Inches(size) / 184
    at = lambda px, py: (int(Inches(x) + (px + 1) * unit), int(Inches(y) + (py + 1) * unit))
    group = s.shapes.add_group_shape()
    group.name = "Kolam"
    for d in re.findall(r'class="line"[^>]* d="([^"]+)"', svg):
        n = [float(v) for v in re.findall(r"[\d.]+", d)]
        here, pts = (n[0], n[1]), []
        for i in range(2, len(n), 6):
            a, b, c = (n[i], n[i + 1]), (n[i + 2], n[i + 3]), (n[i + 4], n[i + 5])
            for t in (k / 8 for k in range(1, 9)):
                u = 1 - t
                pts.append(at(*(u**3 * here[j] + 3 * u * u * t * a[j] + 3 * u * t * t * b[j] + t**3 * c[j] for j in (0, 1))))
            here = c
        builder = group.shapes.build_freeform(*at(n[0], n[1]))
        builder.add_line_segments(pts, close=True)
        loop = builder.convert_to_shape()
        loop.fill.background()
        loop.shadow.inherit = False
        loop.line.color.theme_color, loop.line.width = RANI, Pt(1.75)
    for px, py in re.findall(r"M(\d+) (\d+)h0", svg):
        cx, cy = at(int(px), int(py))
        r = int(2.2 * unit)
        o = group.shapes.add_shape(MSO_SHAPE.OVAL, Emu(cx - r), Emu(cy - r), Emu(2 * r), Emu(2 * r))
        o.shadow.inherit = False
        o.fill.solid()
        o.fill.fore_color.theme_color = TEXT
        o.line.fill.background()


def place_title(s, y, h, runs):
    t = s.shapes.title
    t.left, t.top, t.width, t.height = (Inches(v) for v in (LEFT, y, 7.6, h))
    t.text_frame.clear()
    for i, para in enumerate(runs):
        p = t.text_frame.paragraphs[0] if i == 0 else t.text_frame.add_paragraph()
        for words, size, color in para:
            r = p.add_run()
            r.text = words
            style(r, size, color, True)


# 1. title
s = slide("KabTak कब तक?", "Kab tak means 'until when'. KabTak tells you the last date that holds today, "
          "and shows the official line that says so.")
place_title(s, 2.0, 1.1, [[("KabTak ", 60, TEXT), ("कब तक?", 60, RANI)]])
text(s, LEFT, 3.2, 7.4, 0.6, "You do the hard part. We do the boring part.", 24)
text(s, LEFT, 4.6, 7.4, 1.5, ["Devesh Kedia, Sreyash Satpathy, Varshith S Reddy, Yatharth Gupta",
                              "CodeSolstice 2026, Round 2. Theme: Decode the Boring",
                              "kabtak.varmonke.com   |   github.com/VarMonke/kabtak"], 16, MUTED, gap=6)
kolam(s, 8.75, 1.85, 3.8)

# 2. the problem
s = slide("The NMMSS last date moved four times",
          "NMMSS is the National Means-cum-Merit Scholarship, for 2026-27 student applications.\n"
          "The first last date, 31 August, is from press reports in August 2026 (Free Press Journal, Careers360). KabTak has no "
          "official notice for it, so the product's own history starts at 30 September.\n"
          "Other sources: PIB releases 2305633 (1 September), 2317657 (1 October) and 2330936 (31 October), then the scheme list "
          "at scholarships.gov.in/All-Scholarships, read on 31 December 2026.\n"
          "Timing: the first two extensions were announced the day after the last date had passed. The third was posted at 5:57 PM "
          "on 31 October, the last day itself.\n"
          "11,085 is 90,483 fresh applications on 30 October minus 79,398 on 31 August, both from the PIB releases. "
          "It shows how many students used the extra time. It does not tell us why they applied when they did.")
stops = [("31 August", "Press reports, August"), ("30 September", "PIB notice, 1 September"), ("31 October", "PIB notice, 1 October"),
         ("15 November", "PIB notice, 31 October"), ("31 December", "NSP scheme list")]
xs = [LEFT + 0.12 + i * 2.5 for i in range(5)]
rule(s, xs[0], 2.95, xs[-1], 2.95, LINE, 2)
for i, (day, source) in enumerate(stops):
    now = i == len(stops) - 1
    dot(s, xs[i], 2.95, 0.24, now, RANI if now else MUTED)
    text(s, xs[i] - 0.12, 2.2, 2.3, 0.45, day, 22, RANI if now else TEXT, True)
    text(s, xs[i] - 0.12, 3.25, 2.4, 0.35, source, 14, MUTED)
for i, days in enumerate((30, 31, 15, 46)):
    text(s, xs[i] + 0.3, 2.62, 1.9, 0.28, f"+{days} days", 14, MUTED, align=PP_ALIGN.CENTER)
rule(s, LEFT, 4.35, LEFT + WIDTH, 4.35)
text(s, LEFT, 4.7, 5.2, 0.9, "11,085", 54, RANI, True)
text(s, LEFT, 5.65, 5.2, 0.9, "more fresh applications between 31 August and 30 October, "
     "from 79,398 to 90,483 (PIB)", 16)
text(s, 6.95, 4.8, 5.58, 1.8, ["None of the three press releases says which last date it replaces.",
                              "An old page looks just like a current one, so students can't tell which date still counts."],
     18, gap=10)

# 3. what we built
s = slide("Ask a question, get the date and the proof",
          "Demo this live: type 'did the NMMSS date move again'.\n"
          "The answer on the right is what the current code returned on 31 December 2026. Open, closed and days left are "
          "worked out against today's date, so the live page will read differently later.\n"
          "If nothing matches, KabTak says it doesn't have that scheme and lists the ones it does.")
points = [("The last date that holds today", "Open or closed, and how many days are left."),
          ("The dates it replaced", "Each one links to its own official notice."),
          ("The line from the official page", "Quoted as published, with a link to check it."),
          ("Your own words are fine", "“csss form kab tak bhar sakte hain” works. So does describing your situation.")]
for i, (head, body) in enumerate(points):
    y = 1.85 + i * 1.2
    dot(s, LEFT + 0.1, y + 0.16, 0.16)
    text(s, LEFT + 0.45, y, 4.7, 1.05, [[(head, {"bold": True, "size": 18})], [(body, {"size": 15, "color": MUTED})]], gap=3)
X, W = 6.5, 6.03
box(s, X, 1.75, W, 4.95)
ix, iw = X + 0.35, W - 0.7
text(s, ix, 2.0, iw, 0.3, "“Did the NMMSS date move again?”", 15, MUTED)
dot(s, ix + 0.07, 2.66, 0.13, color=AMBER)
text(s, ix + 0.25, 2.52, iw, 0.3, "Open, closes today", 15, AMBER, True)
text(s, ix, 2.85, iw, 0.65, "31 December 2026", 34, TEXT, True)
text(s, ix, 3.5, iw, 0.3, "National Means Cum Merit Scholarship", 15)
text(s, ix, 4.05, iw, 0.3, "What the notice says", 14, TEXT, True)
box(s, ix, 4.38, iw, 0.95)
text(s, ix + 0.2, 4.5, iw - 0.4, 0.3, [[("Student Application Open till : ", {}), ("31-12-2026", {"color": RANI, "bold": True})]], 16)
text(s, ix + 0.2, 4.9, iw - 0.4, 0.3, "✓ Matches the page. National Scholarship Portal", 13, MUTED)
text(s, ix, 5.6, iw, 0.3, "Date changes", 14, TEXT, True)
rule(s, ix + 0.08, 6.08, ix + 3 * 1.38 + 0.08, 6.08, LINE, 1.5)
for i, day in enumerate(("30 Sep", "31 Oct", "15 Nov", "31 Dec")):
    dot(s, ix + 0.08 + i * 1.38, 6.08, 0.14, i == 3, RANI if i == 3 else MUTED)
    text(s, ix + i * 1.38, 6.23, 1.2, 0.3, day, 14, RANI if i == 3 else MUTED, i == 3)

# 4. the one rule
s = slide("AI reads the notice, code decides what you see",
          "This is backend/app/extract/verify.py. The check ignores spacing, capitals and quote styles, and allows a clipped "
          "word at each end of a long sentence. Everything else has to be in the saved page.\n"
          "The NSP scheme list labels its own dates, so plain code reads it and Gemini isn't used there.\n"
          "Asking a question calls no model. It searches dates that were already checked.")
cols = [("AI suggests", "Gemini reads a saved press release or announcement and suggests the scheme, the dates and the sentence each date came from.", None),
        ("Code checks", None, ["Is the sentence in the saved page?", "Is the date in that sentence?", "Is it a real calendar date?"]),
        ("You ask", "KabTak searches the checked dates in its database. No AI is involved, so it can't make up a date while answering.", None)]
for i, (head, body, checks) in enumerate(cols):
    x, mid = LEFT + i * 4.04, i == 1
    box(s, x, 1.85, 3.65, 3.2, GROUND, RANI if mid else LINE, weight=2 if mid else 1)
    text(s, x + 0.3, 2.15, 3.05, 0.4, head, 22, RANI if mid else TEXT, True)
    if body:
        text(s, x + 0.3, 2.8, 3.05, 2.1, body, 16)
    else:
        bullets(text(s, x + 0.3, 2.8, 3.05, 2.1, checks, 16, gap=8))
    if i < 2:
        box(s, x + 3.72, 3.32, 0.25, 0.25, MUTED, None, MSO_SHAPE.RIGHT_ARROW)
text(s, LEFT, 5.6, WIDTH, 0.5, "If any check fails, the date is dropped.", 24, TEXT, True)

# 5. architecture
s = slide("How it works", "The order matters: a date is checked before it is linked to a scheme or shown to anyone.\n"
          "Each saved page keeps its raw text and a hash, so an edited notice is stored as a new version and the old one stays.")
steps = [("Collect", "Python, httpx", "Save official pages from NSP and PIB, with the raw text and a hash"),
         ("Read", "Gemini Flash-Lite", "Suggest the scheme, dates and sentences. The NSP scheme list needs no AI"),
         ("Check", "Plain code", "Drop any date whose sentence isn't in the saved page"),
         ("Link", "Plain code", "Group notices by scheme, and let newer dates replace older ones"),
         ("Answer", "FastAPI, SQLite", "Show the current date, the earlier ones and the notice")]
rule(s, LEFT + 0.25, 2.0, LEFT + 0.25, 5.4, LINE, 1.5)
for i, (name, tool, what) in enumerate(steps):
    y = 1.75 + i * 0.85
    c = box(s, LEFT, y, 0.5, 0.5, RANI if name == "Check" else GROUND, RANI if name == "Check" else MUTED, MSO_SHAPE.OVAL, 1.5)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = tf.paragraphs[0].add_run()
    r.text = str(i + 1)
    style(r, 16, GROUND if name == "Check" else TEXT, True)
    text(s, LEFT + 0.8, y, 1.6, 0.5, name, 20, RANI if name == "Check" else TEXT, True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, LEFT + 2.4, y, 2.3, 0.5, tool, 15, MUTED, anchor=MSO_ANCHOR.MIDDLE)
    text(s, LEFT + 4.7, y, 7.03, 0.5, what, 16, anchor=MSO_ANCHOR.MIDDLE)
rule(s, LEFT, 6.1, LEFT + WIDTH, 6.1)
text(s, LEFT, 6.3, WIDTH, 0.4, "Every source is checked once a day. An empty database fills itself on first boot.", 16, MUTED)

# 6. now and next
s = slide("What works today, and what's next",
          "31 is every central scheme on the National Scholarship Portal's scheme list on 31 December 2026. "
          "State schemes on the portal are not covered yet.\n"
          "eGazette: we confirmed the PDFs download directly and their text can be extracted (docs/recon.md). Nothing from it is in the product.")
text(s, LEFT, 1.75, 2.6, 1.2, "31", 80, RANI, True)
text(s, LEFT, 3.15, 2.7, 1.2, "central schemes tracked, every one on the NSP scheme list", 16)
text(s, 4.0, 1.85, 4.3, 0.4, "Working now", 20, TEXT, True)
now = ["NSP scheme list, NSP announcements and four PIB releases", "Date history for NMMSS and the beedi, cinema and mine workers' pre-matric scheme",
       "Institute and L2 verification dates", "A daily check of every source", "English and Hindi pages, and WhatsApp sharing"]
nxt = ["State schemes and state portals", "eGazette notices", "Questions typed in Hindi script"]
bullets(text(s, 4.0, 2.5, 4.35, 3.8, now, 16, gap=10), "•")
bullets(text(s, 9.1, 2.5, 3.43, 3.8, nxt, 16, gap=10), "•", MUTED)
text(s, 9.1, 1.85, 3.4, 0.4, "Next", 20, TEXT, True)
rule(s, 8.7, 1.85, 8.7, 6.2)

# 7. close
s = slide("Nobody needs one more confident chatbot", "End on the live link and invite the judges to type their own question.")
place_title(s, 1.6, 2.2, [[("Nobody needs one more confident chatbot.", 34, TEXT)],
                          [("Everyone needs a system that shows its work.", 34, RANI)]])
text(s, LEFT, 4.35, 7.4, 1.0, ["Try it with your own question:", [("kabtak.varmonke.com", {"size": 24, "bold": True})]], 16, gap=4)
text(s, LEFT, 5.65, 7.4, 0.4, "Code: github.com/VarMonke/kabtak", 16, MUTED)
kolam(s, 8.75, 1.85, 3.8)

for s in prs.slides:  # flat, like the product: no theme shadows
    for ref in s._element.iter(qn("a:effectRef")):
        ref.set("idx", "0")

prs.core_properties.title = "KabTak: CodeSolstice 2026, Round 2"
prs.core_properties.author = "Devesh Kedia, Sreyash Satpathy, Varshith S Reddy, Yatharth Gupta"
prs.save(OUT)
subprocess.run([sys.executable, str(ROOT / "scripts" / "fix_keynote.py"), str(OUT)], check=True)  # Keynote needs it
print("saved", OUT)
