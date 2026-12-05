"""Regressions for what the deployment clearance found (WePrepare/Deployment_Analysis).

- FINDINGS H7: the reports page and Today's card ask together, so two requests
  both found no schedule row, both inserted one, and the second lost on the
  primary key (a 500, four times in eight on concurrent first visits).
- FINDINGS M6: the time zone a student sends was turned into a file path by
  ZoneInfo(); whitespace in it raised OSError, a 500.
"""

from datetime import UTC, datetime

import pytest
from sqlmodel import Session, select

from backend_M24_Student_In_Depth_Analysis import compose, db
from backend_M24_Student_In_Depth_Analysis.models import Schedule

CANDIDATE = "c1ea0a00-0000-4000-8000-0000000000a3"


def test_a_first_visit_that_loses_the_race_reads_the_winners_row(client, monkeypatch):
    now = datetime(2026, 12, 5, tzinfo=UTC)
    with Session(db.engine) as winner:
        compose.schedule_row(winner, CANDIDATE, now)

    with Session(db.engine) as loser:
        real_get = loser.get
        looks: list[object] = []

        def first_look_misses(model, key, *args, **kwargs):
            looks.append(key)
            return None if len(looks) == 1 else real_get(model, key, *args, **kwargs)

        monkeypatch.setattr(loser, "get", first_look_misses)
        row = compose.schedule_row(loser, CANDIDATE, now)

    assert row.candidate_id == CANDIDATE
    with Session(db.engine) as check:
        assert len(check.exec(select(Schedule).where(Schedule.candidate_id == CANDIDATE)).all()) == 1


@pytest.mark.parametrize("tz", ["   \t\n ", "../../etc/passwd", "Not/AZone", "", "Asia/Kolkata\x00"])
def test_a_time_zone_that_is_not_one_is_refused(client, tz):
    response = client.put(
        f"/v1/analysis/candidates/{CANDIDATE}/schedule",
        json={"rule": "FREQ=MONTHLY;BYDAY=2MO,4MO", "tz": tz},
        headers={"X-Role": "student", "X-Candidate-Id": CANDIDATE},
    )
    assert response.status_code == 422, response.text


def test_a_real_time_zone_is_kept(client):
    response = client.put(
        f"/v1/analysis/candidates/{CANDIDATE}/schedule",
        json={"rule": "FREQ=MONTHLY;BYDAY=2MO,4MO", "tz": "Asia/Kolkata"},
        headers={"X-Role": "student", "X-Candidate-Id": CANDIDATE},
    )
    assert response.status_code == 200, response.text
    assert response.json()["tz"] == "Asia/Kolkata"
