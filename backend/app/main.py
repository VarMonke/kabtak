"""KabTak API + UI — one service, one deploy.

GET /            -> the product UI (single page)
GET /api/ask?q=  -> today's answer for a scheme query
GET /api/schemes -> list schemes with current deadlines
GET /api/scheme/{key} -> full date history for one scheme
GET /api/health
"""
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from fastapi import FastAPI, Depends, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from .db import get_db, engine, Base
from .models import Notice, Extraction, Deadline

Base.metadata.create_all(engine)

from .bootstrap import bootstrap
bootstrap()

app = FastAPI(title="KabTak", version="0.1.0")
app.mount("/fonts", StaticFiles(directory=Path(__file__).parent / "static" / "fonts"), name="fonts")


IST = timezone(timedelta(hours=5, minutes=30))  # fixed offset: India has no daylight saving


def today_ist() -> date:
    """Today's date in India, wherever the server runs. Deadlines end at midnight IST."""
    return datetime.now(IST).date()


def stop_words(q: str) -> list[str]:
    words = re.sub(r"[^a-z0-9 ]", "", q.lower()).split()
    stop = {"is", "the", "a", "an", "and", "or", "to", "of", "still", "open", "what", "when", "last", "date",
            "for", "of", "in", "on", "did", "does", "are", "was", "were", "this",
            "that", "it", "its", "deadline", "apply", "application", "scholarship",
            "scheme", "month", "now", "today", "me", "show", "which", "any"}
    return [w for w in words if w not in stop and len(w) > 2]


def score_scheme(query_words: list[str], match_text: str) -> int:
    # whole-word hits only — substring matching makes 'arts' fire inside 'departments'
    return sum(1 for w in query_words
               if re.search(r"\b" + re.escape(w) + r"\b", match_text))



# --- persona matching: "i'm in grade 11 and my parents can't pay my jee fees" ---
# plain code again: cue classes mapped conservatively onto verbatim eligibility phrases.
INCOME_CUES = ("can't pay", "cant pay", "cannot pay", "afford", "poor", "fees",
               "economically", "low income", "no money", "eweaker", "financially")
GRADE_RE = None  # compiled lazily

def persona_cues(q: str) -> dict:
    ql = q.lower()
    cues = {"income": any(c in ql for c in INCOME_CUES), "grades": [],
            "occupations": [], "persona": any(w in ql for w in ("i'm", "i am", "my ", "for me", "im "))}
    import re as _re
    cues["grades"] = [int(n) for n in _re.findall(r"(?:grade|class|standard|std)\s*(\d{1,2})", ql)]
    for occ in ("beedi", "cinema", "cine", "mine", "miner", "farmer", "labour", "labor"):
        if occ in ql:
            cues["occupations"].append(occ)
    return cues


def eligibility_for(db: Session) -> dict:
    """scheme_key -> list of verbatim eligibility phrases across its notices."""
    import json as _json
    out = {}
    rows = (db.query(Deadline.scheme_key, Extraction.eligibility)
            .join(Extraction, Deadline.extraction_id == Extraction.id)
            .filter(Extraction.eligibility.isnot(None)).all())
    for skey, raw in rows:
        try:
            phrases = _json.loads(raw)
        except Exception:
            continue
        bucket = out.setdefault(skey, [])
        for ph in phrases:
            if ph not in bucket:
                bucket.append(ph)
    return out


def score_persona(cues: dict, phrases: list[str]) -> tuple[int, list[str]]:
    """score one scheme's phrases against the persona; return score + matched phrases."""
    score, hits = 0, []
    blob = " ".join(phrases).lower()
    if cues["income"] and any(w in blob for w in ("economically weaker", "financially", "income", "weaker section")):
        hits += [ph for ph in phrases if "economically" in ph.lower() or "weaker" in ph.lower()]
        score += 2
    for g in cues["grades"]:
        for ph in phrases:
            pl = ph.lower()
            # 'class ix' style roman or numeric mentions; simple containment of the digit
            if str(g) in pl or _roman(g) in pl:
                hits.append(ph)
                score += 2
    for occ in cues["occupations"]:
        for ph in phrases:
            if occ.rstrip("er") in ph.lower() or (occ == "mine" and "mine" in ph.lower()):
                hits.append(ph)
                score += 3
    return score, list(dict.fromkeys(hits))


def _roman(n: int) -> str:
    vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    out = ""
    for v, s in vals:
        while n >= v:
            out += s
            n -= v
    return out


def deadline_dict(dl: Deadline, notice: Notice, extraction: Extraction) -> dict:
    return {
        "kind": dl.kind,
        "date": dl.date_value.isoformat(),
        "days_left": (dl.date_value - today_ist()).days,
        "is_current": dl.is_current,
        "verbatim": dl.raw_text,
        "source_url": notice.source_url,
        "source": notice.source.key if notice.source else None,
        "last_checked": notice.last_checked_at.isoformat() if notice.last_checked_at else None,
        "published_at": notice.published_at.isoformat() if notice.published_at else None,
    }


def history_for(db: Session, scheme_key_str: str, kind: str) -> list[dict]:
    rows = (db.query(Deadline)
            .filter_by(scheme_key=scheme_key_str, kind=kind)
            .order_by(Deadline.date_value.asc()).all())
    out = []
    for dl in rows:
        ext = db.get(Extraction, dl.extraction_id)
        notice = db.get(Notice, ext.notice_id) if ext else None
        out.append(deadline_dict(dl, notice, ext) if notice else {"date": dl.date_value.isoformat()})
    return out


@app.get("/api/health")
def health():
    return {"ok": True, "ts": datetime.utcnow().isoformat()}


@app.get("/api/schemes")
def schemes(db: Session = Depends(get_db)):
    rows = (db.query(Deadline.scheme_key, Deadline.kind, Deadline.date_value, Deadline.is_current)
            .filter_by(is_current=True).all())
    by_scheme = {}
    for skey, kind, dv, cur in rows:
        e = by_scheme.setdefault(skey, {"scheme_key": skey, "deadlines": []})
        if not e.get("name"):
            row = (db.query(Extraction.scheme_name)
                   .join(Deadline, Deadline.extraction_id == Extraction.id)
                   .filter(Deadline.scheme_key == skey, Extraction.scheme_name.isnot(None))
                   .first())
            e["name"] = row[0] if row else skey
        e["deadlines"].append({"kind": kind, "date": dv.isoformat(),
                               "days_left": (dv - today_ist()).days})
    return {"schemes": sorted(by_scheme.values(), key=lambda x: x["scheme_key"])}


@app.get("/api/scheme/{key}")
def scheme_detail(key: str, db: Session = Depends(get_db)):
    kinds = [r[0] for r in db.query(Deadline.kind).filter_by(scheme_key=key).distinct()]
    return {
        "scheme_key": key,
        "history": {k: history_for(db, key, k) for k in kinds},
    }


@app.get("/api/ask")
def ask(q: str = Query(..., min_length=3), db: Session = Depends(get_db)):
    words = stop_words(q)
    keys = [r[0] for r in db.query(Deadline.scheme_key).distinct()]
    # match against key + every extracted scheme name for that key —
    # acronym keys like 'csss' must still match 'central sector'
    names_by_key = {}
    for k in keys:
        names = (db.query(Extraction.scheme_name)
                 .join(Deadline, Deadline.extraction_id == Extraction.id)
                 .filter(Deadline.scheme_key == k).distinct().all())
        titles = (db.query(Notice.title)
                  .join(Extraction, Extraction.notice_id == Notice.id)
                  .join(Deadline, Deadline.extraction_id == Extraction.id)
                  .filter(Deadline.scheme_key == k).distinct().all())
        names_by_key[k] = (k + " " + " ".join(n[0] or "" for n in names)
                           + " " + " ".join(t[0] or "" for t in titles)).lower()
    scored = sorted(((score_scheme(words, names_by_key[k]), k) for k in keys), reverse=True)
    best_score, best = scored[0] if scored else (0, None)

    if not best or best_score == 0:
        # persona path: "i'm in grade 11, my parents can't pay" — match eligibility
        cues = persona_cues(q)
        elig_map = eligibility_for(db)
        scored_p = sorted(((score_persona(cues, phrases)[0], k)
                           for k, phrases in elig_map.items()), reverse=True)
        if scored_p and scored_p[0][0] > 0:
            best = scored_p[0][1]
            hits = score_persona(cues, elig_map[best])[1]
        else:
            best, hits = None, []
        if not best:
            known = sorted({(db.query(Extraction.scheme_name)
                             .join(Deadline, Deadline.extraction_id == Extraction.id)
                             .filter(Deadline.scheme_key == k).first() or [None])[0] or k
                            for k in keys if k != "unknown"})
            return {"answer": None, "reason": "no matching scheme in checked notices",
                    "checked_schemes": len(keys), "known_schemes": known}
        persona_hits = hits
    else:
        cues = persona_cues(q)
        em = eligibility_for(db)
        persona_hits = score_persona(cues, em.get(best, []))[1] if best in em else None

    current = (db.query(Deadline)
               .filter_by(scheme_key=best, is_current=True)
               .order_by(Deadline.date_value.asc()).all())
    if not current:
        return {"answer": None, "reason": "scheme found but no current deadline", "scheme_key": best}

    primary = next((d for d in current if d.kind == "student_last_date"), current[0])
    ext = db.get(Extraction, primary.extraction_id)
    notice = db.get(Notice, ext.notice_id)

    today = today_ist()
    days_left = (primary.date_value - today).days
    status = "open" if days_left >= 0 else "closed"

    history = history_for(db, best, primary.kind)
    replaced = [h for h in history if not h["is_current"]]

    return {
        "answer": {
            "scheme_key": best,
            "scheme_name": ext.scheme_name,
            "status": status,
            "date": primary.date_value.isoformat(),
            "days_left": days_left,
            "kind": primary.kind,
            "verbatim": primary.raw_text,
            "source_url": notice.source_url,
            "source": notice.source.key,
            "last_checked": notice.last_checked_at.isoformat(),
            "replaced": [{"date": r["date"], "verbatim": r.get("verbatim"),
                          "source_url": r.get("source_url")}
                         for r in reversed(replaced) if r["date"] != primary.date_value.isoformat()],
            "matched_eligibility": persona_hits,
            "other_deadlines": [
                {"kind": d.kind, "date": d.date_value.isoformat(),
                 "days_left": (d.date_value - today).days}
                for d in current if d.id != primary.id],
        },
        "query": q,
    }


@app.get("/", response_class=HTMLResponse)
def ui():
    html_path = Path(__file__).parent / "static" / "index.html"
    return html_path.read_text(encoding="utf-8")
