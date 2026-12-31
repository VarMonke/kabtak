"""Keep the notices fresh: read every source on first boot, then once a day.

A fresh deploy fills itself, and a moved deadline shows up without anyone running anything.
Refresh by hand with: python -m backend.app.bootstrap
"""
import threading
import time
from datetime import datetime, timedelta

import httpx
from sqlalchemy import func

from .db import SessionLocal, engine, Base
from .extract.pipeline import process_all, link_supersession
from .ingest.nsp import UA, fetch_nsp
from .ingest.pib import fetch_release
from .models import Extraction, Notice, Source

IST = timedelta(hours=5, minutes=30)
# the NMMSS extension chain, and the pre-matric one for beedi, cinema and mine workers
PIB_RELEASES = (2305633, 2317657, 2330936, 2307444)


def refresh(db) -> None:
    with httpx.Client(headers={"User-Agent": UA}, timeout=30, follow_redirects=True) as client:
        # the scheme list goes last: it is the portal's current state, so it wins over older pages
        jobs = [(f"pib {prid}", fetch_release, (db, prid, client)) for prid in PIB_RELEASES]
        jobs += [(key, fetch_nsp, (db, client, key)) for key in ("nsp_home", "nsp_schemes")]
        for name, fetch, args in jobs:
            try:
                print(f"[refresh] {name}:", fetch(*args))
            except Exception as e:  # one site being down must not stop the others
                db.rollback()
                print(f"[refresh] {name} failed:", e)
    results = process_all(db)
    print(f"[refresh] read {sum('verified' in r for r in results)} new notices")
    print("[refresh] linked:", link_supersession(db))


def is_due(db, now: datetime) -> bool:
    """True until the scheme list has been read on this calendar day in India (now is UTC)."""
    listed = db.query(Notice).join(Source, Notice.source_id == Source.id).filter(Source.key == "nsp_schemes")
    if listed.outerjoin(Extraction).filter(Extraction.id.is_(None)).first():
        return True  # downloaded but not read: the last refresh was cut short
    last = listed.with_entities(func.max(Notice.last_checked_at)).scalar()
    return last is None or (last + IST).date() < (now + IST).date()


def bootstrap():
    # runs inside the web app, so it needs no cron on the server; expects a single uvicorn worker
    def work():
        try:
            with SessionLocal() as db:
                link_supersession(db)  # finish what a restart may have cut short
        except Exception as e:
            print("[refresh] linking failed:", e)
        while True:
            try:
                with SessionLocal() as db:
                    if is_due(db, datetime.utcnow()):
                        refresh(db)
            except Exception as e:
                print("[refresh] failed:", e)
            time.sleep(3600)
    threading.Thread(target=work, daemon=True).start()


if __name__ == "__main__":
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        refresh(db)
