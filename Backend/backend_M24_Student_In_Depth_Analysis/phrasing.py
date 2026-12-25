"""Facts become sentences (spec §6.4). Templates only in v1, and complete without any model.

Rules every sentence here keeps (spec §2.8):
- praise only what was earned, and say what earned it; praise the work, never the person;
- one hard truth, said plainly, with the way through beside it;
- numbers as digits, dates as "4 Jan", second person, no exclamation marks;
- every number in a sentence exists in the facts (`check` below, enforced by the tests).

A slot with several wordings picks one by a hash of (issue, slot): the same issue always reads the same, and
two students rarely get the same sentence.
"""

from __future__ import annotations

import hashlib
import re
from datetime import date, datetime

from .schedule import as_utc

SIGNATURE = "WePrepare"  # the user's decision, 2026-12-03: the closing note is signed by WePrepare
#: What a student calls the module that didn't answer; its code means nothing to them.
SOURCE_NAMES = {
    "M04": "your skill graph",
    "M06": "your interviews",
    "M10": "your aptitude tests",
    "M17": "your communication coach",
    "M20": "your course vivas",
    "M22": "your goal",
}
BANNED = re.compile(r"\b(weak|poor|bad at|lazy|great job|amazing|you're a natural|failure)\b|!", re.I)


def _pick(seed: str, slot: str, options: list[str]) -> str:
    h = int(hashlib.sha256(f"{seed}:{slot}".encode()).hexdigest(), 16)
    return options[h % len(options)]


def day(value) -> str:  # noqa: ANN001
    if isinstance(value, str):
        value = as_utc(value) or date.fromisoformat(value[:10])
    if isinstance(value, datetime):
        value = value.date()
    return f"{value.day} {value:%b}"


def day_year(value) -> str:  # noqa: ANN001
    if isinstance(value, str):
        value = date.fromisoformat(value[:10])
    if isinstance(value, datetime):
        value = value.date()
    return f"{value.day} {value:%b %Y}"


def num(x) -> str:  # noqa: ANN001
    if x is None:
        return "–"
    if isinstance(x, float):
        return f"{x:.1f}".rstrip("0").rstrip(".")
    return str(x)


def _fv(doc: dict, key: str):  # noqa: ANN202
    return (doc["facts"].get(key) or {}).get("value")


# ── the reality, short and long ─────────────────────────────────────────────────────────────────


def reality_text(doc: dict) -> tuple[str, str] | None:
    """(the full sentence for the reality band, the six-word version for the headline)."""
    r = doc.get("reality")
    if not r:
        return None
    role = r.get("role") or "goal"
    k = r["kind"]
    if k == "deadline_gap":
        measured, needed = _fv(doc, "reality.measured_hours"), _fv(doc, "reality.needed_hours")
        deadline, finish = _fv(doc, "reality.deadline"), _fv(doc, "reality.projected_finish")
        if not measured:
            long = (
                f"No hours are logged on your {role} plan yet. To finish by your {day(deadline)} deadline, "
                f"it now needs about {num(needed)} hours a week."
            )
        else:
            long = (
                f"At {num(measured)} hours a week your {role} plan finishes around {day_year(finish)}, "
                f"{num(_fv(doc, 'reality.weeks_late'))} weeks after your {day(deadline)} deadline. "
                f"Meeting it needs about {num(needed)} hours a week."
            )
        return long, f"your plan is behind its {day(deadline)} deadline"
    if k == "not_started":
        return (
            f"Your {role} plan hasn't started: {num(_fv(doc, 'reality.planned_hours'))} hours a week were planned "
            f"and none are logged yet. {num(_fv(doc, 'reality.remaining_hours'))} hours of it are still ahead."
        ), "your plan hasn't started yet"
    if k == "claimed_not_shown":
        return (
            f"{num(_fv(doc, 'reality.claimed'))}% of what a {role} needs is only claimed: on your resume, or in "
            "problems you solved elsewhere. No marked answer has shown it yet."
        ), "more is claimed than your answers have shown"
    if k == "avoidance":
        return (
            f"You skipped {num(_fv(doc, 'reality.skipped'))} of the drills your coach set. "
            "The skipped ones are where the habit stays."
        ), "the drills you skip are the habit that stays"
    if k == "regression":
        c = r.get("concept")
        return (f"{c} dropped between your last two answers on it. It needs work again."), f"{c} slipped"
    if k == "plateau":
        c = r.get("concept")
        return (
            f"{c} has been a break point in three reports in a row. More of the same practice "
            "won't move it; a different angle will."
        ), f"{c} hasn't moved in three reports"
    if k == "inactivity":
        return (
            f"{num(_fv(doc, 'reality.per_week_now'))} sessions a week this time, against your own "
            f"{num(_fv(doc, 'reality.per_week_before'))} before. That is less than half your usual pace."
        ), "you practised much less than before"
    return None


# ── the headline (§6.4) ─────────────────────────────────────────────────────────────────────────


def headline(doc: dict, seed: str) -> str:
    if _unread(doc):
        return "Your practice couldn't be read this time."
    wins = doc.get("wins") or []
    real = reality_text(doc)
    a = doc["activity"]
    if wins and real:
        return _pick(
            seed,
            "headline",
            [
                f"{wins[0].get('short') or wins[0]['text']}, and {real[1]}.",
                f"{wins[0].get('short') or wins[0]['text']}. One thing is in the way: {real[1]}.",
            ],
        )
    if real:
        lead = (
            f"{a['sessions']} session{'s' if a['sessions'] != 1 else ''} this fortnight, and {real[1]}."
            if a["sessions"]
            else f"A quiet fortnight, and {real[1]}."
        )
        return lead[0].upper() + lead[1:]
    if wins:
        return f"{wins[0].get('short') or wins[0]['text']}, and nothing new stands in the way."
    if a["sessions"]:
        return f"{a['sessions']} session{'s' if a['sessions'] != 1 else ''} this fortnight: a start the next report can build on."
    return "Nothing new to report this fortnight."


# ── the closing note: wise feedback, signed (§6.4, FR-24.22) ───────────────────────────────────


def closing(doc: dict, seed: str) -> str | None:
    if doc["edition"] == "quiet":
        return None
    role = (doc.get("goal") or {}).get("role") or "campus"
    bar = _pick(
        seed,
        "bar",
        [
            f"I'm holding you to the bar a {role} interview sets, not an easier one",
            f"The bar here is the one a {role} interview sets, and I'm not lowering it",
        ],
    )
    because = None
    for w in doc.get("wins") or []:
        if w["kind"] == "comeback":
            because = f"because {_fv(doc, w['fact'])} broke and you brought it back before this report"
            break
        if w["kind"] == "held":
            because = f"because you held your answer on {_fv(doc, w['fact'])} when the interviewer pushed"
            break
        if w["kind"] == "solid":
            because = "because a topic became solid since your last report, and the rest move the same way"
            break
        if w["kind"] == "first":
            n = _fv(doc, w["fact"])
            because = (
                f"because you showed up for {num(n)} interview{'s' if n != 1 else ''}, "
                "and that is how every topic on this page moves"
            )
            break
    if because is None and doc["activity"]["sessions"] >= 2:
        because = f"because {doc['activity']['sessions']} sessions in {doc['window']['days']} days say you will do the work"
    if because is None:
        return f"{bar}. The next report will measure against it."
    tail = ""
    breaks = doc.get("breaks") or []
    if breaks:
        tail = f" {breaks[0]['name']} is the next one to move."
    return f"{bar}, {because}.{tail}"


# ── everything at once ──────────────────────────────────────────────────────────────────────────


def phrase(doc: dict, seed: str) -> dict:
    """Adds doc["text"]: every sentence the PDF and the web view show."""
    real = reality_text(doc)
    a = doc["activity"]
    window = doc["window"]
    text = {
        "headline": headline(doc, seed),
        "reality": real[0] if real else None,
        "closing": closing(doc, seed),
        "signature": SIGNATURE,
        "window": f"{day(window['first_day'])} – {day(window['last_day'])}",
        "window_note": (f"This report covers {window['days'] // 7} weeks." if window["days"] >= 20 else None),
        "light_note": _light_note(doc),
        "quiet_note": _unread(doc)
        or (
            "Nothing new to report this fortnight. That's fine. The next report needs one session to "
            "have something to say; one short interview is enough."
        )
        if doc["edition"] == "quiet"
        else None,
        "first_note": (
            "This is your first report. From the next one on, every number here is compared with the last."
            if doc.get("first")
            else None
        ),
        "goal_line": _goal_line(doc),
        "no_strength": None
        if doc.get("strengths")
        else "No strength yet: one needs three answers on the same topic that held. Keep answering the same areas and they appear here.",
        "no_break": None if doc.get("breaks") else "Nothing broke repeatedly this fortnight.",
        "visibility": "WePrepare's admins can see your reports. Each time one opens a report, it shows in your access log.",
        "method": _method(doc),
        "sounded": _sounded_line(doc),
    }
    title = "Your monthly report is ready" if doc["kind"] == "monthly" else "Your fortnight report is ready"
    text["notify_title"] = title
    text["notify_body"] = text["headline"][:400]
    doc["text"] = text
    for a_ in doc["attributes"]:
        if a_.get("delta_solid"):
            d = a_["delta_solid"]
            a_["delta_text"] = f"{'▲' if d > 0 else '▼'} {abs(d)} {'more' if d > 0 else 'fewer'} solid"
    _ = a
    return doc


def _light_note(doc: dict) -> str | None:
    if doc["edition"] != "light":
        return None
    if doc["activity"]["sessions"] <= 2:
        return (
            "One or two sessions can't show a pattern yet, so the analysis page waits for more. "
            "Two more sessions and it comes back."
        )
    return (
        "Nothing repeated often enough yet to show a pattern, so the analysis page waits. A strength or a "
        "break point needs three answers on the same topic; the next interviews on your goal's topics bring it."
    )


def _unread(doc: dict) -> str | None:
    """A quiet report is quiet because nothing happened, or because nothing could be read: never confuse them."""
    if doc["edition"] != "quiet" or all(doc["sources"].get(m) == "ok" for m in ("M04", "M06")):
        return None
    return (
        "Your practice couldn't be read when this report was written, so it has nothing to say. "
        "Your interviews and their own reports are all still there."
    )


def _goal_line(doc: dict) -> str | None:
    g = doc.get("goal")
    if not g or not g.get("role"):
        return "No goal set yet. Setting one lets this report measure you against a real role."
    parts = [f"Your goal: {g['role']}"]
    for c in doc.get("coming_up") or []:
        parts.append(
            f"{c['label']} in {c['days']} days"
            if "deadline" not in c["label"]
            else f"deadline {day(c['date'])} ({c['days']} days)"
        )
        break
    return " · ".join(parts)


def _method(doc: dict) -> str:
    a = doc["activity"]
    e, s = a["evidence"], a["sessions"]
    bits = [f"Made from {e} piece{'s' if e != 1 else ''} of evidence in {s} session{'s' if s != 1 else ''}"]
    if doc.get("not_measured"):
        bits.append("not measured: " + ", ".join(n.lower() for n in doc["not_measured"]))
    missing = [s for s, v in doc.get("sources", {}).items() if v != "ok"]
    if missing:
        bits.append("didn't answer this time: " + ", ".join(SOURCE_NAMES.get(m, m) for m in sorted(missing)))
    if doc.get("excluded_sessions"):
        bits.append(f"{doc['excluded_sessions']} session(s) not counted")
    return " · ".join(bits) + "."


def _sounded_line(doc: dict) -> str | None:
    s = doc.get("sounded") or {}
    if not s.get("available"):
        return "Your communication coach didn't answer this time."
    if s.get("series"):
        return None
    spoken, needed = s.get("spoken") or 0, s.get("needed") or 3
    if spoken < needed:
        return (
            f"Your coach has {spoken} spoken answer{'s' if spoken != 1 else ''} and needs {needed} to know how you "
            "usually sound. Speak your answers in the next interview and this fills in."
        )
    return None


# ── the filter (§6.4): no number in the text that the facts don't hold ──────────────────────────

_NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")


def allowed_numbers(doc: dict) -> set[str]:
    out: set[str] = set()

    def add(v) -> None:  # noqa: ANN001
        if isinstance(v, bool) or v is None:
            return
        if isinstance(v, (int, float)):
            out.add(num(v))
            out.add(str(int(round(v))))
        elif isinstance(v, str):
            out.update(_NUM.findall(v))
            try:
                d = date.fromisoformat(v[:10])
                out.update({str(d.day), str(d.year)})
            except ValueError:
                pass

    for f in doc["facts"].values():
        add(f.get("value"))
    for k in ("start", "end", "days", "first_day", "last_day"):
        add(doc["window"][k])
    add(doc["window"]["days"] // 7)
    add(doc.get("issue_no"))
    for name in [s["name"] for s in doc.get("strengths", [])] + [b["name"] for b in doc.get("breaks", [])]:
        add(name)
    for w in doc.get("wins", []):
        add(w["text"])
    for c in doc.get("coming_up", []):
        add(c["date"])
        add(c["days"])
    return out


def check(sentence: str, doc: dict) -> list[str]:
    """The numbers in `sentence` that no fact supports, and any banned word: [] means it passes."""
    allowed = allowed_numbers(doc)
    bad = [n for n in _NUM.findall(sentence) if n not in allowed]
    if BANNED.search(sentence):
        bad.append(f"banned: {BANNED.search(sentence).group(0)}")
    return bad
