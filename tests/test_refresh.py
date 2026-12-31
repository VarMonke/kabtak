"""Run with: python -m unittest"""
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.app.bootstrap import is_due
from backend.app.db import Base
from backend.app.extract import pipeline
from backend.app.ingest import nsp
from backend.app.models import Deadline, Extraction, Notice, Source


def card(name, *dates):  # the markup of scholarships.gov.in/All-Scholarships
    return (f"<h6> {name}</h6><br>\n<!--  <h6>by  Some Ministry</h6>-->\n"
            + "".join(f'<span class="d-inline-block">{d} </span>\n' for d in dates)
            + '<div><a href="x.pdf">Specifications</a></div>')


NMMSS = "National Means Cum Merit Scholarship (Merit Based Scheme)"
SCHOOL = "PM YASASVI Central Sector Scheme Of Top Class Education In Schools For OBC, EBC And DNT Students (Merit Based Scheme)"
COLLEGE = SCHOOL.replace("Schools", "College")
BEEDI = "Financial Assistance For Education To The Wards Of Beedi/Cine/Iomc/Lsdm- Pre Matric (Welfare Based Scheme)"


class Refresh(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite://")
        Base.metadata.create_all(engine)
        self.db = Session(engine, autoflush=False)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(engine.dispose)
        self.addCleanup(self.db.close)
        for patch in (mock.patch.object(nsp, "SNAP_DIR", Path(folder.name)),
                      mock.patch.object(pipeline, "llm_proposals", return_value=[])):
            patch.start()
            self.addCleanup(patch.stop)

    def read(self, *cards):
        client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, text="".join(cards))))
        result = nsp.fetch_nsp(self.db, client, "nsp_schemes")
        pipeline.process_all(self.db)
        pipeline.link_supersession(self.db)
        return result

    def dates(self, key, kind="student_last_date"):
        """(current date, dates it replaced)"""
        rows = self.db.query(Deadline).filter_by(scheme_key=key, kind=kind).all()
        return ([d.date_value.isoformat() for d in rows if d.is_current],
                sorted(d.date_value.isoformat() for d in rows if not d.is_current))

    def add_release(self, text, scheme_key, day, published):
        """A press release read by an earlier version of the pipeline."""
        source = self.db.query(Source).filter_by(key="pib").first() or Source(key="pib")
        n = Notice(source=source, raw_text=text, title=text, content_hash=text[:64], published_at=published)
        ext = Extraction(notice=n, scheme_name=text[:40], scheme_key=scheme_key)
        self.db.add_all([n, Deadline(extraction=ext, scheme_key=scheme_key, kind="student_last_date",
                                     date_value=day, raw_text=text)])
        self.db.commit()

    def test_reads_every_labelled_date(self):
        self.read(card(NMMSS, "Scheme  Open from : 01-06-2026", "Student Application  Open till : 31-12-2026",
                       "Defective Application Verification Closed on:30-11-2026",
                       "Institute Verification Closed on :30-11-2026", "DNO/SNO/MNO Verification Open till:31-01-2027"),
                  card("NEC Merit Scholarship", "Student Application  Open till (for Renewal): 31-12-2026"))
        self.assertEqual(self.dates("nmmss"), (["2026-12-31"], []))
        self.assertEqual(self.dates("nmmss", "institute_verification"), (["2026-11-30"], []))
        self.assertEqual(self.dates("nmmss", "l2_verification"), (["2027-01-31"], []))
        self.assertEqual(self.dates("nec merit scholarship", "renewal_last_date"), (["2026-12-31"], []))
        self.assertEqual(self.dates("nec merit scholarship"), ([], []))
        self.assertEqual(self.db.query(Deadline.raw_text).filter_by(scheme_key="nmmss", kind="student_last_date").scalar(),
                         "Student Application Open till : 31-12-2026")

    def test_a_moved_date_replaces_the_old_one_and_can_move_back(self):
        first, second = (card(NMMSS, f"Student Application  Open till : {d}") for d in ("31-12-2026", "15-01-2027"))
        self.assertEqual(self.read(first)["new"], 1)
        self.assertEqual(self.read(first), {"parsed": 1, "new": 0, "existing": 1})
        self.read(second)
        self.assertEqual(self.dates("nmmss"), (["2027-01-15"], ["2026-12-31"]))
        self.read(first)
        self.assertEqual(self.dates("nmmss"), (["2026-12-31"], ["2027-01-15"]))

    def test_similar_names_stay_separate(self):
        self.read(card(SCHOOL, "Student Application  Open till : 31-12-2026"),
                  card(COLLEGE, "Student Application Closed on : 11-12-2026"))
        keys = {k for (k,) in self.db.query(Deadline.scheme_key)}
        self.assertEqual(len(keys), 2)
        self.assertEqual(self.db.query(Deadline).filter_by(is_current=True).count(), 2)

    def test_joins_press_releases_stored_under_an_older_key(self):
        self.add_release("Extension of Timelines for Pre-Matric Scholarship Scheme for Wards of Beedi Workers",
                         "prematric scholarship scheme", datetime(2026, 9, 30), datetime(2026, 9, 7))
        self.read(card(BEEDI, "Student Application Closed on : 31-10-2026"))
        self.assertEqual(self.dates("beedi pre matric"), (["2026-10-31"], ["2026-09-30"]))
        self.assertEqual(self.dates("prematric scholarship scheme"), ([], []))

    def test_one_unreadable_notice_does_not_stop_the_rest(self):
        real = pipeline.process_notice
        self.read(card(SCHOOL, "Student Application  Open till : 31-12-2026"))
        with mock.patch.object(pipeline, "process_notice",
                               side_effect=lambda db, n: 1 / 0 if n.title == SCHOOL[:120] else real(db, n)):
            self.read(card(NMMSS, "Student Application  Open till : 31-12-2026"))
        self.assertEqual(self.dates("nmmss"), (["2026-12-31"], []))

    def test_is_due_once_per_day_in_india(self):
        self.assertTrue(is_due(self.db, datetime(2026, 12, 31, 12)))
        self.read(card(NMMSS, "Student Application  Open till : 31-12-2026"))
        self.db.query(Notice).update({"last_checked_at": datetime(2026, 12, 31, 12)})
        self.assertFalse(is_due(self.db, datetime(2026, 12, 31, 18, 29)))  # 23:59 in India
        self.assertTrue(is_due(self.db, datetime(2026, 12, 31, 18, 31)))   # 00:01 the next day

    def test_a_page_with_no_schemes_leaves_the_refresh_due(self):
        self.assertEqual(self.read("<h1>Under maintenance</h1>")["parsed"], 0)
        self.assertTrue(is_due(self.db, datetime(2026, 12, 31, 12)))


if __name__ == "__main__":
    unittest.main()
