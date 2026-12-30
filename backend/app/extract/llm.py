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

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

DATE_PAT = r"(\d{1,2}[-./]\d{1,2}[-./]\d{2,4}|\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s*,?\s*\d{4}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})"

# sentence splitting good enough for government prose
def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip() for p in parts if len(p.strip()) > 15]


KIND_HINTS = [
    (r"institut\w* verification", "institute_verification"),
    (r"l2 verification", "l2_verification"),
    (r"renewal", "renewal_last_date"),
    (r"last date|closing date|submit application", "student_last_date"),
    (r"comes? into (force|effect)|effective from", "effective_date"),
]


def regex_proposals(text: str) -> list[dict]:
    """Fast path: find sentences carrying dates + deadline-ish language."""
    out = []
    for sent in sentences(text):
        dates = re.findall(DATE_PAT, sent, re.I)
        if not dates:
            continue
        low = sent.lower()
        kind = "other"
        for pat, k in KIND_HINTS:
            if re.search(pat, low):
                kind = k
                break
        if kind == "other" and not re.search(r"date|deadline|extend|close|closing|open", low):
            continue
        for d in dates:
            out.append({
                "kind": kind,
                "date_text": d.strip().rstrip(".,"),
                "verbatim": sent.strip(),
                "source": "regex",
            })
    return out


LLM_PROMPT = """You are reading an Indian government notice. Extract deadline/date facts as JSON.

Rules:
- Copy the EXACT sentence containing each date, word for word, character for character. Do not paraphrase.
- Only extract what is literally written. If unsure, omit.
- scheme_name: the scheme this notice is about, exactly as written (null if unclear).
- notice_type: one of extension | announcement | correction | result | other.

Return ONLY JSON of this shape:
{{
  "scheme_name": str | null,
  "notice_type": str,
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
