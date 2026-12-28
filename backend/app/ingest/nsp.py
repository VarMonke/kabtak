"""Fetcher: scholarships.gov.in homepage announcements.

The NSP homepage carries per-scheme announcement paragraphs in a static HTML
scroll section. Each paragraph is stored as its own notice — per-paragraph
hashing means a deadline edit produces a NEW notice version while the old one
survives, which is the temporal backbone of the whole product.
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


def fetch_nsp(db: Session, client: httpx.Client | None = None) -> dict:
    close = client is None
    client = client or httpx.Client(headers={"User-Agent": UA}, timeout=30, follow_redirects=True)
    try:
        r = client.get(NSP_URL)
        r.raise_for_status()
        html = r.text

        SNAP_DIR.mkdir(parents=True, exist_ok=True)
        snap = SNAP_DIR / f"home-{datetime.utcnow():%Y%m%d-%H%M%S}.html"
        snap.write_text(html, encoding="utf-8")

        source = db.query(Source).filter_by(key="nsp_home").first()
        if not source:
            source = Source(key="nsp_home", name="NSP homepage announcements", base_url=NSP_URL)
            db.add(source)
            db.flush()

        texts = parse_announcements(html)
        new, existing = 0, 0
        for i, text in enumerate(texts):
            h = hashlib.sha256(text.encode()).hexdigest()
            n = db.query(Notice).filter_by(source_id=source.id, content_hash=h).first()
            if n:
                n.last_checked_at = datetime.utcnow()
                existing += 1
                continue
            db.add(Notice(
                source_id=source.id,
                source_url=NSP_URL,
                external_id=f"nsp-ann-{h[:12]}",
                title=text[:120],
                raw_text=text,
                content_hash=h,
                snapshot_path=str(snap),
                last_checked_at=datetime.utcnow(),
            ))
            new += 1
        db.commit()
        return {"parsed": len(texts), "new": new, "existing": existing, "snapshot": str(snap)}
    finally:
        if close:
            client.close()


if __name__ == "__main__":
    from ..db import SessionLocal, engine, Base
    Base.metadata.create_all(engine)
    print(fetch_nsp(SessionLocal()))
