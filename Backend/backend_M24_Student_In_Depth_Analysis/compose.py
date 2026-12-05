"""Compose and publish an issue (spec §6): collect -> analyse -> phrase -> render -> store, then notify.

An issue is keyed by (candidate, due_at), so composing the same due time twice returns the same issue, and a
restart mid-publish never notifies twice (Rovix's key is `m24:{issue_id}`). Once published, an issue's
document is frozen; what it was made from stays beside it in `m24_snapshot`.
"""

from __future__ import annotations

import hashlib
import json
import logging
import uuid
from collections.abc import Callable
from datetime import datetime, timedelta

from ai_core.timeutil import utcnow
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, desc, select

from . import analysis, config, phrasing, render_pdf, schedule
from .collect import Snapshot, collect
from .models import Commitment, Issue, ReportPdf, Schedule
from .models import Snapshot as SnapshotRow
from .schedule import as_utc
from .upstreams import Reader

log = logging.getLogger("uvicorn.error")
Notifier = Callable[[dict], bool]


def schedule_row(db: Session, candidate_id: str, now: datetime) -> Schedule:
    """A student's report schedule, made with the institution's default on first sight.

    The reports page and Today's card ask together, so two requests can both
    find no row and both insert one; the second lost on the primary key and
    answered 500 (Deployment_Analysis clearance, FINDINGS H7). The loser now
    reads the row the winner wrote.
    """
    row = db.get(Schedule, candidate_id)
    if row is not None:
        return row
    rule = schedule.default_rule(as_utc(now).date())
    db.add(
        Schedule(
            candidate_id=candidate_id,
            rule=rule.rule,
            dtstart=rule.dtstart,
            at=rule.at.strftime("%H:%M"),
            tz=rule.tz,
            monthly=True,
            source="institution",
        )
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()  # a concurrent first visit made it first
    row = db.get(Schedule, candidate_id)
    if row is None:  # pragma: no cover - the insert failed for another reason
        raise RuntimeError(f"could not create the report schedule for {candidate_id}")
    return row


def issues(
    db: Session, candidate_id: str, *, before: datetime | None = None, statuses=("published",)
) -> list[Issue]:
    q = select(Issue).where(Issue.candidate_id == candidate_id, Issue.status.in_(statuses))
    if before is not None:
        q = q.where(Issue.due_at < before)
    return list(db.exec(q.order_by(desc(Issue.due_at))).all())


def _joined_at(db: Session, row: Schedule, reader: Reader) -> datetime | None:
    if row.joined_at is None:
        profile = reader.get("M04", f"/v1/candidates/{row.candidate_id}/profile", row.candidate_id) or {}
        joined = as_utc(profile.get("onboarded_at")) if isinstance(profile, dict) else None
        if joined:
            row.joined_at = joined.replace(tzinfo=None)
            db.add(row)
            db.commit()
    return as_utc(row.joined_at) if row.joined_at else None


def _resolve_commitments(db: Session, last: Issue | None, snap: Snapshot) -> list[dict]:
    """What the student said they'd do last time, and whether this window shows it happened (§6.3.10)."""
    if last is None or not last.doc:
        return []
    chosen = db.exec(select(Commitment).where(Commitment.issue_id == last.id)).all()
    actions = {a["key"]: a for a in last.doc.get("actions", [])}
    out = []
    for c in chosen:
        action = actions.get(c.action_key, {})
        kind = action.get("kind")
        done = {
            "mock": bool(snap.m06_reports),
            "plan": float(((snap.m22_plan or {}).get("pace") or {}).get("done_hours") or 0) > 0,
            "drill": int((snap.m17_card or {}).get("drills_done") or 0)
            > int(((last.doc.get("facts") or {}).get("m17.drills_done") or {}).get("value") or 0),
            "aptitude": bool(snap.m10_analyses),
            "retest": any(
                snap.window.contains(as_utc(m.get("last_evidence_at")))
                for m in (snap.m04_mastery or {}).get("measured", [])
                if action.get("aims") and m.get("name") == action.get("aims")
            ),
        }.get(kind, False)
        c.outcome = "done" if done else "not_done"
        db.add(c)
        out.append(
            {"action_key": c.action_key, "title": action.get("title") or c.action_key, "outcome": c.outcome}
        )
    db.commit()
    return out


def compose(
    db: Session,
    reader: Reader,
    candidate_id: str,
    due: datetime,
    *,
    now: datetime | None = None,
    on_demand: bool = False,
) -> Issue | None:
    """The issue for `due`, composed once. None when its window would be shorter than a week."""
    now = as_utc(now or utcnow())
    due = as_utc(due)
    row = schedule_row(db, candidate_id, now)
    rule = schedule.rule_for(row)
    naive_due = due.replace(tzinfo=None)
    existing = db.exec(
        select(Issue).where(Issue.candidate_id == candidate_id, Issue.due_at == naive_due)
    ).first()
    if existing and existing.status in ("composed", "published"):
        return existing
    previous = issues(db, candidate_id, before=naive_due)
    window = schedule.window_for(
        due, as_utc(previous[0].due_at) if previous else None, _joined_at(db, row, reader)
    )
    if window is None:
        return None
    issue_no = len(previous) + 1
    issue = existing or Issue(
        candidate_id=candidate_id,
        due_at=naive_due,
        window_start=window.start.replace(tzinfo=None),
        window_end=window.end.replace(tzinfo=None),
        issue_no=issue_no,
        kind=schedule.kind_for(rule, issue_no),
        edition="full",
        on_demand=on_demand,
        analysis_version=config.ANALYSIS_VERSION,
    )
    issue.attempts += 1
    issue.status = "composing"
    db.add(issue)
    db.commit()
    db.refresh(issue)
    try:
        snap = collect(reader, candidate_id, window)
        commitments_last = _resolve_commitments(db, previous[0] if previous else None, snap)
        doc = analysis.analyse(
            snap,
            issue_no=issue_no,
            kind=issue.kind,
            previous=[p.doc for p in previous if p.doc][:3],
            commitments_last=commitments_last,
            now=due,
        )
        doc["issue_id"] = str(issue.id)
        doc["due_at"] = due.isoformat()
        doc["schedule"] = schedule.describe(rule)
        doc["facts"]["m17.drills_done"] = {
            "value": (snap.m17_card or {}).get("drills_done"),
            "unit": "drills",
            "evidence": [],
            "confidence": "shown",
        }
        phrasing.phrase(doc, seed=str(issue.id))
        pdf = render_pdf.render(doc)
        for source, route, payload in snap.records:
            body = json.dumps(payload, sort_keys=True, default=str) if payload is not None else None
            db.add(
                SnapshotRow(
                    issue_id=issue.id,
                    source=source,
                    route=route[:300],
                    status="ok" if payload is not None else "missing",
                    payload=payload,
                    payload_sha256=hashlib.sha256(body.encode()).hexdigest() if body else None,
                )
            )
        if pdf:
            old = db.get(ReportPdf, issue.id)
            if old:
                db.delete(old)
            db.add(ReportPdf(issue_id=issue.id, data=pdf))
        issue.doc = doc
        issue.edition = doc["edition"]
        issue.pages = render_pdf.page_count(doc) if pdf else 0
        issue.pdf_sha256 = hashlib.sha256(pdf).hexdigest() if pdf else None
        issue.status = "composed"
        issue.composed_at = utcnow()
        issue.last_error = None
    except Exception as exc:  # noqa: BLE001 - a failed issue is retried by the tick, never lost
        log.exception("M24: composing %s for %s failed", due, candidate_id)
        issue.status = "failed"
        issue.last_error = f"{type(exc).__name__}: {exc}"[:500]
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return issue


def publish(db: Session, issue: Issue, notify: Notifier, now: datetime | None = None) -> Issue:
    """Freeze the issue and tell the student (spec §6.6). Idempotent."""
    if issue.status == "composed":
        issue.status = "published"
        issue.published_at = (now or utcnow()).replace(tzinfo=None)
        db.add(issue)
        db.commit()
    if issue.status == "published" and issue.notified_at is None and issue.doc and issue.edition != "quiet":
        text = issue.doc.get("text") or {}
        sent = notify(
            {
                "subject": issue.candidate_id,
                "key": f"m24:{issue.id}",
                "title": text.get("notify_title", "Your report is ready"),
                "body": text.get("notify_body", "")[:400],
                "level": "info",
                "link": f"/reports/{issue.id}",
                "source": "m24",
            }
        )
        if sent:
            issue.notified_at = utcnow()
            db.add(issue)
            db.commit()
    db.refresh(issue)
    return issue


def compose_now(
    db: Session, reader: Reader, candidate_id: str, notify: Notifier, now: datetime | None = None
) -> Issue | None:
    """A report on demand (the student, or an admin): due now, covering since the last issue."""
    now = as_utc(now or utcnow()).replace(second=0, microsecond=0)
    issue = compose(db, reader, candidate_id, now, now=now, on_demand=True)
    if issue is not None and issue.status == "composed":
        issue = publish(db, issue, notify, now)
    return issue


def tick(db: Session, reader: Reader, notify: Notifier, now: datetime | None = None) -> dict:
    """One pass of the schedule (spec §6.1.4): compose what is due within the lead time, publish
    what is due."""
    now = as_utc(now or utcnow())
    lead = timedelta(hours=config.COMPOSE_LEAD_H)
    done = {"composed": 0, "published": 0, "failed": 0}
    for row in db.exec(select(Schedule)).all():
        rule = schedule.rule_for(row)
        dues = {d for d in (schedule.latest_due(rule, now), schedule.latest_due(rule, now + lead)) if d}
        for due in sorted(dues):
            existing = db.exec(
                select(Issue).where(
                    Issue.candidate_id == row.candidate_id, Issue.due_at == due.replace(tzinfo=None)
                )
            ).first()
            if existing is None or (existing.status == "failed" and existing.attempts < 3):
                issue = compose(db, reader, row.candidate_id, due, now=now)
                if issue is None:
                    continue
                done["failed" if issue.status == "failed" else "composed"] += 1
                existing = issue
            if (
                existing
                and due <= now
                and existing.status in ("composed", "published")
                and existing.notified_at is None
            ):
                publish(db, existing, notify, now)
                done["published"] += 1
    return done


def issue_view(issue: Issue) -> dict:
    doc = issue.doc or {}
    return {
        "id": str(issue.id),
        "candidate_id": issue.candidate_id,
        "issue_no": issue.issue_no,
        "kind": issue.kind,
        "edition": issue.edition,
        "status": issue.status,
        "pages": issue.pages,
        "due_at": as_utc(issue.due_at).isoformat(),
        "window": doc.get("window"),
        "headline": (doc.get("text") or {}).get("headline"),
        "on_demand": issue.on_demand,
        "published_at": as_utc(issue.published_at).isoformat() if issue.published_at else None,
    }


__all__ = ["compose", "compose_now", "issue_view", "issues", "publish", "schedule_row", "tick", "uuid"]
