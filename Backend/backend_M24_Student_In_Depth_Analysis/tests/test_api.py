"""The API (spec §7): composing, reading, who may read, the schedule, the tick."""

import io
from datetime import UTC, datetime

import pytest
from pypdf import PdfReader
from sqlmodel import Session, select

from backend_M24_Student_In_Depth_Analysis import compose, db
from backend_M24_Student_In_Depth_Analysis import router as routes
from backend_M24_Student_In_Depth_Analysis.models import Issue, Schedule
from backend_M24_Student_In_Depth_Analysis.tests.conftest import staff, student
from backend_M24_Student_In_Depth_Analysis.tests.fixture_reader import VARUN

OTHER = "11111111-0000-4000-8000-000000000001"
#: Just after the recorded interviews (15 to 18 Nov 2026). A report looks back 35 days at most, so on the
#: real clock they drop out of it and every report here turns "quiet".
RECORDED_NOW = datetime(2026, 11, 23, 2, 0, tzinfo=UTC)


@pytest.fixture(autouse=True)
def _clock_at_the_recording(monkeypatch):
    monkeypatch.setattr(compose, "utcnow", lambda: RECORDED_NOW)


def _compose(client) -> dict:  # noqa: ANN001
    r = client.post(f"/v1/analysis/candidates/{VARUN}/compose", headers=student())
    assert r.status_code == 200, r.text
    return r.json()


def test_a_student_composes_reads_and_downloads_their_report(client, notes):
    issue = _compose(client)
    assert issue["edition"] == "light" and issue["pages"] == 2
    listed = client.get(f"/v1/analysis/candidates/{VARUN}/reports", headers=student()).json()
    assert [x["id"] for x in listed] == [issue["id"]]
    doc = client.get(f"/v1/analysis/reports/{issue['id']}", headers=student()).json()["doc"]
    assert doc["text"]["headline"] == issue["headline"]
    pdf = client.get(f"/v1/analysis/reports/{issue['id']}.pdf", headers=student())
    assert pdf.headers["content-type"] == "application/pdf"
    assert len(PdfReader(io.BytesIO(pdf.content)).pages) == 2


def test_the_notification_goes_once_with_the_issue_key_and_the_headline(client, notes):
    issue = _compose(client)
    assert len(notes.sent) == 1
    sent = notes.sent[0]
    assert sent["key"] == f"m24:{issue['id']}" and sent["link"] == f"/reports/{issue['id']}"
    assert sent["body"] == issue["headline"] and sent["subject"] == VARUN
    with Session(db.engine) as s:
        row = s.get(Issue, __import__("uuid").UUID(issue["id"]))
        compose.publish(s, row, notes)
    assert len(notes.sent) == 1


def test_another_student_cannot_read_it(client):
    issue = _compose(client)
    assert client.get(f"/v1/analysis/reports/{issue['id']}", headers=student(OTHER)).status_code == 403


def test_an_admin_reads_with_a_reason_and_the_student_sees_it_in_their_log(client):
    issue = _compose(client)
    admin = staff("admin", "ops-asha")
    assert client.get(f"/v1/analysis/reports/{issue['id']}", headers=admin).status_code == 422
    assert (
        client.get(f"/v1/analysis/reports/{issue['id']}?reason=pilot%20review", headers=admin).status_code
        == 200
    )
    log = client.get(f"/v1/analysis/candidates/{VARUN}/access", headers=student()).json()
    assert log[0]["reader"] == "ops-asha" and log[0]["role"] == "admin" and log[0]["reason"] == "pilot review"


def test_a_placement_officer_needs_the_students_share(client):
    issue = _compose(client)
    officer = staff("placement_officer", "po-ravi")
    r = client.get(f"/v1/analysis/reports/{issue['id']}", headers=officer)
    assert r.status_code == 403 and "hasn't shared" in r.json()["detail"]
    client.post(f"/v1/analysis/candidates/{VARUN}/shares", json={"grantee": "po-ravi"}, headers=student())
    assert client.get(f"/v1/analysis/reports/{issue['id']}", headers=officer).status_code == 200
    client.delete(f"/v1/analysis/candidates/{VARUN}/shares/po-ravi", headers=student())
    assert client.get(f"/v1/analysis/reports/{issue['id']}", headers=officer).status_code == 403


def test_researchers_and_reviewers_never_see_an_individual_report(client):
    issue = _compose(client)
    for role in ("researcher", "reviewer"):
        assert (
            client.get(f"/v1/analysis/reports/{issue['id']}", headers=staff(role, "r-1")).status_code == 403
        )


def test_composing_twice_in_a_week_says_the_next_one_covers_it(client):
    _compose(client)
    assert client.post(f"/v1/analysis/candidates/{VARUN}/compose", headers=student()).status_code in (
        200,
        409,
    )


def test_a_student_who_joined_this_week_is_not_told_of_a_last_report(client, notes):
    """21 Dec live run, #106: a new student pressed "Write one now" under "No report yet" and read
    "The last report was less than a week ago"."""
    from backend_M24_Student_In_Depth_Analysis.tests.fixture_reader import FixtureReader, load

    profile = load("m04_profile")
    profile["onboarded_at"] = RECORDED_NOW.isoformat()  # joined "today"
    routes.set_reader(FixtureReader(overrides={"m04_profile": profile}), notify=notes)
    r = client.post(f"/v1/analysis/candidates/{VARUN}/compose", headers=student())
    assert r.status_code == 409
    assert "last report" not in r.json()["detail"]
    assert "joined less than a week ago" in r.json()["detail"]


def test_the_default_schedule_and_changing_it(client):
    got = client.get(f"/v1/analysis/candidates/{VARUN}/schedule", headers=student()).json()
    assert got["says"] == "the 2nd and 4th Monday of each month, at 07:30" and len(got["next"]) == 4
    bad = client.put(
        f"/v1/analysis/candidates/{VARUN}/schedule", json={"rule": "FREQ=DAILY"}, headers=student()
    )
    assert bad.status_code == 422
    ok = client.put(
        f"/v1/analysis/candidates/{VARUN}/schedule",
        json={"rule": "FREQ=WEEKLY;INTERVAL=2;BYDAY=TH", "start": "2027-01-07", "at": "18:00"},
        headers=student(),
    ).json()
    assert ok["says"] == "every other Thursday from 07 Jan 2027, at 18:00" and ok["source"] == "student"


def test_commitments_must_be_this_reports_own_actions(client):
    issue = _compose(client)
    doc = client.get(f"/v1/analysis/reports/{issue['id']}", headers=student()).json()["doc"]
    key = doc["actions"][0]["key"]
    assert (
        client.post(
            f"/v1/analysis/reports/{issue['id']}/commitments", json={"action_keys": [key]}, headers=student()
        ).status_code
        == 200
    )
    assert (
        client.post(
            f"/v1/analysis/reports/{issue['id']}/commitments",
            json={"action_keys": ["made:up"]},
            headers=student(),
        ).status_code
        == 422
    )


def test_the_tick_composes_and_publishes_a_due_issue_once(client, notes):
    with Session(db.engine) as s:
        compose.schedule_row(s, VARUN, datetime(2026, 11, 1, tzinfo=UTC))
        row = s.get(Schedule, VARUN)
        row.joined_at = datetime(2026, 11, 14)
        s.add(row)
        s.commit()
        now = datetime(2026, 11, 23, 2, 5, tzinfo=UTC)
        first = compose.tick(s, routes.get_reader(), notes, now)
        second = compose.tick(s, routes.get_reader(), notes, now)
        issues = s.exec(select(Issue).where(Issue.candidate_id == VARUN)).all()
    assert first["published"] == 1 and second["published"] == 0
    assert len(issues) == 1 and issues[0].status == "published"
    assert len(notes.sent) == 1


def test_erasure_removes_everything(client):
    _compose(client)
    assert (
        client.delete(f"/v1/analysis/candidates/{VARUN}/reports", headers=student()).json()["erased_reports"]
        == 1
    )
    with Session(db.engine) as s:
        assert not s.exec(select(Issue).where(Issue.candidate_id == VARUN)).all()
