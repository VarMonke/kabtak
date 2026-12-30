"""Extraction pipeline: propose (regex fast path, LLM fallback) -> verify -> store."""
import re
from datetime import datetime, date

from sqlalchemy.orm import Session

from ..models import Notice, Extraction, Deadline
from .llm import regex_proposals, llm_proposals
from .verify import verify_proposal


def scheme_key(name: str | None, fallback_text: str) -> str:
    """Normalize a scheme name for linking. Falls back to notice text cues."""
    raw = (name or "").strip()
    if not raw:
        m = re.search(r"((?:PM[-–\s]?)?[A-Z][A-Za-z&()\s-]{10,80}(?:Scheme|Scholarship|Yojana)[A-Za-z()\s-]{0,40})",
                      fallback_text)
        raw = m.group(1).strip() if m else "unknown"
    key = re.sub(r"[^a-z0-9 ]", "", raw.lower())
    key = re.sub(r"\s+", " ", key).strip()
    return key[:120]


def process_notice(db: Session, notice: Notice) -> dict:
    """Extract deadlines from one notice. Idempotent: skips if already extracted."""
    if db.query(Extraction).filter_by(notice_id=notice.id).first():
        return {"notice": notice.id, "status": "already processed"}

    proposals = regex_proposals(notice.raw_text)
    if not proposals:
        proposals = llm_proposals(notice.raw_text)

    verified, dropped = [], 0
    for p in proposals:
        v = verify_proposal(p, notice.raw_text)
        (verified.append(v) if v else None)
        if not v:
            dropped += 1

    if not verified:
        return {"notice": notice.id, "status": "no verified deadlines", "dropped": dropped}

    first = verified[0]
    skey = scheme_key(first.get("scheme_name"), notice.raw_text)
    ext = Extraction(
        notice_id=notice.id,
        scheme_name=first.get("scheme_name") or notice.title[:120],
        scheme_key=skey,
        notice_type=first.get("notice_type") or "announcement",
        verbatim_sentence=first["verbatim"],
        verified=True,
        model=first.get("source", "regex"),
    )
    db.add(ext)
    db.flush()

    for v in verified:
        db.add(Deadline(
            extraction_id=ext.id,
            scheme_key=skey,
            kind=v["kind"],
            date_value=date.fromisoformat(v["date_value"]),
            raw_text=v["verbatim"],
        ))
    db.commit()
    return {"notice": notice.id, "verified": len(verified), "dropped": dropped, "scheme": skey}


def process_all(db: Session) -> list[dict]:
    notices = db.query(Notice).all()
    return [process_notice(db, n) for n in notices]


def link_supersession(db: Session) -> dict:
    """Plain-code linking: within a scheme+kind, newer extraction dates replace older ones.
    The chain is what powers 'what it replaced' in the UI."""
    linked = 0
    schemes = [row[0] for row in db.query(Deadline.scheme_key).distinct()]
    for skey in schemes:
        for kind in [r[0] for r in db.query(Deadline.kind).filter_by(scheme_key=skey).distinct()]:
            rows = (db.query(Deadline)
                    .filter_by(scheme_key=skey, kind=kind)
                    .join(Extraction)
                    .join(Notice)
                    .order_by(Notice.fetched_at.asc(), Deadline.date_value.asc())
                    .all())
            for i, row in enumerate(rows):
                row.is_current = (i == len(rows) - 1)
                if i > 0:
                    row.supersedes_id = rows[i - 1].id
                    linked += 1
    db.commit()
    return {"chains": linked}
