"""Who may read a report (spec §2.9, decided by the user 2026-12-03), on Core's own rule
(`ai_core.guard.may_see`):

    the student          their own reports, always
    admin                every report (Core: "Operations. Sees everything, and every access is worth
                         logging"),
                         with a reason, and every open is logged where the student can see it
    placement officer    only a report the student shared with them (Core keeps the role aggregate by default)
    researcher, reviewer never an individual report

Every read by anyone but the owner writes an `m24_access` row (FR-24.27); the student's access log lists them.
"""

from __future__ import annotations

import uuid

from ai_core.guard import may_see, principal_from_headers
from ai_core.identity import Principal, Role
from ai_core.timeutil import utcnow
from fastapi import HTTPException, Request
from sqlmodel import Session, select

from .models import Access, Share


def principal(request: Request) -> Principal | None:
    return principal_from_headers(dict(request.headers))


def require_owner_or_admin(request: Request, candidate_id: str) -> Principal:
    """For routes that act for a student (schedule, compose, commitments): the student, or an admin."""
    p = principal(request)
    if p is not None and (p.role is Role.admin or (p.role is Role.student and p.is_self(candidate_id))):
        return p
    raise HTTPException(status_code=403, detail=may_see(p, candidate_id).reason)


def require_owner(request: Request, candidate_id: str) -> Principal:
    """For what only the student decides: sharing, their access log, their feedback."""
    p = principal(request)
    if p is not None and p.role is Role.student and p.is_self(candidate_id):
        return p
    raise HTTPException(status_code=403, detail="Only the student can do this.")


def shared_with(db: Session, candidate_id: str, grantee: str, issue_id: uuid.UUID | None) -> bool:
    scopes = {"always"} | ({f"issue:{issue_id}"} if issue_id else set())
    rows = db.exec(
        select(Share).where(
            Share.candidate_id == candidate_id, Share.grantee == grantee, Share.revoked_at.is_(None)
        )
    ).all()
    return any(r.scope in scopes for r in rows)


def require_reader(
    request: Request, db: Session, candidate_id: str, issue_id: uuid.UUID | None, reason: str | None
) -> Principal:
    """For reading reports. Logs every read by anyone but the owner, with its reason."""
    p = principal(request)
    if p is not None and p.role is Role.student and p.is_self(candidate_id):
        return p
    if p is not None and p.role is Role.admin:
        if not (reason or "").strip():
            raise HTTPException(
                status_code=422, detail="Say why you are opening this student's report: it is shown to them."
            )
        _log(db, candidate_id, issue_id, p, reason.strip())
        return p
    if (
        p is not None
        and p.role is Role.placement_officer
        and shared_with(db, candidate_id, p.subject, issue_id)
    ):
        _log(db, candidate_id, issue_id, p, (reason or "shared with me").strip())
        return p
    if p is not None and p.role is Role.placement_officer:
        raise HTTPException(status_code=403, detail="This student hasn't shared this report.")
    raise HTTPException(status_code=403, detail=may_see(p, candidate_id).reason)


def _log(db: Session, candidate_id: str, issue_id: uuid.UUID | None, p: Principal, reason: str) -> None:
    db.add(
        Access(
            candidate_id=candidate_id,
            issue_id=issue_id,
            reader=p.subject,
            role=p.role.value,
            reason=reason[:300],
            at=utcnow(),
        )
    )
    db.commit()


__all__ = ["principal", "require_owner", "require_owner_or_admin", "require_reader", "shared_with"]
