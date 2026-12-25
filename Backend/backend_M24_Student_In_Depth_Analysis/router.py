"""M24's routes (spec §7). The noun is `analysis`: unique on the shell's proxy table and no prefix of another.

Who may call what is decided in access.py on Core's rule; every read of a report by anyone but its owner is
logged where the student can see it.
"""

from __future__ import annotations

import uuid
from functools import lru_cache
from typing import Annotated, Any
from zoneinfo import available_timezones

from ai_core.service import is_service
from ai_core.timeutil import utcnow
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from sqlmodel import Session, desc, select

from . import compose as composer
from . import schedule, upstreams
from .access import require_owner, require_owner_or_admin, require_reader
from .db import get_session
from .models import Access, Commitment, Feedback, Issue, ReportPdf, Share
from .upstreams import Reader, Upstreams


@lru_cache(maxsize=1)
def _time_zones() -> frozenset[str]:
    """Every IANA name this machine's time-zone database knows, read once."""
    return frozenset(available_timezones())


router = APIRouter(prefix="/v1/analysis", tags=["analysis"])
SessionDep = Annotated[Session, Depends(get_session)]

_reader: Reader | None = None
_notify = upstreams.notify


def get_reader() -> Reader:
    global _reader
    if _reader is None:
        _reader = Upstreams()
    return _reader


def set_reader(reader: Reader | None, notify=None) -> None:  # noqa: ANN001 - the tests' fakes
    global _reader, _notify
    _reader = reader
    _notify = notify or upstreams.notify


def notifier():  # noqa: ANN201
    return _notify


def _issue(db: Session, issue_id: uuid.UUID) -> Issue:
    found = db.get(Issue, issue_id)
    if found is None or found.status != "published":  # a written one waits for its hour
        raise HTTPException(status_code=404, detail="No such report.")
    return found


# ── reports ─────────────────────────────────────────────────────────────────────────────────────


@router.get("/candidates/{candidate_id}/reports")
def list_reports(
    candidate_id: str,
    request: Request,
    db: SessionDep,
    limit: int = Query(20, ge=1, le=100),
    reason: str | None = None,
) -> list[dict]:
    require_reader(request, db, candidate_id, None, reason)
    composer.schedule_row(
        db, candidate_id, utcnow()
    )  # a student who opens /reports is enrolled on the default
    rows = db.exec(
        select(Issue)
        .where(Issue.candidate_id == candidate_id, Issue.status == "published")
        .order_by(desc(Issue.due_at))
        .limit(limit)
    ).all()
    return [composer.issue_view(r) for r in rows]


# The PDF route comes first: `{issue_id}.pdf` is not a UUID, and the document route would refuse it.
@router.get("/reports/{issue_id}.pdf")
def get_pdf(issue_id: uuid.UUID, request: Request, db: SessionDep, reason: str | None = None) -> Response:
    issue = _issue(db, issue_id)
    require_reader(request, db, issue.candidate_id, issue.id, reason)
    pdf = db.get(ReportPdf, issue.id)
    if pdf is None:
        raise HTTPException(
            status_code=404, detail="This report has no PDF: a quiet fortnight has only its note."
        )
    day = composer.as_utc(issue.due_at).date().isoformat()
    return Response(
        pdf.data,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="WePrepare-report-{day}.pdf"'},
    )


@router.get("/reports/{issue_id}")
def get_report(issue_id: uuid.UUID, request: Request, db: SessionDep, reason: str | None = None) -> dict:
    issue = _issue(db, issue_id)
    require_reader(request, db, issue.candidate_id, issue.id, reason)
    return {**composer.issue_view(issue), "doc": issue.doc}


@router.post("/candidates/{candidate_id}/compose")
def compose_now(candidate_id: str, request: Request, db: SessionDep) -> dict:
    """A report now, covering since the last one (the student asking, or an admin)."""
    require_owner_or_admin(request, candidate_id)
    issue = composer.compose_now(db, get_reader(), candidate_id, notifier())
    if issue is None:
        # Two reasons, two sentences: a student who joined today was told "The last report was less
        # than a week ago" on a page that said "No report yet" (21 Dec live run, #106).
        detail = (
            "The last report was less than a week ago; the next one covers this."
            if composer.issues(db, candidate_id)
            else "A report needs a week to cover, and you joined less than a week ago. "
            "Your first one arrives on the next report day after that."
        )
        raise HTTPException(status_code=409, detail=detail)
    if issue.status == "failed":
        waiting = (issue.last_error or "").startswith(composer.WAITING)
        raise HTTPException(
            status_code=503,
            detail="Your practice can't be read right now, so a report would say nothing. "
            "Try again in a few minutes."
            if waiting
            else "The report couldn't be written just now. Try again in a few minutes.",
        )
    return composer.issue_view(issue)


# ── the schedule ────────────────────────────────────────────────────────────────────────────────


class ScheduleIn(BaseModel):
    rule: str = Field(..., examples=["FREQ=MONTHLY;BYDAY=2MO,4MO", "FREQ=WEEKLY;INTERVAL=2;BYDAY=TH"])
    #: For every-14-days: the first delivery date.
    start: str | None = None
    at: str = "07:30"
    tz: str = "Asia/Kolkata"
    monthly: bool = True


def _schedule_view(db: Session, row) -> dict:  # noqa: ANN001
    rule = schedule.rule_for(row)
    last = composer.issues(db, row.candidate_id)
    return {
        "rule": row.rule,
        "start": row.dtstart.isoformat(),
        "at": row.at,
        "tz": row.tz,
        "monthly": row.monthly,
        "source": row.source,
        "says": schedule.describe(rule),
        "next": schedule.preview(
            rule,
            utcnow(),
            composer.as_utc(last[0].due_at) if last else None,
            len(last) + 1,
            composer.joined_at(db, row, get_reader()),
        ),
    }


@router.get("/candidates/{candidate_id}/schedule")
def get_schedule(candidate_id: str, request: Request, db: SessionDep) -> dict:
    require_owner_or_admin(request, candidate_id)
    return _schedule_view(db, composer.schedule_row(db, candidate_id, utcnow()))


@router.put("/candidates/{candidate_id}/schedule")
def put_schedule(candidate_id: str, body: ScheduleIn, request: Request, db: SessionDep) -> dict:
    require_owner_or_admin(request, candidate_id)
    from datetime import date
    from zoneinfo import ZoneInfoNotFoundError

    try:
        rule = schedule.validate(body.rule)
        schedule.parse_at(body.at)
        # A name from the time-zone database, never anything else: ZoneInfo()
        # turns the string into a file path, and whitespace or "../" in it
        # raised OSError, a 500 (Deployment_Analysis clearance, FINDINGS M6).
        if body.tz not in _time_zones():
            raise ValueError(f"{body.tz.strip()[:40] or 'That'} isn't a time zone we know.")
        start = date.fromisoformat(body.start) if body.start else utcnow().date()
    except (schedule.ScheduleError, ValueError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(
            status_code=422, detail=str(exc) or "That schedule isn't one we can keep."
        ) from exc
    row = composer.schedule_row(db, candidate_id, utcnow())
    row.rule, row.dtstart, row.at, row.tz, row.monthly = rule, start, body.at, body.tz, body.monthly
    row.source, row.updated_at = "student", utcnow()
    db.add(row)
    db.commit()
    db.refresh(row)
    return _schedule_view(db, row)


# ── what the student does with a report ─────────────────────────────────────────────────────────


class CommitIn(BaseModel):
    action_keys: list[str] = Field(..., min_length=1, max_length=3)


@router.post("/reports/{issue_id}/commitments")
def commit(issue_id: uuid.UUID, body: CommitIn, request: Request, db: SessionDep) -> dict:
    issue = _issue(db, issue_id)
    require_owner(request, issue.candidate_id)
    keys = {a["key"] for a in (issue.doc or {}).get("actions", [])}
    for key in body.action_keys:
        if key not in keys:
            raise HTTPException(status_code=422, detail="That isn't one of this report's actions.")
        if db.get(Commitment, (issue.id, key)) is None:
            db.add(Commitment(issue_id=issue.id, action_key=key))
    db.commit()
    return {"committed": body.action_keys}


class FeedbackIn(BaseModel):
    honest: int | None = Field(None, ge=1, le=5)
    motivating: int | None = Field(None, ge=1, le=5)


@router.post("/reports/{issue_id}/feedback")
def feedback(issue_id: uuid.UUID, body: FeedbackIn, request: Request, db: SessionDep) -> dict:
    issue = _issue(db, issue_id)
    require_owner(request, issue.candidate_id)
    row = db.get(Feedback, issue.id) or Feedback(issue_id=issue.id)
    row.honest = body.honest if body.honest is not None else row.honest
    row.motivating = body.motivating if body.motivating is not None else row.motivating
    row.at = utcnow()
    db.add(row)
    db.commit()
    return {"honest": row.honest, "motivating": row.motivating}


# ── sharing and the access log ──────────────────────────────────────────────────────────────────


class ShareIn(BaseModel):
    grantee: str = Field(..., min_length=1, max_length=120)
    scope: str = Field("always", pattern=r"^(always|issue:[0-9a-fA-F-]{36})$")


@router.post("/candidates/{candidate_id}/shares")
def share(candidate_id: str, body: ShareIn, request: Request, db: SessionDep) -> dict:
    require_owner(request, candidate_id)
    row = db.get(Share, (candidate_id, body.grantee, body.scope)) or Share(
        candidate_id=candidate_id, grantee=body.grantee, scope=body.scope
    )
    row.revoked_at = None
    row.granted_at = utcnow()
    db.add(row)
    db.commit()
    return {"grantee": row.grantee, "scope": row.scope}


@router.delete("/candidates/{candidate_id}/shares/{grantee}")
def unshare(candidate_id: str, grantee: str, request: Request, db: SessionDep) -> dict:
    require_owner(request, candidate_id)
    rows = db.exec(select(Share).where(Share.candidate_id == candidate_id, Share.grantee == grantee)).all()
    for r in rows:
        r.revoked_at = utcnow()
        db.add(r)
    db.commit()
    return {"revoked": len(rows)}


@router.get("/candidates/{candidate_id}/access")
def access_log(candidate_id: str, request: Request, db: SessionDep) -> list[dict[str, Any]]:
    require_owner(request, candidate_id)
    rows = db.exec(
        select(Access).where(Access.candidate_id == candidate_id).order_by(desc(Access.at)).limit(200)
    ).all()
    return [
        {
            "issue_id": str(r.issue_id) if r.issue_id else None,
            "reader": r.reader,
            "role": r.role,
            "reason": r.reason,
            "at": composer.as_utc(r.at).isoformat(),
        }
        for r in rows
    ]


@router.delete("/candidates/{candidate_id}/reports")
def erase(candidate_id: str, request: Request, db: SessionDep) -> dict:
    """The student's "forget me" for this module (FR-24.29)."""
    require_owner(request, candidate_id)
    from .models import Schedule, Snapshot

    ids = [i.id for i in db.exec(select(Issue).where(Issue.candidate_id == candidate_id)).all()]
    for model, column in (
        (Snapshot, Snapshot.issue_id),
        (ReportPdf, ReportPdf.issue_id),
        (Commitment, Commitment.issue_id),
        (Feedback, Feedback.issue_id),
    ):
        for row in db.exec(select(model).where(column.in_(ids))).all() if ids else []:
            db.delete(row)
    for model, column in (
        (Issue, Issue.candidate_id),
        (Share, Share.candidate_id),
        (Access, Access.candidate_id),
        (Schedule, Schedule.candidate_id),
    ):
        for row in db.exec(select(model).where(column == candidate_id)).all():
            db.delete(row)
    db.commit()
    return {"erased_reports": len(ids)}


# ── the schedule's heartbeat, for a platform scheduler when one exists (A2) ─────────────────────


@router.post("/tick")
def tick(request: Request, db: SessionDep) -> dict:
    if not is_service(request):
        raise HTTPException(status_code=403, detail="Only the platform runs the schedule.")
    return composer.tick(db, get_reader(), notifier())
