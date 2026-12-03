"""M24's tables, all `m24_` (spec §5.2).

An issue is a record of what was known on its day: once published its document never changes, and the
inputs it was made from are kept beside it (`m24_snapshot`), so it can always be explained and never
silently rewritten. A later correction appears as a note in the next issue.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime

from ai_core.timeutil import utcnow
from sqlalchemy import JSON, Column, LargeBinary, UniqueConstraint
from sqlmodel import Field, SQLModel


class Schedule(SQLModel, table=True):
    """When a student's reports arrive: an RFC 5545 rule, a local time and a timezone (spec §6.1)."""

    __tablename__ = "m24_schedule"

    candidate_id: str = Field(primary_key=True)
    rule: str
    #: For "every 14 days" this is the first delivery date; for "the Nth and Mth weekday", when it was set.
    dtstart: date
    at: str = "07:30"
    tz: str = "Asia/Kolkata"
    #: Every second issue is the Monthly edition.
    monthly: bool = True
    #: "institution" (the default) or "student" (they changed it).
    source: str = "institution"
    #: When the student joined, as far as M04 knows: the first window starts here (capped at 35 days).
    joined_at: datetime | None = None
    updated_at: datetime = Field(default_factory=utcnow)


class Issue(SQLModel, table=True):
    __tablename__ = "m24_issue"
    __table_args__ = (UniqueConstraint("candidate_id", "due_at", name="uq_m24_issue_due"),)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    candidate_id: str = Field(index=True)
    #: The instant this issue is for (UTC). With candidate_id, the idempotency key: one issue per due time.
    due_at: datetime
    window_start: datetime
    window_end: datetime
    issue_no: int
    #: fortnight | monthly
    kind: str
    #: full | light | quiet
    edition: str
    #: composing | composed | published | failed
    status: str = "composing"
    doc: dict | None = Field(default=None, sa_column=Column(JSON))
    pdf_sha256: str | None = None
    pages: int | None = None
    analysis_version: str = "1"
    attempts: int = 0
    last_error: str | None = None
    #: The student asked for it now (a preview), rather than the schedule bringing it.
    on_demand: bool = False
    composed_at: datetime | None = None
    published_at: datetime | None = None
    notified_at: datetime | None = None


class Snapshot(SQLModel, table=True):
    """What one source said for one issue (spec FR-24.7)."""

    __tablename__ = "m24_snapshot"
    __table_args__ = (UniqueConstraint("issue_id", "source", "route", name="uq_m24_snapshot"),)

    id: int | None = Field(default=None, primary_key=True)
    issue_id: uuid.UUID = Field(index=True)
    source: str
    route: str
    #: ok | missing
    status: str
    fetched_at: datetime = Field(default_factory=utcnow)
    payload: dict | list | None = Field(default=None, sa_column=Column(JSON))
    payload_sha256: str | None = None


class ReportPdf(SQLModel, table=True):
    __tablename__ = "m24_pdf"

    issue_id: uuid.UUID = Field(primary_key=True)
    data: bytes = Field(sa_column=Column(LargeBinary))


class Commitment(SQLModel, table=True):
    """An action the student said they would do; the next issue says whether it happened."""

    __tablename__ = "m24_commitment"

    issue_id: uuid.UUID = Field(primary_key=True)
    action_key: str = Field(primary_key=True)
    chosen_at: datetime = Field(default_factory=utcnow)
    #: done | not_done, filled in by the next issue
    outcome: str | None = None


class Share(SQLModel, table=True):
    """A student letting their mentor or a placement officer read their reports (spec §2.9)."""

    __tablename__ = "m24_share"

    candidate_id: str = Field(primary_key=True)
    grantee: str = Field(primary_key=True)
    #: "always" or "issue:<id>"
    scope: str = Field(primary_key=True)
    granted_at: datetime = Field(default_factory=utcnow)
    revoked_at: datetime | None = None


class Access(SQLModel, table=True):
    """Every read by anyone but the owner. The student sees this log (spec FR-24.27)."""

    __tablename__ = "m24_access"

    id: int | None = Field(default=None, primary_key=True)
    candidate_id: str = Field(index=True)
    issue_id: uuid.UUID | None = None
    reader: str
    role: str
    reason: str
    at: datetime = Field(default_factory=utcnow)


class Feedback(SQLModel, table=True):
    """The pilot's main measure: did it feel honest, and did it make them want to act (AC-24.9)."""

    __tablename__ = "m24_feedback"

    issue_id: uuid.UUID = Field(primary_key=True)
    honest: int | None = None
    motivating: int | None = None
    at: datetime = Field(default_factory=utcnow)
