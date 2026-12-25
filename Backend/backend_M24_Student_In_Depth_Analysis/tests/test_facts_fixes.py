"""Faults found while writing this module's facts file (25 Dec 2026), each with the case that showed it."""

from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

import pytest
from sqlmodel import Session, select

from backend_M24_Student_In_Depth_Analysis import analysis, compose, db, phrasing, schedule
from backend_M24_Student_In_Depth_Analysis import router as routes
from backend_M24_Student_In_Depth_Analysis.collect import collect
from backend_M24_Student_In_Depth_Analysis.models import Issue, Schedule
from backend_M24_Student_In_Depth_Analysis.tests import golden
from backend_M24_Student_In_Depth_Analysis.tests.conftest import student
from backend_M24_Student_In_Depth_Analysis.tests.fixture_reader import VARUN, FixtureReader, load

DUE = datetime(2026, 11, 23, 2, 0, tzinfo=UTC)  # the 4th Monday, 07:30 in India
JOINED = datetime(2026, 11, 14)


class Reader(FixtureReader):
    """The recorded modules, with some of them not answering at all."""

    silent: set[str] = set()

    def is_up(self, module: str) -> bool:
        return module not in self.silent


def _enrol(s: Session) -> None:
    row = compose.schedule_row(s, VARUN, datetime(2026, 11, 1, tzinfo=UTC))
    row.joined_at = JOINED
    s.add(row)
    s.commit()


def _issues(s: Session) -> list[Issue]:
    return list(s.exec(select(Issue).order_by(Issue.due_at)).all())


def _report(overrides=None, **kw):  # noqa: ANN001, ANN003, ANN202
    window = schedule.window_for(golden.DUE, golden.PREVIOUS_DUE, None)
    reader = FixtureReader({**golden.meera(), **(overrides or {})})
    doc = analysis.analyse(
        collect(reader, "meera", window),
        issue_no=kw.pop("issue_no", 3),
        kind=kw.pop("kind", "fortnight"),
        now=golden.DUE,
        **kw,
    )
    return phrasing.phrase(doc, seed="test")


# ── aptitude ────────────────────────────────────────────────────────────────────────────────────


def _attempt(at: datetime, status: str = "done") -> dict:
    # M10's own shape (runner.attempts_of): `attempt_id`, not `id`.
    return {"attempt_id": "a-1", "pattern": "Mixed", "status": status, "created_at": at.isoformat()}


def test_an_aptitude_test_reaches_the_report():
    class WithAnalysis(FixtureReader):
        def get(self, module, path, candidate_id):  # noqa: ANN001, ANN202
            if path == "/v1/oa/attempts/a-1/analysis":
                return {"sections": []}
            return super().get(module, path, candidate_id)

    window = schedule.window_for(golden.DUE, golden.PREVIOUS_DUE, None)
    reader = WithAnalysis({**golden.meera(), "m10_attempts": [_attempt(golden.DUE - timedelta(days=2))]})
    snap = collect(reader, "meera", window)
    assert list(snap.m10_analyses) == ["a-1"]
    doc = analysis.analyse(snap, issue_no=3, kind="fortnight", now=golden.DUE)
    assert doc["activity"]["aptitude"] == 1


@pytest.mark.parametrize(
    ("attempts", "said"),
    [
        ([], "no test has been taken yet"),
        ([_attempt(datetime(2026, 1, 5, tzinfo=UTC))], "none was taken since"),
    ],
)
def test_no_test_yet_is_said_only_when_there_was_none(attempts, said):
    context = load("m22_context")
    context["goals"][0]["interview_mix"] = {"aptitude": 40}
    doc = _report({"m22_context": context, "m10_attempts": attempts})
    detail = " ".join(a["detail"] for a in doc["actions"] if a["kind"] == "aptitude")
    assert not detail or said in detail
    snap_actions = analysis._actions(  # noqa: SLF001 - the three shown may leave it out
        SimpleNamespace(
            m22_plan=None, m17_card=None, m04_retests=None, m10_analyses={}, m10_attempts=attempts
        ),
        analysis.Facts(),
        {"interview_mix": {"aptitude": 40}},
        None,
        [],
    )
    assert said in snap_actions[0]["detail"]


# ── when a report is written, and what it covers ────────────────────────────────────────────────


def test_what_happens_between_writing_and_the_hour_is_in_the_next_report(client, notes):
    written = DUE - timedelta(hours=6)
    with Session(db.engine) as s:
        _enrol(s)
        compose.tick(s, routes.get_reader(), notes, written)
        compose.tick(s, routes.get_reader(), notes, DUE)
        compose.tick(s, routes.get_reader(), notes, datetime(2026, 12, 14, 2, 0, tzinfo=UTC))
        first, second = _issues(s)
        assert first.window_end == written.replace(tzinfo=None)
        assert second.window_start == first.window_end


def test_a_written_report_is_not_shown_before_its_hour(client, notes):
    with Session(db.engine) as s:
        _enrol(s)
        compose.tick(s, routes.get_reader(), notes, DUE - timedelta(hours=2))
        issue_id = _issues(s)[0].id
    assert client.get(f"/v1/analysis/candidates/{VARUN}/reports", headers=student()).json() == []
    assert client.get(f"/v1/analysis/reports/{issue_id}", headers=student()).status_code == 404


def test_write_one_now_hands_over_the_one_already_written(client, notes):
    with Session(db.engine) as s:
        _enrol(s)
        compose.tick(s, routes.get_reader(), notes, DUE - timedelta(hours=2))
        got = compose.compose_now(s, routes.get_reader(), VARUN, notes, DUE - timedelta(hours=1))
        compose.tick(s, routes.get_reader(), notes, DUE)
        rows = _issues(s)
        assert [r.id for r in rows] == [got.id] and rows[0].status == "published"
    assert len(notes.sent) == 1


def test_a_report_cut_off_by_a_restart_is_written_after_it(client, notes):
    with Session(db.engine) as s:
        _enrol(s)
        compose.tick(s, routes.get_reader(), notes, DUE)
        row = _issues(s)[0]
        row.status, row.published_at, row.notified_at = "composing", None, None
        s.add(row)
        s.commit()
        assert compose.recover(s) == 1
        compose.tick(s, routes.get_reader(), notes, DUE + timedelta(minutes=10))
        assert _issues(s)[0].status == "published"


def test_a_failure_while_saving_is_tried_again(client, notes, monkeypatch):
    real = compose.render_pdf.page_count
    monkeypatch.setattr(compose.render_pdf, "page_count", lambda _doc: 1 / 0)  # after the snapshots are added
    with Session(db.engine) as s:
        _enrol(s)
        compose.tick(s, routes.get_reader(), notes, DUE)
        assert _issues(s)[0].status == "failed"
        monkeypatch.setattr(compose.render_pdf, "page_count", real)
        compose.tick(s, routes.get_reader(), notes, DUE + timedelta(minutes=10))
        assert _issues(s)[0].status == "published"


# ── modules that do not answer ──────────────────────────────────────────────────────────────────


def test_a_report_waits_for_the_interviews_to_answer(client, notes):
    reader = Reader()
    reader.silent = {"M06"}
    with Session(db.engine) as s:
        _enrol(s)
        for minutes in range(0, 60, 10):  # longer than three attempts
            compose.tick(s, reader, notes, DUE + timedelta(minutes=minutes))
        row = _issues(s)[0]
        assert row.status == "failed" and "M06" in row.last_error and not notes.sent
        reader.silent = set()
        compose.tick(s, reader, notes, DUE + timedelta(hours=1))
        assert _issues(s)[0].status == "published"


def test_after_a_day_it_is_written_with_what_there_is(client, notes):
    reader = Reader(down={"M06"})
    reader.silent = {"M06"}
    with Session(db.engine) as s:
        _enrol(s)
        compose.tick(s, reader, notes, DUE + timedelta(hours=25))
        row = _issues(s)[0]
        assert row.status == "published" and row.doc["sources"]["M06"] == "missing"


def test_write_one_now_says_the_practice_cannot_be_read(client, notes, monkeypatch):
    monkeypatch.setattr(compose, "utcnow", lambda: DUE)
    reader = Reader()
    reader.silent = {"M04"}
    routes.set_reader(reader, notify=notes)
    r = client.post(f"/v1/analysis/candidates/{VARUN}/compose", headers=student())
    assert r.status_code == 503 and "can't be read right now" in r.json()["detail"]


def test_a_report_that_could_not_be_read_is_not_called_a_quiet_fortnight():
    window = schedule.window_for(DUE, None, JOINED.replace(tzinfo=UTC))
    snap = collect(FixtureReader(down={"M04", "M06"}), VARUN, window)
    doc = phrasing.phrase(analysis.analyse(snap, issue_no=1, kind="fortnight", now=DUE), seed="t")
    assert doc["edition"] == "quiet"
    assert "couldn't be read" in doc["text"]["quiet_note"] and "That's fine" not in doc["text"]["quiet_note"]
    assert "couldn't be read" in doc["text"]["headline"]
    assert "your skill graph" in doc["text"]["method"] and "M04" not in doc["text"]["method"]


# ── the schedule page ───────────────────────────────────────────────────────────────────────────


def test_no_first_report_is_promised_in_the_week_the_student_joined():
    rule = schedule.default_rule(date(2026, 11, 20))
    got = schedule.preview(
        rule, datetime(2026, 11, 20, tzinfo=UTC), None, 1, datetime(2026, 11, 20, tzinfo=UTC)
    )
    assert got[0]["skipped"] and "joined" in got[0]["why"]
    assert [g["kind"] for g in got if not g.get("skipped")][0] == "fortnight"


# ── days, goals and words ───────────────────────────────────────────────────────────────────────


def test_an_interview_after_midnight_in_india_is_on_that_day():
    window = schedule.Window(start=DUE - timedelta(days=14), end=DUE)
    assert window.day_of("2026-11-19T19:30:00+00:00") == date(2026, 11, 20)


def test_the_strip_ends_yesterday_or_today_when_there_was_practice():
    window = schedule.Window(start=DUE - timedelta(days=14), end=DUE)
    today = window.day_of(DUE)
    assert analysis._strip(window, set())[-1] == "2026-11-22"  # noqa: SLF001
    assert analysis._strip(window, {today})[-1] == "2026-11-23"  # noqa: SLF001


def test_a_goals_readiness_is_the_one_its_page_shows():
    o = golden.meera()
    context = load("m22_context")
    context["goals"][0]["readiness"] = 41.5
    context["goals"][0]["stack"] = {"database": ["postgresql"]}
    context["goals"][0]["target_level"] = "stand_out"
    reader = FixtureReader({**o, "m22_context": context})
    seen: list[dict] = []
    post = reader.post
    reader.post = lambda m, p, body, c: (seen.append(body), post(m, p, body, c))[1]
    window = schedule.window_for(golden.DUE, golden.PREVIOUS_DUE, None)
    doc = analysis.analyse(collect(reader, "meera", window), issue_no=3, kind="fortnight", now=golden.DUE)
    goal = next(r for r in doc["roles"] if r["relation"] == "goal")
    assert goal["readiness"] == 41.5 and goal["link"].endswith(context["goals"][0]["goal_id"])
    assert seen[0]["target_level"] == "stand_out" and seen[0]["stack"] == {"database": ["postgresql"]}
    assert all("stack" not in body for body in seen[1:])


def test_a_plan_kept_means_hours_since_the_last_report(client, notes):
    plan = load("m22_goal_plan")
    plan["pace"]["done_hours"] = 6.0
    last = Issue(
        candidate_id=VARUN,
        due_at=DUE.replace(tzinfo=None),
        window_start=JOINED,
        window_end=DUE.replace(tzinfo=None),
        issue_no=1,
        kind="fortnight",
        edition="full",
        doc={"actions": [{"key": "plan:x", "kind": "plan"}], "facts": {"m22.done_hours": {"value": 6.0}}},
    )
    window = schedule.window_for(DUE + timedelta(days=14), DUE, None)
    with Session(db.engine) as s:
        s.add(last)
        s.commit()
        s.add(compose.Commitment(issue_id=last.id, action_key="plan:x"))
        s.commit()
        for hours, outcome in ((6.0, "not_done"), (8.0, "done")):
            plan["pace"]["done_hours"] = hours
            snap = collect(FixtureReader({"m22_goal_plan": plan}), VARUN, window)
            assert compose._resolve_commitments(s, last, snap)[0]["outcome"] == outcome  # noqa: SLF001


def test_the_month_shows_both_fortnights_and_counts_this_months_answers():
    before = _report()
    before["activity"]["dates"] = ["2026-01-01"]
    doc = _report(kind="monthly", issue_no=4, previous=[before])
    assert "2026-01-01" in doc["monthly"]["dates"]
    assert set(doc["activity"]["dates"]) <= set(doc["monthly"]["dates"])
    assert "the same mark each time" not in doc["monthly"]["stuck"]["text"]


def test_one_interview_is_not_one_interviews():
    doc = _report()
    doc["wins"] = [{"kind": "first", "text": "x", "fact": "n"}]
    doc["facts"]["n"] = {"value": 1}
    assert "1 interview, " in phrasing.closing(doc, "t")


def test_schedule_rows_still_enrol_on_the_default(client):
    with Session(db.engine) as s:
        compose.schedule_row(s, VARUN, DUE)
        assert s.get(Schedule, VARUN).source == "institution"
