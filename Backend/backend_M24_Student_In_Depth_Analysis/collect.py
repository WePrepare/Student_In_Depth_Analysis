"""Read everything one report needs, once, into a snapshot (spec §6.2, FR-24.7).

The analysis never calls a module: it reads this snapshot, so a report can be explained later from exactly
what its sources said that day, and a test can feed it recorded responses.
"""

from __future__ import annotations

import json
import urllib.parse
from dataclasses import dataclass, field
from typing import Any

from .schedule import Window, as_utc
from .upstreams import Reader

#: The trend measures M17 keeps (its `card.CARD_MEASURES`); the report draws three of them.
M17_MEASURES = ("fillers_per_100w", "pace_wpm", "time_to_first_word_ms")
#: How many other roles get a readiness preview from M22, on top of the student's goals (spec §6.3.8).
ROLE_PREVIEWS = 4


@dataclass
class Snapshot:
    candidate_id: str
    window: Window
    #: source -> "ok" | "missing"
    sources: dict[str, str] = field(default_factory=dict)
    #: (source, route, payload) in the order read, for m24_snapshot
    records: list[tuple[str, str, Any]] = field(default_factory=list)
    m04_profile: dict | None = None
    m04_mastery: dict | None = None
    m04_trajectory: dict | None = None
    m04_bottlenecks: dict | None = None
    m04_retests: dict | None = None
    m06_sessions: list | None = None
    m06_reports: dict[str, dict] = field(default_factory=dict)
    m06_transcripts: dict[str, list] = field(default_factory=dict)
    m10_attempts: list | None = None
    m10_analyses: dict[str, dict] = field(default_factory=dict)
    m17_card: dict | None = None
    m17_profile: dict | None = None
    m17_prescriptions: dict | None = None
    m17_trends: dict[str, dict] = field(default_factory=dict)
    m20_progress: dict | None = None
    m22_context: dict | None = None
    m22_plan: dict | None = None
    m22_catalogue: dict | None = None
    m22_previews: dict[str, dict] = field(default_factory=dict)

    def mark(self, source: str, ok: bool) -> None:
        # A source is "ok" if any of its reads answered; one missing route does not hide the rest.
        if ok or source not in self.sources:
            self.sources[source] = "ok" if ok else "missing"


def _read(
    snap: Snapshot, reader: Reader, source: str, path: str, want: type | tuple, body: dict | None = None
):
    got = (
        reader.post(source, path, body, snap.candidate_id)
        if body is not None
        else reader.get(source, path, snap.candidate_id)
    )
    ok = isinstance(got, want)
    snap.mark(source, ok)
    route = f"{path} {json.dumps(body, sort_keys=True)}" if body is not None else path
    snap.records.append((source, route, got if ok else None))
    return got if ok else None


def collect(reader: Reader, candidate_id: str, window: Window) -> Snapshot:
    snap = Snapshot(candidate_id=candidate_id, window=window)
    cid = urllib.parse.quote(candidate_id)
    q = urllib.parse.quote

    # M04, the spine: what is known per concept, and over time.
    for leaf in ("profile", "mastery", "trajectory", "bottlenecks", "retests"):
        setattr(snap, f"m04_{leaf}", _read(snap, reader, "M04", f"/v1/candidates/{cid}/{leaf}", dict))

    # M06: the interviews in this window, each one's report and transcript.
    snap.m06_sessions = _read(snap, reader, "M06", f"/v1/interviews/by-candidate/{cid}?limit=120", list)
    for s in snap.m06_sessions or []:
        if s.get("status") not in ("ended", "aborted") or not window.contains(as_utc(s.get("ended_at"))):
            continue
        sid = str(s.get("id"))
        report = _read(snap, reader, "M06", f"/v1/interviews/{q(sid)}/report", dict)
        if report:
            snap.m06_reports[sid] = report
        transcript = _read(snap, reader, "M06", f"/v1/interviews/{q(sid)}/transcript", list)
        if transcript:
            snap.m06_transcripts[sid] = transcript

    # M10: aptitude attempts and each one's analysis.
    attempts = _read(snap, reader, "M10", f"/v1/oa/candidates/{cid}/attempts", (list, dict))
    snap.m10_attempts = attempts.get("attempts", []) if isinstance(attempts, dict) else attempts
    for a in snap.m10_attempts or []:
        aid = str(a.get("attempt_id"))
        if window.contains(as_utc(a.get("submitted_at") or a.get("ended_at") or a.get("created_at"))):
            analysis = _read(snap, reader, "M10", f"/v1/oa/attempts/{q(aid)}/analysis", dict)
            if analysis:
                snap.m10_analyses[aid] = analysis

    # M17: the communication card, habits, prescriptions, and three trends.
    for leaf in ("card", "profile", "prescriptions"):
        setattr(snap, f"m17_{leaf}", _read(snap, reader, "M17", f"/v1/coach/candidates/{cid}/{leaf}", dict))
    for measure in M17_MEASURES:
        trend = _read(snap, reader, "M17", f"/v1/coach/candidates/{cid}/trend?measure={measure}", dict)
        if trend:
            snap.m17_trends[measure] = trend

    # M20: vivas on the student's own courses.
    snap.m20_progress = _read(snap, reader, "M20", "/v1/vivas/progress", dict)

    # M22: the goal, its plan and pace, and how ready the student is for the goal and for other roles.
    snap.m22_context = _read(snap, reader, "M22", f"/v1/goals/context/{cid}", dict)
    goal_id = (snap.m22_context or {}).get("primary_goal_id")
    if goal_id:
        snap.m22_plan = _read(snap, reader, "M22", f"/v1/goals/{q(str(goal_id))}/plan", dict)
    snap.m22_catalogue = _read(snap, reader, "M22", "/v1/goals/catalogue", dict)
    # A goal's own role is asked about with the student's own stack and level, as its page is.
    own = {g.get("role_id"): g for g in (snap.m22_context or {}).get("goals", [])}
    for role_id in roles_to_preview(snap):
        body = {"role_id": role_id}
        for part in ("stack", "target_level"):
            if (own.get(role_id) or {}).get(part):
                body[part] = own[role_id][part]
        preview = _read(snap, reader, "M22", "/v1/goals/preview", dict, body=body)
        if preview:
            snap.m22_previews[role_id] = preview
    return snap


def roles_to_preview(snap: Snapshot) -> list[str]:
    """The goal roles, then the most-posted roles of the same category, then the most-posted overall:
    a shortlist from M22's own catalogue and its campus-posting counts, never a list kept here."""
    goals = [g.get("role_id") for g in (snap.m22_context or {}).get("goals", []) if g.get("role_id")]
    roles = (snap.m22_catalogue or {}).get("roles", [])
    by_id = {r["id"]: r for r in roles if r.get("id")}
    categories = {by_id[g].get("category") for g in goals if g in by_id}
    ranked = sorted(roles, key=lambda r: -(r.get("postings") or 0))
    same = [r["id"] for r in ranked if r.get("category") in categories and r["id"] not in goals]
    other = [r["id"] for r in ranked if r.get("category") not in categories and r["id"] not in goals]
    picks: list[str] = []
    for rid in same[:2] + other:
        if rid not in picks:
            picks.append(rid)
        if len(picks) == ROLE_PREVIEWS:
            break
    return goals + picks
