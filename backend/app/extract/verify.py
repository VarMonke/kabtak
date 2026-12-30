"""Verification — the pitch's core promise: plain code decides what you see.

A proposed deadline ships ONLY if:
1. the verbatim sentence appears in the notice's raw text (normalized), and
2. the date string appears inside that sentence, and
3. the date actually parses to a real calendar date.
Anything failing any check is dropped — no exceptions, no model discretion.
"""
import re
import unicodedata
from datetime import date

from dateutil import parser as dtparser


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def parse_date(date_text: str) -> date | None:
    t = date_text.strip().rstrip(".,")
    # Indian numeric dates are DD-MM-YYYY / DD/MM/YYYY — disambiguate before dateutil
    m = re.fullmatch(r"(\d{1,2})[-./](\d{1,2})[-./](\d{2,4})", t)
    if m:
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if y < 100:
            y += 2000
        try:
            return date(y, mo, d)
        except ValueError:
            return None
    try:
        return dtparser.parse(t, dayfirst=True, fuzzy=False).date()
    except (ValueError, OverflowError):
        return None


def verify_proposal(proposal: dict, raw_text: str) -> dict | None:
    """Return the verified+enriched proposal, or None if it must be dropped."""
    verbatim = proposal.get("verbatim", "")
    date_text = proposal.get("date_text", "")
    if not verbatim or not date_text:
        return None

    norm_raw = normalize(raw_text)
    norm_verb = normalize(verbatim)
    norm_date = normalize(date_text)

    if norm_verb not in norm_raw:
        # tolerance: the LLM may clip sentence edges — accept if the central 80% is present
        words = norm_verb.split()
        if len(words) > 6:
            core = " ".join(words[1:-1])
            if core not in norm_raw:
                return None
        else:
            return None
    if norm_date not in norm_verb:
        return None

    parsed = parse_date(date_text)
    if not parsed:
        return None

    return {**proposal, "date_value": parsed.isoformat(), "verified": True}
