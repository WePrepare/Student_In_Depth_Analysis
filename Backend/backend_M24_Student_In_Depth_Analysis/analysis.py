"""The analysis: a snapshot in, a report document out (spec §6.3). Pure and deterministic.

It decides what matters; it does not re-derive what a module owns. Mastery states and their words are Core's
(`ai_core.mastery`), readiness and pace are M22's, habits are M17's. Every number it puts in the document is
a Fact with the evidence behind it (Rule 3); a thing nobody measured is "not measured", never 0 (Rule 2).
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from ai_core.mastery import STATE_LABEL, STATE_TEXTURE, MasteryState

from . import config
from .collect import Snapshot
from .schedule import as_utc

#: The eight attributes (spec §6.3.2). Four are sets of M04 concepts by domain; the others are read from the
#: module that owns them. Group presence waits on M14 (spec §17).
ATTRIBUTES: list[tuple[str, str, tuple[str, ...]]] = [
    ("technical", "Technical knowledge", ("cs_core", "system_design", "tooling", "ml")),
    ("problem_solving", "Problem solving", ("dsa",)),
    ("aptitude", "Aptitude", ("aptitude",)),
    ("communication", "Communication", ("communication",)),
    ("composure", "Composure under follow-up", ("behavioural",)),
    ("group_presence", "Group presence", ()),
    ("project_depth", "Project depth", ()),
    ("follow_through", "Follow-through", ()),
]
#: Core's states, strongest first: the order a bar is drawn in.
STATE_ORDER = [MasteryState.strong, MasteryState.adequate, MasteryState.weak, MasteryState.emerging]
SOLID = {MasteryState.strong.value, MasteryState.adequate.value}

#: Edition thresholds (spec §6.3.1).
FULL_SESSIONS, FULL_EVIDENCE = 3, 12
LIGHT_SESSIONS, LIGHT_EVIDENCE = 1, 3
#: A strength needs this many direct answers on the topic (spec §6.3.3).
STRENGTH_MIN_DIRECT = 3
#: A deadline this close, with the plan behind, is the reality (spec §6.3.7, rule 1).
DEADLINE_HORIZON_DAYS = 180


# ── facts and evidence ──────────────────────────────────────────────────────────────────────────


def evidence(module: str, kind: str, ref: str, link: str, at: Any = None, quote: str | None = None) -> dict:
    return {"module": module, "kind": kind, "id": ref, "link": link, "at": _iso(at), "quote": quote}


@dataclass
class Facts:
    items: dict[str, dict] = field(default_factory=dict)

    def add(
        self,
        key: str,
        value: Any,
        *,
        unit: str | None = None,
        ev: list[dict] | None = None,
        confidence: str = "shown",
    ) -> str:
        self.items[key] = {"value": value, "unit": unit, "evidence": ev or [], "confidence": confidence}
        return key

    def value(self, key: str) -> Any:
        return self.items.get(key, {}).get("value")


def _iso(value: Any) -> str | None:
    at = as_utc(value) if value is not None else None
    return at.isoformat() if at else None


def _ok(snap: Snapshot, source: str) -> bool:
    return snap.sources.get(source) == "ok"


# ── the document ────────────────────────────────────────────────────────────────────────────────


def analyse(
    snap: Snapshot,
    *,
    issue_no: int,
    kind: str,
    previous: list[dict] | None = None,
    commitments_last: list[dict] | None = None,
    excluded_sessions: int = 0,
    now: datetime | None = None,
) -> dict:
    """The whole report, minus its sentences (phrasing.py writes those from the facts)."""
    previous = previous or []
    last = previous[0] if previous else None
    facts = Facts()
    window = snap.window

    activity = _activity(snap, facts)
    edition = _edition(activity)
    attributes = _attributes(snap, facts, last, commitments_last or [])
    goal = _goal(snap)
    weights = _goal_weights(goal)
    strengths = _strengths(snap, facts, weights)
    breaks = _breaks(snap, facts, weights)
    drops = _drops(snap, facts)
    one_line = _one_line(snap)
    wins = _wins(snap, facts, last, commitments_last or [])
    roles = _roles(snap, facts, goal)
    reality = _reality(snap, facts, goal, breaks, previous, activity, now or window.end)
    actions = _actions(snap, facts, goal, reality, breaks)
    coming = _coming_up(snap, facts, goal, now or window.end)
    sounded = _sounded(snap, facts)

    if edition == "full" and not (strengths or breaks or drops or one_line):
        edition = (
            "light"  # nothing repeated often enough for page 2 to say; two honest pages, not three padded
        )

    doc = {
        "analysis_version": config.ANALYSIS_VERSION,
        "candidate_id": snap.candidate_id,
        "name": ((snap.m04_profile or {}).get("display_name") or "").strip() or None,
        "issue_no": issue_no,
        "kind": kind,
        "edition": edition,
        "first": not previous,
        "window": {
            "start": window.start.isoformat(),
            "end": window.end.isoformat(),
            "days": window.days,
            "weeks": round(window.weeks, 2),
            "catches_up": window.catches_up,
            "first_day": window.day_of(window.start).isoformat(),
            "last_day": window.day_of(window.end).isoformat(),
        },
        #: M22's own word for the plan against its deadline; None when there is no plan to measure.
        "pace_status": ((snap.m22_plan or {}).get("pace") or {}).get("status"),
        "goal": goal and {k: goal.get(k) for k in ("goal_id", "role_id", "role", "deadline", "target_level")},
        "activity": activity,
        "attributes": attributes,
        "strengths": strengths,
        "marked": _marked(snap),
        "breaks": breaks,
        "drops": drops,
        "one_line": one_line,
        "wins": wins,
        "reality": reality,
        "roles": roles,
        "actions": actions,
        "commitments_last": commitments_last or [],
        "coming_up": coming,
        "sounded": sounded,
        "excluded_sessions": excluded_sessions,
        "sources": dict(snap.sources),
        "not_measured": [a["name"] for a in attributes if a["not_measured"]],
        "solid_concepts": sorted(
            m["concept_id"] for m in (snap.m04_mastery or {}).get("measured", []) if m.get("state") in SOLID
        ),
        "facts": facts.items,
    }
    if kind == "monthly":
        doc["monthly"] = _monthly(snap, facts, doc, previous)
    return doc


# ── activity and edition (§6.3.1) ───────────────────────────────────────────────────────────────


def _activity(snap: Snapshot, facts: Facts) -> dict:
    window = snap.window
    sessions = [
        s
        for s in (snap.m06_sessions or [])
        if s.get("status") == "ended" and window.contains(as_utc(s.get("ended_at")))
    ]
    minutes = sum(
        float((snap.m06_reports.get(str(s["id"])) or {}).get("minutes_used") or 0) for s in sessions
    )
    days = {window.day_of(s["ended_at"]) for s in sessions}
    ev_sessions = [
        evidence("M06", "session", str(s["id"]), f"/mock/{s['id']}/report", s.get("ended_at"))
        for s in sessions
    ]

    turns = sum(
        1 for t in (x for tr in snap.m06_transcripts.values() for x in tr) if t.get("role") == "candidate"
    )
    points = 0
    for series in (snap.m04_trajectory or {}).get("series", []):
        points += sum(1 for p in series.get("points", []) if window.contains(as_utc(p.get("observed_at"))))
    aptitude = len(snap.m10_analyses)
    vivas = 0  # M20's progress counts are all-time; a windowed count waits on a dated list route
    new_concepts = _new_concepts(snap)

    total_sessions = len(sessions) + aptitude + vivas
    facts.add("activity.sessions", total_sessions, unit="sessions", ev=ev_sessions)
    facts.add("activity.interviews", len(sessions), unit="interviews", ev=ev_sessions)
    facts.add("activity.minutes", round(minutes), unit="minutes", ev=ev_sessions)
    facts.add("activity.days", len(days), unit="days", ev=ev_sessions)
    facts.add("activity.window_days", window.days, unit="days")
    facts.add("activity.answers", turns, unit="answers", ev=ev_sessions)
    facts.add("activity.evidence", points + turns, unit="pieces of evidence", ev=ev_sessions)
    facts.add(
        "activity.new_concepts",
        len(new_concepts),
        unit="concepts",
        ev=[
            evidence("M04", "concept", c["concept_id"], "/skills", c.get("last_evidence_at"))
            for c in new_concepts
        ],
    )
    facts.add(
        "activity.per_week", round(total_sessions / window.weeks, 1), unit="sessions a week", ev=ev_sessions
    )
    return {
        "sessions": total_sessions,
        "interviews": len(sessions),
        "aptitude": aptitude,
        "minutes": round(minutes),
        "days": len(days),
        "answers": turns,
        "evidence": points + turns,
        "new_concepts": [c["name"] for c in new_concepts],
        "dates": sorted(d.isoformat() for d in days),
        "strip": _strip(window, days),
        "per_week": round(total_sessions / window.weeks, 2),
    }


def _strip(window, days: set) -> list[str]:  # noqa: ANN001
    """The days the day-by-day strip draws, at most 21. The report's own day is drawn only when the student
    practised on it: most reports are written before that day has begun."""
    last = window.day_of(window.end)
    if last not in days:
        last -= timedelta(days=1)
    first = max(window.day_of(window.start), last - timedelta(days=20))
    return [(first + timedelta(days=i)).isoformat() for i in range((last - first).days + 1)]


def _new_concepts(snap: Snapshot) -> list[dict]:
    """Concepts whose first-ever observation falls in this window (M04's trajectory starts there)."""
    window = snap.window
    firsts = {}
    for series in (snap.m04_trajectory or {}).get("series", []):
        stamps = [as_utc(p.get("observed_at")) for p in series.get("points", []) if p.get("observed_at")]
        if stamps and window.contains(min(stamps)):
            firsts[series.get("concept_id")] = series
    measured = {m["concept_id"]: m for m in (snap.m04_mastery or {}).get("measured", [])}
    return [measured.get(cid, {"concept_id": cid, "name": s.get("name", cid)}) for cid, s in firsts.items()]


def _edition(activity: dict) -> str:
    if activity["sessions"] >= FULL_SESSIONS or activity["evidence"] >= FULL_EVIDENCE:
        return "full"
    if activity["sessions"] >= LIGHT_SESSIONS or activity["evidence"] >= LIGHT_EVIDENCE:
        return "light"
    return "quiet"


# ── attributes (§6.3.2) ─────────────────────────────────────────────────────────────────────────


def _attributes(snap: Snapshot, facts: Facts, last: dict | None, commitments_last: list[dict]) -> list[dict]:
    measured = (snap.m04_mastery or {}).get("measured", []) if _ok(snap, "M04") else []
    before = {a["id"]: a for a in (last or {}).get("attributes", [])}
    out = []
    for aid, name, domains in ATTRIBUTES:
        if domains:
            concepts = [m for m in measured if m.get("domain") in domains and m.get("state") != "not_tested"]
            view = _state_bar(aid, name, concepts)
            if aid == "composure":
                view = _with_followups(snap, view)
            if aid == "aptitude" and snap.m10_analyses:
                n = len(snap.m10_analyses)
                view["note"] = f"{n} aptitude test{'s' if n != 1 else ''} since the last report"
                facts.add("attribute.aptitude.tests", n, unit="aptitude tests")
        elif aid == "project_depth":
            view = _projects(snap, aid, name)
        elif aid == "follow_through":
            view = _follow_through(snap, aid, name, commitments_last)
        else:
            view = _not_measured(aid, name, "reports do not read group discussions yet")
        prev = before.get(aid)
        if prev and not prev.get("not_measured") and not view["not_measured"]:
            view["delta_solid"] = view["solid"] - prev.get("solid", 0)
        facts.add(
            f"attribute.{aid}.solid", view["solid"], unit="solid or strong", ev=view.get("evidence", [])
        )
        for k, v in (view.get("counts") or {}).items():  # every number a note shows is a fact (Rule 3)
            facts.add(f"attribute.{aid}.{k}", v, ev=view.get("evidence", []))
        out.append(view)
    return out


def _not_measured(aid: str, name: str, why: str) -> dict:
    return {
        "id": aid,
        "name": name,
        "not_measured": True,
        "segments": [],
        "measured": 0,
        "solid": 0,
        "note": f"not measured: {why}",
        "delta_solid": None,
        "evidence": [],
    }


def _state_bar(aid: str, name: str, concepts: list[dict]) -> dict:
    if not concepts:
        return _not_measured(aid, name, "nothing marked yet")
    counts = Counter(c.get("state") for c in concepts)
    segments = [
        {"label": STATE_LABEL[s], "state": s.value, "n": counts[s.value], "texture": STATE_TEXTURE[s]}
        for s in STATE_ORDER
        if counts[s.value]
    ]
    solid = sum(counts[s] for s in SOLID)
    return {
        "id": aid,
        "name": name,
        "not_measured": False,
        "segments": segments,
        "measured": len(concepts),
        "solid": solid,
        "delta_solid": None,
        "counts": {"marked": len(concepts)},
        "note": f"{len(concepts)} topic{'s' if len(concepts) != 1 else ''} marked",
        "evidence": [
            evidence("M04", "concept", c["concept_id"], "/skills", c.get("last_evidence_at"))
            for c in concepts[:6]
        ],
    }


def _questions(snap: Snapshot) -> list[tuple[str, dict]]:
    return [(sid, q) for sid, rep in snap.m06_reports.items() for q in rep.get("questions", [])]


def _with_followups(snap: Snapshot, view: dict) -> dict:
    """Composure: the behavioural topics, plus how answers held when an interviewer followed up (M06)."""
    probed = [(sid, q) for sid, q in _questions(snap) if (q.get("depth_reached") or 0) >= 1]
    if not probed:
        return view
    held = [x for x in probed if x[1].get("break_depth") is None]
    broke = len(probed) - len(held)
    segs = [s for s in view["segments"]] if not view["not_measured"] else []
    if held:
        segs.append(
            {"label": "held under follow-up", "state": "held", "n": len(held), "texture": "solid-green"}
        )
    if broke:
        segs.append(
            {"label": "broke under follow-up", "state": "broke", "n": broke, "texture": "solid-amber"}
        )
    view.update(
        not_measured=False,
        segments=segs,
        measured=view["measured"] + len(probed),
        solid=view["solid"] + len(held),
        note=f"held {len(held)} of {len(probed)} questions that were followed up",
    )
    view["counts"] = {**(view.get("counts") or {}), "held": len(held), "followed_up": len(probed)}
    view["evidence"] = view.get("evidence", []) + [
        evidence("M06", "session", sid, f"/mock/{sid}/report") for sid, _ in probed[:4]
    ]
    return view


def _projects(snap: Snapshot, aid: str, name: str) -> dict:
    projects = (snap.m22_plan or {}).get("projects") or {}
    shown, missing = projects.get("shown") or [], projects.get("missing") or []
    if projects.get("state") not in (None, "ok") or not (shown or missing):
        return _not_measured(aid, name, "none of your repositories has been read for your goal")
    segs = []
    if shown:
        segs.append({"label": "shown", "state": "shown", "n": len(shown), "texture": "solid-green"})
    if missing:
        segs.append({"label": "not yet shown", "state": "missing", "n": len(missing), "texture": "dashed"})
    return {
        "id": aid,
        "name": name,
        "not_measured": False,
        "segments": segs,
        "measured": len(shown) + len(missing),
        "solid": len(shown),
        "delta_solid": None,
        "counts": {"shown": len(shown), "areas": len(shown) + len(missing)},
        "note": f"{len(shown)} of {len(shown) + len(missing)} project areas your goal needs are shown",
        "evidence": [
            evidence(
                "M22",
                "goal",
                str((snap.m22_plan or {}).get("goal_id")),
                f"/goals/{(snap.m22_plan or {}).get('goal_id')}",
            )
        ],
    }


def _follow_through(snap: Snapshot, aid: str, name: str, commitments_last: list[dict]) -> dict:
    kept = sum(1 for c in commitments_last if c.get("outcome") == "done")
    missed = sum(1 for c in commitments_last if c.get("outcome") == "not_done")
    adherence = (snap.m17_prescriptions or {}).get("adherence") or {}
    kept += int(adherence.get("done") or 0)
    missed += int(adherence.get("skipped") or 0)
    pace = (snap.m22_plan or {}).get("pace") or {}
    if not kept and not missed and not pace:
        return _not_measured(aid, name, "no plan or commitment yet")
    segs = []
    if kept:
        segs.append({"label": "kept", "state": "kept", "n": kept, "texture": "solid-green"})
    if missed:
        segs.append({"label": "not kept", "state": "missed", "n": missed, "texture": "solid-amber"})
    note = f"kept {kept} of {kept + missed} commitments" if kept + missed else ""
    if pace:
        measured, planned = pace.get("measured_hours_per_week"), pace.get("planned_hours_per_week")
        if measured is not None and planned:
            note = (note + " · " if note else "") + f"{measured:g} of {planned:g} planned hours a week"
    counts = {"kept": kept, "commitments": kept + missed}
    if pace:
        counts.update(
            measured_hours=pace.get("measured_hours_per_week"),
            planned_hours=pace.get("planned_hours_per_week"),
        )
    return {
        "id": aid,
        "name": name,
        "not_measured": not segs and not pace,
        "segments": segs,
        "counts": counts,
        "measured": kept + missed,
        "solid": kept,
        "delta_solid": None,
        "note": note,
        "pace_share": (pace.get("measured_hours_per_week") or 0) / pace["planned_hours_per_week"]
        if pace.get("planned_hours_per_week")
        else None,
        "evidence": [
            evidence(
                "M22",
                "goal",
                str((snap.m22_plan or {}).get("goal_id")),
                f"/goals/{(snap.m22_plan or {}).get('goal_id')}",
            )
        ],
    }


# ── the goal ────────────────────────────────────────────────────────────────────────────────────


def _goal(snap: Snapshot) -> dict | None:
    ctx = snap.m22_context or {}
    goals = ctx.get("goals") or []
    primary = next(
        (g for g in goals if g.get("goal_id") == ctx.get("primary_goal_id")), goals[0] if goals else None
    )
    if primary:
        return primary
    role = ((snap.m04_profile or {}).get("target_role") or "").strip()
    return {"role": role, "role_id": None, "goal_id": None, "competencies": []} if role else None


def _goal_weights(goal: dict | None) -> dict[str, float]:
    return {
        c["concept_id"]: float(c.get("weight") or 0)
        for c in (goal or {}).get("competencies", [])
        if c.get("concept_id")
    }


# ── strengths, break points, where it drops (§6.3.3–6.3.5) ─────────────────────────────────────


def _trend_of(snap: Snapshot, concept_id: str) -> list[float]:
    for series in (snap.m04_trajectory or {}).get("series", []):
        if series.get("concept_id") == concept_id:
            return [float(p.get("theta") or 0) for p in series.get("points", [])]
    return []


def _quote_for(snap: Snapshot, concept_id: str) -> dict | None:
    """The student's own words on a concept, from this window's transcripts (newest session first)."""
    for sid, turns in sorted(snap.m06_transcripts.items(), reverse=True):
        for t in turns:
            if (
                t.get("role") == "candidate"
                and t.get("concept_id") == concept_id
                and len((t.get("text") or "").split()) >= 6
            ):
                return evidence(
                    "M06", "turn", t.get("turn_id") or sid, f"/mock/{sid}/report", quote=_clip(t["text"], 150)
                )
    return None


def _words(name: str) -> set[str]:
    return {w.rstrip("s") for w in name.lower().replace("-", " ").split() if len(w) > 3}


def _same_topic(a: str, b: str) -> bool:
    return bool(_words(a) & _words(b))


def _break_quote(snap: Snapshot, concept_id: str) -> dict | None:
    """The student's words at the depth where a question on this concept broke (M06's break_depth)."""
    broke_at = {}
    for rep in snap.m06_reports.values():
        for q in rep.get("questions", []):
            if q.get("break_depth") is not None:
                broke_at[" ".join((q.get("question") or "").split())] = q["break_depth"]
    for sid, turns in sorted(snap.m06_transcripts.items(), reverse=True):
        for t in turns:
            depth = broke_at.get(" ".join((t.get("question_text") or "").split()))
            if (
                t.get("role") == "candidate"
                and t.get("concept_id") == concept_id
                and depth is not None
                and t.get("probe_depth") == depth
                and (t.get("text") or "").strip()
            ):
                return evidence(
                    "M06", "turn", t.get("turn_id") or sid, f"/mock/{sid}/report", quote=_clip(t["text"], 150)
                )
    return None


def _clip(text: str, n: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1].rsplit(" ", 1)[0] + "…"


def _strengths(snap: Snapshot, facts: Facts, weights: dict[str, float]) -> list[dict]:
    out = []
    for m in (snap.m04_mastery or {}).get("measured", []):
        if m.get("state") not in SOLID or int(m.get("n_direct") or 0) < STRENGTH_MIN_DIRECT or m.get("stale"):
            continue
        thetas = _trend_of(snap, m["concept_id"])
        if len(thetas) >= 3 and thetas[-1] < thetas[-3]:
            continue  # declining: not a strength this fortnight
        quote = _quote_for(snap, m["concept_id"])
        ev = [evidence("M04", "concept", m["concept_id"], "/skills", m.get("last_evidence_at"))] + (
            [quote] if quote else []
        )
        key = facts.add(f"strength.{m['concept_id']}", int(m["n_direct"]), unit="answers", ev=ev)
        out.append(
            {
                "concept_id": m["concept_id"],
                "name": m["name"],
                "label": m.get("label"),
                "observations": int(m["n_direct"]),
                "trend": "rising" if len(thetas) >= 2 and thetas[-1] > thetas[0] else "steady",
                "weight": weights.get(m["concept_id"], 0.0),
                "quote": quote,
                "fact": key,
            }
        )
    out.sort(key=lambda s: (-s["weight"], -s["observations"], s["name"]))
    return out[:3]


def _breaks(snap: Snapshot, facts: Facts, weights: dict[str, float]) -> list[dict]:
    window = snap.window
    blocks = {
        b.get("concept_id"): int(b.get("blocks") or 0)
        for b in (snap.m04_bottlenecks or {}).get("bottlenecks", [])
    }
    candidates: dict[str, dict] = {}
    for m in (snap.m04_mastery or {}).get("measured", []):
        if m.get("state") == MasteryState.weak.value or m["concept_id"] in blocks:
            recent = window.contains(as_utc(m.get("last_evidence_at")))
            candidates[m["concept_id"]] = {
                "concept_id": m["concept_id"],
                "name": m["name"],
                "label": m.get("label"),
                "recency": 1.0 if recent else 0.5,
                "at": m.get("last_evidence_at"),
            }
    # M06's own words for what didn't hold, this window: the summary's gaps and repeated misconceptions.
    outcomes = _topic_outcomes(snap)
    for sid, rep in snap.m06_reports.items():
        summary = rep.get("summary") or {}
        for topic in (summary.get("gaps") or []) + (summary.get("repeated_misconceptions") or []):
            raw = topic if isinstance(topic, str) else (topic.get("topic") or topic.get("name") or "")
            # M06 writes a gap as "topic: what happened", e.g. "Computer vision: answered a different one"
            name, _, detail = raw.partition(":")
            name = name.strip()
            if outcomes.get(name.lower(), {}).get("last") == "held":
                continue  # it broke, then held in a later interview: a comeback, counted as a win
            if name and not any(_same_topic(c["name"], name) for c in candidates.values()):
                candidates[f"topic:{name}"] = {
                    "concept_id": None,
                    "name": name[:1].upper() + name[1:],
                    "detail": detail.strip() or None,
                    "label": None,
                    "recency": 1.0,
                    "at": rep.get("ended_at"),
                    "session": sid,
                }
    out = []
    for key, c in candidates.items():
        cid = c["concept_id"]
        score = (weights.get(cid, 0.02) if cid else 0.02) * (1 + blocks.get(cid, 0)) * c["recency"]
        ev = (
            [evidence("M04", "concept", cid, "/skills", c.get("at"))]
            if cid
            else [evidence("M06", "session", c["session"], f"/mock/{c['session']}/report", c.get("at"))]
        )
        quote = _break_quote(snap, cid) if cid else None
        fkey = facts.add(
            f"break.{key}", blocks.get(cid, 0), unit="topics it blocks", ev=ev + ([quote] if quote else [])
        )
        out.append(
            {
                **c,
                "blocks": blocks.get(cid, 0),
                "weight": weights.get(cid, 0.0),
                "score": score,
                "quote": quote,
                "fact": fkey,
            }
        )
    out.sort(key=lambda b: (-b["score"], b["name"]))
    return out[:3]


def _drops(snap: Snapshot, facts: Facts) -> list[dict]:
    """Where answers drop (spec §6.3.5). The one axis the shipped data supports today: how far an answer held
    as the interviewer followed up (M06's depth_reached / break_depth). Others join as their data ships."""
    qs = [q for _, q in _questions(snap) if q.get("depth_reached") is not None]
    if len(qs) < 5 or not any(q.get("break_depth") is not None for q in qs):
        return []
    buckets = []
    for depth, label in (
        (0, "first answer"),
        (1, "1st follow-up"),
        (2, "2nd follow-up"),
        (3, "3rd or deeper"),
    ):
        reached = [q for q in qs if (q.get("depth_reached") or 0) >= depth]
        if not reached:
            continue
        broke = [q for q in reached if q.get("break_depth") is not None and q["break_depth"] <= depth]
        if len(reached) >= 3:  # a bucket of one or two answers says nothing
            buckets.append(
                {
                    "label": label,
                    "rate": round(100 * (len(reached) - len(broke)) / len(reached)),
                    "n": len(reached),
                }
            )
    if len(buckets) < 2:
        return []
    falls = [(buckets[i - 1]["rate"] - buckets[i]["rate"], buckets[i]) for i in range(1, len(buckets))]
    biggest, cliff = max(falls, key=lambda f: f[0])
    if biggest < 20:
        return []
    key = facts.add("drop.followups", cliff["rate"], unit="% held", ev=[])
    return [
        {
            "axis": "followups",
            "title": "How far your answers held as the interviewer followed up",
            "buckets": buckets,
            "cliff": cliff["label"],
            "fact": key,
        }
    ]


def _one_line(snap: Snapshot) -> dict | None:
    """The line that cost the most (M19's signature element, per window): the student's answer at the depth
    where a question broke, newest first."""
    for sid, rep in sorted(snap.m06_reports.items(), key=lambda x: str(x[1].get("ended_at")), reverse=True):
        for q in rep.get("questions", []):
            depth = q.get("break_depth")
            if depth is None:
                continue
            for ex in q.get("exchanges", []):
                if (
                    ex.get("role") == "candidate"
                    and str(ex.get("depth")) == str(depth)
                    and (ex.get("text") or "").strip()
                ):
                    return {
                        **evidence(
                            "M06",
                            "turn",
                            ex.get("turn_id") or sid,
                            f"/mock/{sid}/report",
                            rep.get("ended_at"),
                            quote=_clip(ex["text"], 140),
                        ),
                        "question": _clip(q.get("question") or "", 110),
                    }
    return None


def _topic_outcomes(snap: Snapshot) -> dict[str, dict]:
    """Per M06 topic in this window: its latest outcome ("held" or "broke") and when it last broke."""
    out: dict[str, dict] = {}
    for _sid, rep in sorted(snap.m06_reports.items(), key=lambda x: str(x[1].get("ended_at"))):
        summary = rep.get("summary") or {}
        for topic in (summary.get("gaps") or []) + (summary.get("repeated_misconceptions") or []):
            raw = topic if isinstance(topic, str) else (topic.get("topic") or topic.get("name") or "")
            name = raw.partition(":")[0].strip().lower()
            if name:
                out[name] = {"last": "broke", "broke_at": rep.get("ended_at")}
        for topic in summary.get("held") or []:
            name = (topic if isinstance(topic, str) else (topic.get("topic") or "")).strip().lower()
            if name:
                out[name] = {**out.get(name, {}), "last": "held"}
    return out


def _marked(snap: Snapshot) -> list[dict]:
    """Every topic the skill graph has marked, newest first: page 2's reference table, Core's words."""
    rows = [m for m in (snap.m04_mastery or {}).get("measured", []) if m.get("state") != "not_tested"]
    rows.sort(key=lambda m: str(m.get("last_evidence_at") or ""), reverse=True)
    out = []
    for m in rows[:12]:
        try:
            texture = STATE_TEXTURE[MasteryState(m["state"])]
        except ValueError:
            texture = "dotted"
        out.append(
            {
                "concept_id": m["concept_id"],
                "name": m["name"],
                "label": m.get("label"),
                "state": m.get("state"),
                "texture": texture,
                "answers": int(m.get("n_direct") or 0),
                "last": m.get("last_evidence_at"),
                "domain": m.get("domain"),
            }
        )
    return out


# ── wins (§6.3.6) ───────────────────────────────────────────────────────────────────────────────


def _wins(snap: Snapshot, facts: Facts, last: dict | None, commitments_last: list[dict]) -> list[dict]:
    wins: list[dict] = []
    # 1. Topics that became solid or strong since the last issue.
    solid_now = [m for m in (snap.m04_mastery or {}).get("measured", []) if m.get("state") in SOLID]
    last_solid = set((last or {}).get("solid_concepts", []))
    for m in solid_now:
        if (
            last is not None
            and m["concept_id"] not in last_solid
            and snap.window.contains(as_utc(m.get("last_evidence_at")))
        ):
            key = facts.add(
                f"win.solid.{m['concept_id']}",
                m.get("label"),
                ev=[evidence("M04", "concept", m["concept_id"], "/skills", m.get("last_evidence_at"))],
            )
            wins.append(
                {
                    "kind": "solid",
                    "text": f"{m['name']}: now {m.get('label')}",
                    "short": f"{m['name']} is {m.get('label')} now",
                    "fact": key,
                }
            )
    # 2. What held in an interview this window, in M06's words. The latest interview decides: a topic that
    #    held and then broke is a break point, not a win; one that broke and then held is a comeback.
    outcomes = _topic_outcomes(snap)
    for sid, rep in sorted(snap.m06_reports.items(), key=lambda x: str(x[1].get("ended_at"))):
        for topic in (rep.get("summary") or {}).get("held") or []:
            name = topic if isinstance(topic, str) else (topic.get("topic") or "")
            seen = outcomes.get(name.lower(), {})
            if name and seen.get("last") == "held" and seen.get("broke_at"):
                key = facts.add(
                    f"win.comeback.{name}",
                    name,
                    ev=[evidence("M06", "session", sid, f"/mock/{sid}/report", rep.get("ended_at"))],
                )
                wins.append(
                    {
                        "kind": "comeback",
                        "text": f"Came back on {name}: it broke earlier in the window, then held",
                        "short": f"You came back on {name}",
                        "fact": key,
                    }
                )
                continue
            if name and seen.get("last") == "held":
                key = facts.add(
                    f"win.held.{sid}.{name}",
                    name,
                    ev=[evidence("M06", "session", sid, f"/mock/{sid}/report", rep.get("ended_at"))],
                )
                wins.append(
                    {
                        "kind": "held",
                        "text": f"Held your answer on {name} when it was probed",
                        "short": f"You held up on {name}",
                        "fact": key,
                    }
                )
    # 3. A commitment kept.
    for c in commitments_last:
        if c.get("outcome") == "done":
            key = facts.add(f"win.kept.{c['action_key']}", c.get("title"), ev=[])
            wins.append(
                {
                    "kind": "kept",
                    "text": f"Did what you said you would: {c.get('title')}",
                    "short": "You did what you said you would",
                    "fact": key,
                }
            )
    # 4. A first of its kind: the first interview, the first aptitude section, the first drill.
    if snap.m06_sessions and not any(
        as_utc(s.get("ended_at")) and as_utc(s["ended_at"]) < snap.window.start
        for s in snap.m06_sessions
        if s.get("status") == "ended"
    ):
        n = facts.value("activity.interviews") or 0
        if n:
            key = facts.add(
                "win.first_interviews",
                n,
                unit="interviews",
                ev=facts.items["activity.interviews"]["evidence"],
            )
            wins.append(
                {
                    "kind": "first",
                    "text": f"Your first {n} mock interview{'s' if n != 1 else ''}",
                    "short": f"Your first {n} mock interview{'s' if n != 1 else ''}",
                    "fact": key,
                }
            )
    # Earned wins only, each once, at most three; effort is said honestly when there is nothing else.
    seen, out = set(), []
    for w in wins:
        if w["text"] not in seen:
            seen.add(w["text"])
            out.append(w)
    # The strongest first: a comeback, a topic newly solid, a commitment kept, then what held, then firsts.
    rank = {"comeback": 0, "solid": 1, "kept": 2, "held": 3, "first": 4}
    out.sort(key=lambda w: rank.get(w["kind"], 9))
    return out[:3]


# ── the one reality (§6.3.7) ────────────────────────────────────────────────────────────────────


def _reality(
    snap: Snapshot,
    facts: Facts,
    goal: dict | None,
    breaks: list[dict],
    previous: list[dict],
    activity: dict,
    now: datetime,
) -> dict | None:
    pace = (snap.m22_plan or {}).get("pace") or {}
    goal_id = (goal or {}).get("goal_id")
    goal_link = f"/goals/{goal_id}" if goal_id else "/goals"
    ev_goal = [evidence("M22", "goal", str(goal_id), goal_link)] if goal_id else []

    # 1. The deadline, with the plan behind it.
    deadline = as_utc(pace.get("deadline") or (goal or {}).get("deadline"))
    if (
        deadline
        and pace.get("status") == "behind"
        and (pace.get("weeks_late") or 0) >= 1
        and timedelta(0) < deadline - as_utc(now) <= timedelta(days=DEADLINE_HORIZON_DAYS)
    ):
        keys = [
            facts.add("reality.deadline", deadline.date().isoformat(), ev=ev_goal),
            facts.add("reality.projected_finish", pace.get("projected_finish"), ev=ev_goal),
            facts.add(
                "reality.measured_hours", pace.get("measured_hours_per_week"), unit="hours a week", ev=ev_goal
            ),
            facts.add(
                "reality.planned_hours", pace.get("planned_hours_per_week"), unit="hours a week", ev=ev_goal
            ),
            facts.add(
                "reality.needed_hours", pace.get("needed_hours_per_week"), unit="hours a week", ev=ev_goal
            ),
            facts.add("reality.weeks_late", pace.get("weeks_late"), unit="weeks", ev=ev_goal),
            facts.add("reality.days_left", (deadline - as_utc(now)).days, unit="days", ev=ev_goal),
        ]
        return {"kind": "deadline_gap", "facts": keys, "role": (goal or {}).get("role")}

    # 2. The resume says more than any interview has shown.
    claimed = ((goal or {}).get("readiness_detail") or {}).get("claimed")
    preview = snap.m22_previews.get((goal or {}).get("role_id") or "")
    if preview:
        claimed = (preview.get("readiness") or {}).get("claimed")
    if claimed is not None and claimed >= 30:
        return {
            "kind": "claimed_not_shown",
            "facts": [facts.add("reality.claimed", round(claimed), unit="%", ev=ev_goal)],
            "role": (goal or {}).get("role"),
        }

    # 3. Avoidance: prescriptions skipped again and again.
    skipped = int(((snap.m17_prescriptions or {}).get("adherence") or {}).get("skipped") or 0)
    told = ((previous[0].get("facts") or {}).get("m17.skipped") or {}).get("value") if previous else None
    skipped -= int(told or 0)  # since the last report: the coach's count only ever grows
    if skipped >= 3:
        return {
            "kind": "avoidance",
            "facts": [
                facts.add(
                    "reality.skipped",
                    skipped,
                    unit="drills skipped",
                    ev=[evidence("M17", "drill", "prescriptions", "/coach")],
                )
            ],
        }

    # 4. Regression: a topic that held now needs work, its estimate falling.
    for b in breaks:
        thetas = _trend_of(snap, b["concept_id"]) if b.get("concept_id") else []
        if len(thetas) >= 2 and thetas[-1] <= thetas[-2] - 0.5:
            return {
                "kind": "regression",
                "concept": b["name"],
                "facts": [facts.add("reality.regression", b["name"], ev=facts.items[b["fact"]]["evidence"])],
            }

    # 5. Plateau: the same break point in this issue and the two before it.
    names = {b["name"] for b in breaks}
    for name in names:
        if len(previous) >= 2 and all(name in {x["name"] for x in p.get("breaks", [])} for p in previous[:2]):
            return {
                "kind": "plateau",
                "concept": name,
                "facts": [facts.add("reality.plateau", name, unit="issues", ev=[])],
            }

    # 6. Inactivity against the student's own recent pace (never against anyone else).
    recent = [p.get("activity", {}).get("per_week") for p in previous[:2] if p.get("activity")]
    if recent and sum(recent) / len(recent) >= 1 and activity["per_week"] < 0.4 * (sum(recent) / len(recent)):
        return {
            "kind": "inactivity",
            "facts": [
                facts.add("reality.per_week_now", activity["per_week"], unit="sessions a week"),
                facts.add(
                    "reality.per_week_before", round(sum(recent) / len(recent), 1), unit="sessions a week"
                ),
            ],
        }

    # A plan that has not started at all, even with no near deadline, is still the truth worth saying.
    if (
        pace
        and (pace.get("done_hours") or 0) == 0
        and (pace.get("measured_hours_per_week") or 0) == 0
        and goal_id
    ):
        return {
            "kind": "not_started",
            "role": (goal or {}).get("role"),
            "facts": [
                facts.add(
                    "reality.planned_hours",
                    pace.get("planned_hours_per_week"),
                    unit="hours a week",
                    ev=ev_goal,
                ),
                facts.add("reality.remaining_hours", pace.get("remaining_hours"), unit="hours", ev=ev_goal),
            ],
        }
    return None


# ── roles (§6.3.8) ──────────────────────────────────────────────────────────────────────────────


def _roles(snap: Snapshot, facts: Facts, goal: dict | None) -> list[dict]:
    catalogue = {r["id"]: r for r in (snap.m22_catalogue or {}).get("roles", []) if r.get("id")}
    by_role = {g["role_id"]: g for g in (snap.m22_context or {}).get("goals", []) if g.get("role_id")}
    goal_ids = list(by_role)
    rows = []
    for role_id, preview in snap.m22_previews.items():
        r = preview.get("readiness") or {}
        meta = catalogue.get(role_id, {})
        own = by_role.get(role_id) or {}  # the goal's own figure: the one its page shows
        row = {
            "role_id": role_id,
            "name": preview.get("role") or meta.get("name") or role_id,
            "relation": "goal" if role_id in goal_ids else "other",
            "readiness": round(float(own.get("readiness", r.get("score")) or 0), 1),
            "demonstrated": round(float(r.get("demonstrated") or 0), 1),
            "in_progress": round(float(r.get("in_progress") or 0), 1),
            "claimed": round(float(r.get("claimed") or 0), 1),
            "unassessed": round(float(r.get("unassessed") or 0), 1),
            "postings": meta.get("postings"),
            "link": f"/goals/{own['goal_id']}" if own.get("goal_id") else "/goals/explore",
        }
        row["fact"] = facts.add(
            f"role.{role_id}",
            row["readiness"],
            unit="% ready",
            ev=[evidence("M22", "goal", role_id, row["link"])],
        )
        rows.append(row)
    goals = [r for r in rows if r["relation"] == "goal"]
    others = sorted(
        (r for r in rows if r["relation"] != "goal"), key=lambda r: (-r["readiness"], -(r["postings"] or 0))
    )
    within = others[:2]
    for r in within:
        r["relation"] = "within_reach"
    stretch = [r for r in others[2:] if 15 <= r["readiness"] <= 35]
    stretch = sorted(stretch, key=lambda r: -(r["postings"] or 0))[:1]
    for r in stretch:
        r["relation"] = "stretch"
    return goals + within + stretch


# ── the plan (§6.3.9) ───────────────────────────────────────────────────────────────────────────


def _actions(
    snap: Snapshot, facts: Facts, goal: dict | None, reality: dict | None, breaks: list[dict]
) -> list[dict]:
    plan = snap.m22_plan or {}
    goal_id = (goal or {}).get("goal_id")
    path = [p for p in plan.get("path", []) if p.get("status") != "done"]
    candidates: list[dict] = []
    if path and goal_id:
        nxt = path[0]
        hours = float(nxt.get("hours") or 1)
        first = min(45, int(round(hours * 60)))  # a first step a student will take, not the whole topic
        detail = f"{num_text(hours)} hours on your plan; the first {first} minutes are the hardest. " + (
            nxt.get("why") or ""
        )
        candidates.append(
            {
                "key": f"plan:{nxt['concept_id']}",
                "kind": "plan",
                "title": f"Start {nxt['name']}",
                "detail": detail.strip(),
                "minutes": first,
                "plan_hours": hours,
                "link": f"/goals/{goal_id}",
                "aims": "reality",
            }
        )
    for b in breaks:
        candidates.append(
            {
                "key": f"mock:{b['name']}",
                "kind": "mock",
                "title": f"A mock interview that pushes on {b['name']}",
                "detail": "Twenty minutes, followed up until it holds or breaks.",
                "minutes": 20,
                "link": "/mock",
                "aims": b["name"],
            }
        )
    drill = (snap.m17_card or {}).get("next_drill")
    if drill and drill.get("id"):
        candidates.append(
            {
                "key": f"drill:{drill['id']}",
                "kind": "drill",
                "title": f"The {drill['name']} drill",
                "detail": drill.get("why") or "",
                "minutes": 10,
                "link": f"/coach/drill/{drill['id']}",
                "aims": "communication",
            }
        )
    for rt in (snap.m04_retests or {}).get("retests", [])[:1]:
        candidates.append(
            {
                "key": f"retest:{rt['concept_id']}",
                "kind": "retest",
                "title": f"Show {rt['name']} again",
                "detail": "Your skill graph has it on a guess, not an answer: one question settles it.",
                "minutes": 10,
                "link": "/skills",
                "aims": rt["name"],
            }
        )
    mix = (goal or {}).get("interview_mix") or {}
    if "aptitude" in mix and not snap.m10_analyses and snap.m10_attempts is not None:
        before = any(a.get("status") == "done" for a in snap.m10_attempts)
        candidates.append(
            {
                "key": "oa:section",
                "kind": "aptitude",
                "title": "One timed aptitude section",
                "detail": "Aptitude is part of your goal's interviews, and "
                + ("none was taken since the last report." if before else "no test has been taken yet."),
                "minutes": 25,
                "link": "/oa",
                "aims": "aptitude",
            }
        )
    if not candidates:
        candidates.append(
            {
                "key": "mock:any",
                "kind": "mock",
                "title": "One 20-minute mock interview",
                "detail": "The next report needs something to read.",
                "minutes": 20,
                "link": "/mock",
                "aims": "any",
            }
        )

    # Primary: aimed at the reality, else at break point 1. Then two more, never two of a kind.
    primary = None
    if reality and reality["kind"] in ("deadline_gap", "not_started"):
        primary = next((c for c in candidates if c["kind"] == "plan"), None)
    if primary is None and reality and reality.get("concept"):
        primary = next((c for c in candidates if c.get("aims") == reality["concept"]), None)
    if primary is None and breaks:
        primary = next((c for c in candidates if c.get("aims") == breaks[0]["name"]), None)
    primary = primary or candidates[0]
    out = [{**primary, "primary": True}]
    kinds = {primary["kind"]}
    for c in candidates:
        if len(out) == 3:
            break
        if c["key"] != primary["key"] and c["kind"] not in kinds:
            out.append({**c, "primary": False})
            kinds.add(c["kind"])
    for a in out:
        a["fact"] = facts.add(f"action.{a['key']}", a["minutes"], unit="minutes", ev=[])
    return out


# ── coming up, how you sounded ──────────────────────────────────────────────────────────────────


def num_text(x: float) -> str:
    return f"{x:.1f}".rstrip("0").rstrip(".")


def _coming_up(snap: Snapshot, facts: Facts, goal: dict | None, now: datetime) -> list[dict]:
    out = []
    deadline = as_utc((goal or {}).get("deadline"))
    if deadline and deadline > as_utc(now):
        days = (deadline - as_utc(now)).days
        key = facts.add(
            "coming.goal_deadline",
            days,
            unit="days",
            ev=[
                evidence(
                    "M22", "goal", str((goal or {}).get("goal_id")), f"/goals/{(goal or {}).get('goal_id')}"
                )
            ],
        )
        out.append(
            {
                "label": f"Your {(goal or {}).get('role') or 'goal'} deadline",
                "date": deadline.date().isoformat(),
                "days": days,
                "fact": key,
            }
        )
    for d in (snap.m04_profile or {}).get("drives") or []:
        at = as_utc(d.get("date") or d.get("on")) if isinstance(d, dict) else None
        if at and at > as_utc(now):
            days = (at - as_utc(now)).days
            key = facts.add(
                f"coming.drive.{d.get('label')}",
                days,
                unit="days",
                ev=[evidence("M04", "goal", "profile", "/settings")],
            )
            out.append(
                {
                    "label": d.get("label") or "A drive",
                    "date": at.date().isoformat(),
                    "days": days,
                    "fact": key,
                }
            )
    return sorted(out, key=lambda x: x["days"])[:3]


def _sounded(snap: Snapshot, facts: Facts | None = None) -> dict:
    """M17's habits over time, when it has a baseline; otherwise what it still needs (its own words)."""
    card = snap.m17_card or {}
    answers = card.get("answers") or {}
    series = {}
    for measure, trend in snap.m17_trends.items():
        segments = [s for s in trend.get("segments") or [] if s.get("values")]
        values = [
            float(v) for v in (segments[-1]["values"] if segments else []) if isinstance(v, (int, float))
        ]
        if len(values) >= 2:
            series[measure] = {"label": trend.get("label"), "values": values[-6:]}
    if facts is not None:
        facts.add(
            "m17.spoken",
            answers.get("spoken"),
            unit="spoken answers",
            ev=[evidence("M17", "drill", "card", "/coach/card")],
        )
        facts.add(
            "m17.needed",
            answers.get("needed_for_baseline"),
            unit="answers",
            ev=[evidence("M17", "drill", "card", "/coach/card")],
        )
        for measure, s in series.items():
            facts.add(
                f"m17.{measure}.last",
                s["values"][-1],
                ev=[evidence("M17", "drill", measure, "/coach/progress")],
            )
    return {
        "series": series,
        "spoken": answers.get("spoken"),
        "needed": answers.get("needed_for_baseline"),
        "habits": card.get("habits") or {},
        "available": _ok(snap, "M17"),
    }


# ── the monthly part (§6.3.11) ──────────────────────────────────────────────────────────────────


def _monthly(snap: Snapshot, facts: Facts, doc: dict, previous: list[dict]) -> dict:
    """The numbers cover and the month's trend: this window plus the one before it (the last issue)."""
    last = previous[0] if previous else None
    two = [doc] + ([last] if last else [])
    sessions = sum(d["activity"]["sessions"] for d in two)
    minutes = sum(d["activity"]["minutes"] for d in two)
    new = sorted({c for d in two for c in d["activity"].get("new_concepts", [])})
    numbers = []
    for key, value, unit in (
        ("month.sessions", sessions, "sessions"),
        ("month.minutes", minutes, "minutes in interviews"),
        ("month.new_concepts", len(new), "topics marked for the first time"),
    ):
        if value:  # a zero is left out, not shown (§6.3.11)
            numbers.append({"value": value, "unit": unit, "fact": facts.add(key, value, unit=unit)})
    readiness = [
        {
            "issue_no": d["issue_no"],
            "readiness": next((r["readiness"] for r in d.get("roles", []) if r["relation"] == "goal"), None),
        }
        for d in reversed(two)
    ]
    weekdays = Counter(
        snap.window.day_of(s["ended_at"]).strftime("%A")
        for s in (snap.m06_sessions or [])
        if s.get("status") == "ended"
        and as_utc(s.get("ended_at"))
        and as_utc(s["ended_at"])
        >= as_utc(doc["window"]["end"]) - timedelta(days=sum(d["window"]["days"] for d in two))
    )
    best_day = weekdays.most_common(1)[0][0] if weekdays else None
    month_start = as_utc(doc["window"]["end"]) - timedelta(days=sum(d["window"]["days"] for d in two))
    moves = []
    for series in (snap.m04_trajectory or {}).get("series", []):
        pts = [
            p
            for p in series.get("points", [])
            if as_utc(p.get("observed_at")) and as_utc(p["observed_at"]) >= month_start - timedelta(days=21)
        ]
        inside = sum(1 for p in pts if as_utc(p["observed_at"]) >= month_start)
        if len(pts) >= 2 and inside:
            moves.append((float(pts[-1]["theta"]) - float(pts[0]["theta"]), series, inside))
    move = stuck = None
    if moves:
        delta, series, inside = max(moves, key=lambda m: m[0])
        if delta >= 0.5:
            label = next(
                (
                    m.get("label")
                    for m in (snap.m04_mastery or {}).get("measured", [])
                    if m["concept_id"] == series["concept_id"]
                ),
                None,
            )
            move = {
                "name": series["name"],
                "label": label,
                "points": inside,
                "text": f"{series['name']} moved the most: {inside} answer{'s' if inside != 1 else ''} "
                f"this month, and it reads {label or 'higher'} now.",
                "fact": facts.add(
                    "month.biggest_move",
                    round(delta, 1),
                    unit="logits",
                    ev=[evidence("M04", "concept", series["concept_id"], "/skills")],
                ),
            }
        flat = [
            (s, n)
            for d_, s, n in moves
            if n >= 2
            and abs(d_) < 0.2
            and any(b.get("concept_id") == s["concept_id"] for b in doc.get("breaks", []))
        ]
        if flat:
            s, n = flat[0]
            stuck = {
                "name": s["name"],
                "text": f"{s['name']} didn't move: {n} answers this month, and it ends about where it began. "
                "Plateau, not decline: a different angle moves it, not more of the same.",
                "fact": facts.add(
                    "month.stuck",
                    n,
                    unit="answers",
                    ev=[evidence("M04", "concept", s["concept_id"], "/skills")],
                ),
            }
    return {
        "numbers": numbers,
        "wins": [w["text"] for w in doc["wins"]][:3],
        "best_day": best_day,
        "readiness_series": readiness,
        "biggest_move": move,
        "stuck": stuck,
        "days": sum(d["window"]["days"] for d in two),
        "dates": sorted({day for d in two for day in d["activity"].get("dates") or []}),
    }
