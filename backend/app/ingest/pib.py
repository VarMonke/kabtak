"""Fetcher: PIB press releases (pib.gov.in).

Individual releases parse cleanly from PressReleasePage.aspx?PRID=<id> with
reg=3&lang=1 forcing English. Discovery is scan-based with throttling plus a
curated seed list for known stories (e.g. the NMMSS extension chain).
"""
import re
import time
from datetime import datetime
from html import unescape
from pathlib import Path

import httpx
from tenacity import retry, stop_after_attempt, wait_fixed
from sqlalchemy.orm import Session

from ..models import Notice, Source

BASE = "https://www.pib.gov.in/PressReleasePage.aspx?PRID={prid}&reg=3&lang=1"
SNAP_DIR = Path("data/snapshots/pib")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

MONTHS = {m: i for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


def parse_release(html: str) -> dict | None:
    tm = re.search(r'<h1 id="Titleh2">(.*?)</h1>', html, re.S)
    if not tm:
        return None
    title = unescape(re.sub(r"<[^>]+>", "", tm.group(1))).strip()

    dm = re.search(r"Posted On:\s*(\d{2})\s([A-Z]{3})\s(\d{4})\s+(\d{1,2}):(\d{2})(AM|PM)", html)
    posted = None
    if dm:
        d, mon, y, hh, mm, ap = dm.groups()
        hour = int(hh) % 12 + (12 if ap == "PM" else 0)
        posted = datetime(int(y), MONTHS[mon], int(d), hour, int(mm))

    # body: everything in the release content area, stripped
    bm = re.search(r'id="PdfData"|class="release-content"', html)
    body_html = html
    # PIB body paragraphs live in divs after PrDateTime; crude but effective:
    start = html.find('id="PrDateTime"')
    if start > -1:
        end = html.find('id="divReleaseId"', start)
        if end == -1:
            end = html.find("Similar Posts", start)
        body_html = html[start:end if end > -1 else start + 60000]
    text = re.sub(r"<script[^>]*>.*?</script>", " ", body_html, flags=re.S)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.S)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</p>", "\n\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    # the visitor counter increments on every view — strip it or every fetch
    # looks like a content change and spawns a bogus new notice version
    text = re.sub(r"Visitor Counter\s*:\s*\d+", "", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()

    return {"title": title, "posted": posted, "text": text}


def store_release(db: Session, prid: int, html: str, parsed: dict, snap: Path) -> tuple[Notice, bool]:
    source = db.query(Source).filter_by(key="pib").first()
    if not source:
        source = Source(key="pib", name="PIB press releases", base_url="https://www.pib.gov.in/")
        db.add(source)
        db.flush()
    h = Notice.hash_text(parsed["text"])
    existing = db.query(Notice).filter_by(source_id=source.id, content_hash=h).first()
    if existing:
        existing.last_checked_at = datetime.utcnow()
        return existing, False
    n = Notice(
        source_id=source.id,
        source_url=BASE.format(prid=prid),
        external_id=f"PRID-{prid}",
        title=parsed["title"],
        raw_text=parsed["text"],
        content_hash=h,
        snapshot_path=str(snap),
        published_at=parsed["posted"],
        last_checked_at=datetime.utcnow(),
    )
    db.add(n)
    return n, True


@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def fetch_release(db: Session, prid: int, client: httpx.Client) -> tuple[bool, str]:
    r = client.get(BASE.format(prid=prid))
    if r.status_code != 200:
        return False, f"http {r.status_code}"
    parsed = parse_release(r.text)
    if not parsed or len(parsed["text"]) < 200:
        return False, "unparseable/empty"
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    snap = SNAP_DIR / f"{prid}.html"
    snap.write_text(r.text, encoding="utf-8")
    _, is_new = store_release(db, prid, r.text, parsed, snap)
    db.commit()
    return is_new, parsed["title"][:80]


def scan_recent(db: Session, latest_prid: int, depth: int = 150, delay: float = 0.6,
                keywords: tuple[str, ...] = ("scholarship", "scholarships", "fellowship")) -> dict:
    """Scan backward from the latest known PRID, keeping only keyword hits."""
    client = httpx.Client(headers={"User-Agent": UA}, timeout=30, follow_redirects=True)
    hits, scanned, errors = [], 0, 0
    try:
        for prid in range(latest_prid, latest_prid - depth, -1):
            scanned += 1
            try:
                r = client.get(BASE.format(prid=prid))
                if r.status_code != 200:
                    errors += 1
                    continue
                parsed = parse_release(r.text)
                if not parsed:
                    errors += 1
                    continue
                hay = (parsed["title"] + " " + parsed["text"][:2000]).lower()
                if any(k in hay for k in keywords):
                    SNAP_DIR.mkdir(parents=True, exist_ok=True)
                    snap = SNAP_DIR / f"{prid}.html"
                    snap.write_text(r.text, encoding="utf-8")
                    _, is_new = store_release(db, prid, r.text, parsed, snap)
                    db.commit()
                    hits.append({"prid": prid, "title": parsed["title"][:80], "new": is_new})
            except Exception:
                errors += 1
            time.sleep(delay)
    finally:
        client.close()
    return {"scanned": scanned, "hits": hits, "errors": errors}
