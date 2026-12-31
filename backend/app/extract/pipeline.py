"""Extraction pipeline: propose (regex fast path, LLM fallback) -> verify -> store."""
import json
import re
from datetime import datetime, date

from sqlalchemy.orm import Session

from ..models import Notice, Extraction, Deadline
from ..ingest.nsp import scheme_proposals
from .llm import regex_proposals, llm_proposals, llm_last_meta
from .verify import verify_proposal, normalize


NAME_CANDIDATE_RE = re.compile(
    r"((?:PM[-–\s][A-Za-z]+\s+)?[A-Z][A-Za-z&()\s'-]{5,100}?"
    r"(?:Scheme|Scholarship|Yojana))"
    r"((?:\s+[Ff]or\s+[A-Z][A-Za-z, &()'-]{3,80})?)"
)


ACRONYM_RE = re.compile(r"([A-Z][A-Za-z-]*(?:[\s-][A-Za-z()-]+){1,9}?)\s*\(([A-Z]{3,12})\)")


def acronym_expansion(text: str) -> tuple[str, str] | None:
    """'(NMMSS)' style acronyms are the most canonical scheme identity there is —
    returns (key, expansion) for the first scheme-ish acronym."""
    for m in ACRONYM_RE.finditer(text):
        acr = m.group(2)
        if acr in {"NSP", "OTR", "PIB", "DBT", "CSC", "FAQ", "PDF"}:
            continue
        expansion = m.group(1).strip()
        # trim leading sentence fragments — keep at most the last 7 words
        words = expansion.split()
        expansion = " ".join(words[-7:])
        if re.search(r"scheme|scholarship|yojana", expansion, re.I) or len(acr) >= 4:
            return acr.lower(), expansion
    return None


def display_name(text: str) -> str | None:
    """Pull a clean scheme name out of notice prose."""
    ac = acronym_expansion(text)
    if ac:
        return ac[1]
    m = NAME_CANDIDATE_RE.search(text)
    if not m:
        return None
    name = (m.group(1) + (m.group(2) or "")).strip()
    name = re.sub(r"\s+", " ", name)
    if len(name) > 140:
        name = m.group(1).strip()
    return name


# one scheme that the portal and the press releases name differently
SAME_SCHEME = [
    (r"national means.cum.merit|\bNMMSS\b", "nmmss"),
    (r"pre.matric.{0,60}beedi|beedi.{0,40}pre.matric", "beedi pre matric"),
]


def same_scheme(text: str) -> str | None:
    return next((key for pat, key in SAME_SCHEME if re.search(pat, text, re.I)), None)


def scheme_key(name: str | None, fallback_text: str) -> str:
    """Normalize a scheme name for linking. Acronyms win; else notice text cues."""
    ac = acronym_expansion(fallback_text)
    if ac:
        return ac[0]
    known = same_scheme(fallback_text)
    if known:
        return known
    raw = (name or "").strip() or (display_name(fallback_text) or "unknown")
    raw = re.sub(r"\((merit|welfare) based scheme\)", "", raw.lower())  # the portal adds it, notices often don't
    key = re.sub(r"[^a-z0-9 ]", "", raw)
    key = re.sub(r"\s+", " ", key).strip()
    return key[:120]


def process_notice(db: Session, notice: Notice) -> dict:
    """Extract deadlines from one notice. Idempotent: skips if already extracted."""
    if db.query(Extraction).filter_by(notice_id=notice.id).first():
        return {"notice": notice.id, "status": "already processed"}

    if notice.source.key == "nsp_schemes":
        proposals, elig = scheme_proposals(notice.raw_text), []
    else:
        # LLM is the reader (the pitch's architecture); regex is the zero-cost fallback.
        # Both must pass the same verbatim verification — the model never decides.
        proposals = llm_proposals(notice.raw_text)
        if not proposals:
            proposals = regex_proposals(notice.raw_text)
        else:
            # merge in any regex finds the LLM missed (deduped by kind+date later)
            proposals = proposals + [r for r in regex_proposals(notice.raw_text)
                                     if r["date_text"] not in {p["date_text"] for p in proposals}]

        # eligibility phrases face the same judge: verbatim in the notice or dropped
        norm_text = normalize(notice.raw_text)
        elig = [ph for ph in (llm_last_meta().get("eligibility") if proposals else [])
                if ph and normalize(ph) in norm_text]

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
        scheme_name=first.get("scheme_name") or display_name(notice.raw_text) or notice.title[:120],
        scheme_key=skey,
        notice_type=first.get("notice_type") or "announcement",
        verbatim_sentence=first["verbatim"],
        eligibility=json.dumps(elig),
        verified=True,
        model=first.get("source", "regex"),
    )
    db.add(ext)
    db.flush()

    seen = set()
    for v in verified:
        key = (v["kind"], v["date_value"])
        if key in seen:
            continue
        seen.add(key)
        db.add(Deadline(
            extraction_id=ext.id,
            scheme_key=skey,
            kind=v["kind"],
            date_value=date.fromisoformat(v["date_value"]),
            raw_text=v["verbatim"],
            is_current=False,  # link_supersession decides, so nobody sees a half-finished refresh
        ))
    db.commit()
    return {"notice": notice.id, "verified": len(verified), "dropped": dropped, "scheme": skey}


def process_all(db: Session) -> list[dict]:
    # shortcut: notices without a date are read again every day (about a dozen Gemini calls),
    # mark them as read once that count grows
    results = []
    for (notice_id,) in db.query(Notice.id).order_by(Notice.id).all():
        try:
            results.append(process_notice(db, db.get(Notice, notice_id)))
        except Exception as e:  # one unreadable notice must not stop the others
            db.rollback()
            results.append({"notice": notice_id, "status": f"failed: {e}"})
    return results


def rekey(db: Session) -> None:
    """File notices under the scheme they are about, whatever name they were stored with."""
    exts = db.query(Extraction).all()
    listed = {normalize(re.sub(r"\((merit|welfare) based scheme\)", "", e.scheme_name, flags=re.I)): e.scheme_key
              for e in exts if e.model == "portal"}
    for ext in exts:
        text = ext.notice.raw_text
        if ext.model == "portal" or acronym_expansion(text):
            continue
        named = {key for name, key in listed.items() if name in normalize(text)}
        key = same_scheme(text) or (named.pop() if len(named) == 1 else ext.scheme_key)
        if key != ext.scheme_key:
            ext.scheme_key = key
            for dl in ext.deadlines:
                dl.scheme_key = key
    db.flush()


def link_supersession(db: Session) -> dict:
    """Plain-code linking: within a scheme+kind, newer extraction dates replace older ones.
    The chain is what powers 'what it replaced' in the UI."""
    rekey(db)
    linked = 0
    schemes = [row[0] for row in db.query(Deadline.scheme_key).distinct()]
    for skey in schemes:
        for kind in [r[0] for r in db.query(Deadline.kind).filter_by(scheme_key=skey).distinct()]:
            from sqlalchemy import func
            rows = (db.query(Deadline)
                    .filter_by(scheme_key=skey, kind=kind)
                    .join(Extraction)
                    .join(Notice)
                    .order_by(func.coalesce(Notice.published_at, Notice.fetched_at).asc(),
                              Deadline.date_value.asc())
                    .all())
            # the portal's scheme list is its current state, so its homepage text never overrules it
            sources = {r.id: r.extraction.notice.source.key for r in rows}
            if "nsp_schemes" in sources.values():
                rows.sort(key=lambda r: sources[r.id] != "nsp_home")
            # dedupe: one canonical row per distinct date (latest-published wins),
            # chain only rows where the date actually changed
            canonical = {}
            for row in rows:
                canonical[row.date_value] = row  # rows are pub-ordered; later overwrites
            chain = sorted(canonical.values(), key=lambda r: (
                rows.index(r) if r in rows else 0))
            # preserve publication order of the canonical rows
            chain = [r for r in rows if canonical.get(r.date_value) is r]
            seen = set()
            ordered = []
            for r in chain:
                if r.date_value not in seen:
                    seen.add(r.date_value)
                    ordered.append(r)
            canon_ids = {r.id for r in ordered}
            for row in rows:
                if row.id not in canon_ids:
                    row.is_current = False
                    row.supersedes_id = None
            for i, row in enumerate(ordered):
                row.is_current = (i == len(ordered) - 1)
                row.supersedes_id = ordered[i - 1].id if i > 0 else None
                if i > 0:
                    linked += 1
    db.commit()
    return {"chains": linked}
