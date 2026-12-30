"""LLM extraction client — Gemini via REST, with a regex-first fast path.

Architecture rule from the pitch: the model never supplies a date on its own.
Extraction (LLM or regex) only ever PROPOSES; verify.py decides what ships.
The regex path handles the highly regular NSP phrasing for free; the LLM path
catches everything else. Both produce the same proposal shape.
"""
import json
import os
import re

import httpx
from dotenv import load_dotenv

load_dotenv()

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

DATE_PAT = (r"(\d{1,2}[-./]\d{1,2}[-./]\d{2,4}"
            r"|\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s*,?\s*\d{4}"
            r"|(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}(?:st|nd|rd|th)?\s*,?\s*\d{4}"
            r"|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}"
            r"|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2}\s*,?\s*\d{4})")

# sentence splitting good enough for government prose
def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip() for p in parts if len(p.strip()) > 15]


KIND_HINTS = [
    (r"institut\w*(?: nodal officer)?\s*(?:\(l1\))?\s*verification|ino\s*(?:\(l1\))?\s*verification|l1\)?\s*verification", "institute_verification"),
    (r"dno\s*(?:\(l2\))?\s*verification|l2\)?\s*verification|district nodal officer[^.]{0,20}verification", "l2_verification"),
    (r"renewal", "renewal_last_date"),
    (r"submission of application|submit application|last date|closing date", "student_last_date"),
    (r"comes? into (force|effect)|effective from", "effective_date"),
]


def regex_proposals(text: str) -> list[dict]:
    """Fast path: find sentences carrying dates + deadline-ish language.
    Kind detection is per-date: role hints are searched in the window preceding
    each date, so 'institute verification is : X and L2 verification is : Y'
    labels each date with its own role."""
    out = []
    for sent in sentences(text):
        matches = list(re.finditer(DATE_PAT, sent, re.I))
        if not matches:
            continue
        low = sent.lower()
        if not re.search(r"date|deadline|extend|close|closing|open|verification|renewal|force|effect", low):
            continue
        for m in matches:
            # skip statistical as-of dates ("as on 30.10.2026, 90,483 applications...")
            before = low[max(0, m.start() - 40):m.start()]
            if re.search(r"as on\s*$", before):
                continue
            # skip opening dates — 'open with effect from X' is a start, not a deadline
            if re.search(r"(open|wef|with effect)\s+(for|from|w\.e\.f)", low) and "last date" not in low:
                continue
            window = low[max(0, m.start() - 90):m.start()]
            # verification hints beat everything when present near the date —
            # 'last date for INO verification' is a verification deadline, not student
            verif_hit = None
            best_pos = -1
            for pat, k in KIND_HINTS[:2]:  # the two verification kinds
                hits = list(re.finditer(pat, window))
                if hits and hits[-1].end() > best_pos:
                    best_pos, verif_hit = hits[-1].end(), k
            if verif_hit:
                kind = verif_hit
            elif re.search(r"last date[^.]{0,80}(extend|to|till|is)", low):
                # strong signal: 'last date ... extended to/till' in the sentence is
                # the student deadline regardless of other noise
                kind = "student_last_date"
            else:
                # the hint whose mention ends nearest the date owns it
                best_pos, kind = -1, "other"
                for pat, k in KIND_HINTS:
                    hits = list(re.finditer(pat, window))
                    if hits and hits[-1].end() > best_pos:
                        best_pos, kind = hits[-1].end(), k
                if kind == "other":
                    for pat, k in KIND_HINTS:  # fallback: whole sentence
                        if re.search(pat, low):
                            kind = k
                            break
            out.append({
                "kind": kind,
                "date_text": m.group(1).strip().rstrip(".,"),
                "verbatim": sent.strip(),
                "source": "regex",
            })
    return out


_last_meta = {"eligibility": [], "scheme_name": None}


LLM_PROMPT = """You are reading an Indian government notice. Extract deadline/date facts as JSON.

Rules:
- Copy the EXACT sentence containing each date, word for word, character for character. Do not paraphrase.
- Only extract what is literally written. If unsure, omit.
- scheme_name: the scheme this notice is about, exactly as written (null if unclear).
- notice_type: one of extension | announcement | correction | result | other.

Also extract ELIGIBILITY: who may apply, as short verbatim phrases copied exactly from the text
(e.g. "meritorious students from economically weaker sections", "Class IX students",
"wards of Beedi, Cinema, and Mine workers"). Copy exact phrases only, never paraphrase.

Return ONLY JSON of this shape:
{{
  "scheme_name": str | null,
  "notice_type": str,
  "eligibility": ["exact phrase", ...],
  "deadlines": [
    {{"kind": "student_last_date|institute_verification|l2_verification|renewal_last_date|effective_date|other",
      "date_text": "the date exactly as written",
      "verbatim": "the exact full sentence it appears in"}}
  ]
}}

NOTICE TEXT:
{text}
"""


def llm_proposals(text: str) -> list[dict]:
    """LLM path: Gemini extraction. Returns same proposal shape as regex path."""
    if not GEMINI_KEY:
        return []
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
           f"{GEMINI_MODEL}:generateContent?key={GEMINI_KEY}")
    payload = {
        "contents": [{"parts": [{"text": LLM_PROMPT.format(text=text[:15000])}]}],
        "generationConfig": {"temperature": 0, "responseMimeType": "application/json"},
    }
    try:
        r = httpx.post(url, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        raw = data["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(raw)
    except Exception:
        return []
    global _last_meta
    _last_meta = {"eligibility": parsed.get("eligibility") or [],
                  "scheme_name": parsed.get("scheme_name")}
    out = []
    for d in parsed.get("deadlines", []):
        if d.get("verbatim") and d.get("date_text"):
            out.append({
                "kind": d.get("kind", "other"),
                "date_text": d["date_text"],
                "verbatim": d["verbatim"],
                "source": "llm",
                "scheme_name": parsed.get("scheme_name"),
                "notice_type": parsed.get("notice_type"),
            })
    return out


def llm_last_meta() -> dict:
    return _last_meta or {"eligibility": [], "scheme_name": None}
