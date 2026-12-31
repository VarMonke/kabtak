"""Fetcher: scholarships.gov.in homepage announcements and scheme list.

The NSP homepage carries per-scheme announcement paragraphs in a static HTML
scroll section, and /All-Scholarships lists every scheme with its dates. Each
entry is stored as its own notice — per-entry hashing means a deadline edit
produces a NEW notice version while the old one survives, which is the temporal backbone of the whole product.
"""
import hashlib
import re
from datetime import datetime
from html import unescape
from pathlib import Path

import httpx
from sqlalchemy.orm import Session

from ..models import Notice, Source

NSP_URL = "https://scholarships.gov.in/"
SNAP_DIR = Path("data/snapshots/nsp")

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")


def _clean(html_fragment: str) -> str:
    txt = re.sub(r"<br\s*/?>", "\n", html_fragment, flags=re.I)
    txt = re.sub(r"<[^>]+>", "", txt)
    txt = unescape(txt)
    return re.sub(r"[ \t]+", " ", txt).strip()


def parse_announcements(html: str) -> list[str]:
    """Pull the announcement paragraphs out of the homepage HTML."""
    m = re.search(r'<div id="table_scroll">(.*?)</div>\s*</div>', html, re.S)
    if not m:
        # fallback: grab the announcement section more loosely
        m = re.search(r'class="announ-scroll[^"]*"[^>]*>(.*?)</section>', html, re.S)
    if not m:
        return []
    block = m.group(1)
    paras = re.findall(r"<p[^>]*>(.*?)</p>", block, re.S)
    return [c for c in (_clean(p) for p in paras) if len(c) > 30]


def parse_schemes(html: str) -> list[str]:
    """Every scheme on the portal's own list: its name, then one line per date."""
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    out = []
    for card in re.split(r"(?=<h6>)", html)[1:]:
        name = re.match(r"<h6>(.*?)</h6>", card, re.S)
        if not name:
            continue  # one broken entry must not cost us the others
        text = "\n".join(re.sub(r"\s+", " ", _clean(t))
                         for t in [name.group(1), *re.findall(r"<span[^>]*>(.*?)</span>", card, re.S)])
        dates = [p["verbatim"] for p in scheme_proposals(text)]  # only the labelled ones
        if dates:
            out.append("\n".join([text.split("\n")[0], *dates]))
    return out


CARD_DATE = re.compile(r"\d{2}-\d{2}-\d{4}")
CARD_KINDS = [
    (r"student application .*renewal", "renewal_last_date"),
    (r"student application", "student_last_date"),
    (r"institute verification", "institute_verification"),
    (r"dno/sno/mno verification", "l2_verification"),
]


def scheme_proposals(text: str) -> list[dict]:
    """Dates from one parse_schemes() entry. The list labels every date, so no AI is needed."""
    name, *lines = text.split("\n")
    out = []
    for line in lines:
        kind = next((k for pat, k in CARD_KINDS if re.match(pat, line, re.I)), None)
        found = CARD_DATE.search(line)
        if kind and found:
            out.append({"kind": kind, "date_text": found.group(), "verbatim": line,
                        "scheme_name": name, "source": "portal"})
    return out


PAGES = {  # source key -> (name, url, parser)
    "nsp_home": ("NSP homepage announcements", NSP_URL, parse_announcements),
    "nsp_schemes": ("NSP scheme list", NSP_URL + "All-Scholarships", parse_schemes),
}


def _external_id(key: str, text: str, h: str) -> str:
    if key == "nsp_schemes":  # the same for every version of one scheme's entry
        return "nsp-scheme-" + re.sub(r"[^a-z0-9]+", "-", text.split("\n")[0].lower()).strip("-")
    return f"nsp-ann-{h[:12]}"


def fetch_nsp(db: Session, client: httpx.Client | None = None, key: str = "nsp_home") -> dict:
    name, url, parse = PAGES[key]
    close = client is None
    client = client or httpx.Client(headers={"User-Agent": UA}, timeout=30, follow_redirects=True)
    try:
        r = client.get(url)
        r.raise_for_status()
        html = r.text

        source = db.query(Source).filter_by(key=key).first()
        if not source:
            source = Source(key=key, name=name, base_url=url)
            db.add(source)
            db.flush()

        snap = SNAP_DIR / f"{key.removeprefix('nsp_')}-{datetime.utcnow():%Y%m%d-%H%M%S}.html"
        texts = parse(html)
        new, existing = 0, 0
        for text in dict.fromkeys(texts):
            h = hashlib.sha256(text.encode()).hexdigest()
            n = db.query(Notice).filter_by(source_id=source.id, content_hash=h).first()
            if n:
                if db.query(Notice).filter(Notice.external_id == n.external_id,
                                           Notice.fetched_at > n.fetched_at).first():
                    n.fetched_at = datetime.utcnow()  # the page went back to this older version
                n.last_checked_at = datetime.utcnow()
                existing += 1
                continue
            db.add(Notice(
                source_id=source.id,
                source_url=url,
                external_id=_external_id(key, text, h),
                title=text.split("\n")[0][:120],
                raw_text=text,
                content_hash=h,
                snapshot_path=str(snap),
                last_checked_at=datetime.utcnow(),
            ))
            new += 1
        if new:  # an unchanged page needs no second copy
            SNAP_DIR.mkdir(parents=True, exist_ok=True)
            snap.write_text(html, encoding="utf-8")
        db.commit()
        return {"parsed": len(texts), "new": new, "existing": existing}
    finally:
        if close:
            client.close()


if __name__ == "__main__":
    from ..db import SessionLocal, engine, Base
    Base.metadata.create_all(engine)
    print(fetch_nsp(SessionLocal()))
