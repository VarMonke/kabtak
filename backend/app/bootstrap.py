"""Startup bootstrap: if the database is empty, ingest sources and extract.
Makes any fresh deploy self-healing — the demo rebuilds itself in minutes."""
import threading

from .db import SessionLocal, engine, Base
from .models import Notice, Extraction, Deadline


def bootstrap():
    def work():
        try:
            Base.metadata.create_all(engine)
            db = SessionLocal()
            if db.query(Notice).count() > 0:
                return  # already populated
            print("[bootstrap] empty db — ingesting sources")
            import httpx
            from .ingest.nsp import fetch_nsp
            from .ingest.pib import fetch_release
            from .extract.pipeline import process_all, link_supersession

            print("[bootstrap] nsp:", fetch_nsp(db))
            client = httpx.Client(headers={"User-Agent": "Mozilla/5.0"}, timeout=30,
                                  follow_redirects=True)
            # the NMMSS extension chain + a recent release for breadth
            for prid in (2305633, 2317657, 2330936):
                try:
                    print("[bootstrap] pib", prid, fetch_release(db, prid, client))
                except Exception as e:
                    print("[bootstrap] pib", prid, "failed:", e)
            client.close()

            results = process_all(db)
            print(f"[bootstrap] extracted {sum(1 for r in results if 'verified' in r)} notices")
            print("[bootstrap] linked:", link_supersession(db))
            print("[bootstrap] done")
        except Exception as e:
            print("[bootstrap] fatal:", e)
    threading.Thread(target=work, daemon=True).start()
