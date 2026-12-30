"""KabTak API + UI — one service, one deploy.

GET /            -> the product UI (single page)
GET /api/ask?q=  -> today's answer for a scheme query
GET /api/schemes -> list schemes with current deadlines
GET /api/scheme/{key} -> full date history for one scheme
GET /api/health
"""
import re
from datetime import date, datetime
from pathlib import Path

from fastapi import FastAPI, Depends, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from .db import get_db, engine, Base
from .models import Notice, Extraction, Deadline

Base.metadata.create_all(engine)

from .bootstrap import bootstrap
bootstrap()

app = FastAPI(title="KabTak", version="0.1.0")


def stop_words(q: str) -> list[str]:
    words = re.sub(r"[^a-z0-9 ]", "", q.lower()).split()
    stop = {"is", "the", "a", "an", "still", "open", "what", "when", "last", "date",
            "for", "of", "in", "on", "did", "does", "are", "was", "were", "this",
            "that", "it", "its", "deadline", "apply", "application", "scholarship",
            "scheme", "month", "now", "today", "me", "show", "which", "any"}
    return [w for w in words if w not in stop and len(w) > 2]


def score_scheme(query_words: list[str], match_text: str) -> int:
    return sum(1 for w in query_words if w in match_text)


def deadline_dict(dl: Deadline, notice: Notice, extraction: Extraction) -> dict:
    return {
        "kind": dl.kind,
        "date": dl.date_value.isoformat(),
        "days_left": (dl.date_value - date.today()).days,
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
                               "days_left": (dv - date.today()).days})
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
        known = sorted({(db.query(Extraction.scheme_name)
                         .join(Deadline, Deadline.extraction_id == Extraction.id)
                         .filter(Deadline.scheme_key == k).first() or [None])[0] or k
                        for k in keys if k != "unknown"})
        return {"answer": None, "reason": "no matching scheme in checked notices",
                "checked_schemes": len(keys), "known_schemes": known}

    current = (db.query(Deadline)
               .filter_by(scheme_key=best, is_current=True)
               .order_by(Deadline.date_value.asc()).all())
    if not current:
        return {"answer": None, "reason": "scheme found but no current deadline", "scheme_key": best}

    primary = next((d for d in current if d.kind == "student_last_date"), current[0])
    ext = db.get(Extraction, primary.extraction_id)
    notice = db.get(Notice, ext.notice_id)

    today = date.today()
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
