"""Core tables. Design rule from the pitch: plain code decides what you see —
every extracted fact must trace back to a verbatim line in a stored snapshot."""
import hashlib
import re
from datetime import datetime, date

from sqlalchemy import (Column, Integer, String, Text, DateTime, Date, Boolean,
                        ForeignKey, Float, UniqueConstraint)
from sqlalchemy.orm import relationship

from .db import Base


class Source(Base):
    """A place we fetch notices from."""
    __tablename__ = "sources"
    id = Column(Integer, primary_key=True)
    key = Column(String, unique=True)          # nsp_home | pib | egazette
    name = Column(String)
    base_url = Column(String)


class Notice(Base):
    """One fetched notice/page snapshot. The raw text is the ground truth."""
    __tablename__ = "notices"
    __table_args__ = (UniqueConstraint("source_id", "content_hash", name="uq_notice_content"),)
    id = Column(Integer, primary_key=True)
    source_id = Column(Integer, ForeignKey("sources.id"), index=True)
    source_url = Column(String, index=True)
    external_id = Column(String, index=True)    # PRID, gazette id, slug if any
    title = Column(Text)
    raw_text = Column(Text)                     # cleaned visible text
    content_hash = Column(String(64))
    snapshot_path = Column(String)              # raw html/pdf on disk
    published_at = Column(DateTime)             # when the source claims publication
    fetched_at = Column(DateTime, default=datetime.utcnow)
    last_checked_at = Column(DateTime, default=datetime.utcnow)

    extractions = relationship("Extraction", back_populates="notice", cascade="all, delete-orphan")
    source = relationship("Source")

    @staticmethod
    def hash_text(t: str) -> str:
        # whitespace-insensitive: stripping inline artifacts (visitor counters etc.)
        # must not make identical content look like a new version
        norm = re.sub(r"\s+", " ", t).strip()
        return hashlib.sha256(norm.encode("utf-8")).hexdigest()


class Extraction(Base):
    """LLM-read facts about one notice. Only survives if verification passes."""
    __tablename__ = "extractions"
    id = Column(Integer, primary_key=True)
    notice_id = Column(Integer, ForeignKey("notices.id"), index=True)
    scheme_name = Column(String, index=True)        # as written in the notice
    scheme_key = Column(String, index=True)          # normalized for linking
    notice_type = Column(String)                     # extension | announcement | correction | result | other
    verbatim_sentence = Column(Text)                 # exact line the date came from
    eligibility = Column(Text)                       # JSON list of verbatim-verified phrases
    verified = Column(Boolean, default=False)        # verbatim found in raw_text
    model = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    notice = relationship("Notice", back_populates="extractions")
    deadlines = relationship("Deadline", back_populates="extraction", cascade="all, delete-orphan")


class Deadline(Base):
    """One dated fact. kind: student_last_date | institute_verification | l2_verification |
    renewal_last_date | effective_date | other. supersedes_id links the replacement chain."""
    __tablename__ = "deadlines"
    id = Column(Integer, primary_key=True)
    extraction_id = Column(Integer, ForeignKey("extractions.id"), index=True)
    scheme_key = Column(String, index=True)
    kind = Column(String, index=True)
    date_value = Column(Date, index=True)
    raw_text = Column(Text)                     # the exact words this date came from
    confidence = Column(Float, default=1.0)
    supersedes_id = Column(Integer, ForeignKey("deadlines.id"), nullable=True)
    is_current = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    extraction = relationship("Extraction", back_populates="deadlines")
