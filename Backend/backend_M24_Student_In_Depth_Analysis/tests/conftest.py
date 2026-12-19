"""A fresh database per run, the tick off, and fakes of everything M24 reads and calls.

The fakes answer from responses recorded off the running modules (fixture_reader.py), so every shape the
analysis sees is a producer's own.
"""

from __future__ import annotations

import os
import pathlib
import tempfile

_TMP = tempfile.mkdtemp(prefix="m24-tests-")
os.environ["M24_DATABASE_URL"] = f"sqlite:///{pathlib.Path(_TMP, 'test.db').as_posix()}"
os.environ["M24_TICK"] = "off"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from backend_M24_Student_In_Depth_Analysis import db  # noqa: E402
from backend_M24_Student_In_Depth_Analysis import router as routes  # noqa: E402
from backend_M24_Student_In_Depth_Analysis.app import app  # noqa: E402
from backend_M24_Student_In_Depth_Analysis.tests.fixture_reader import VARUN, FixtureReader  # noqa: E402


def student(candidate_id: str = VARUN) -> dict[str, str]:
    return {"X-Role": "student", "X-Candidate-Id": candidate_id}


def staff(role: str, subject: str) -> dict[str, str]:
    return {"X-Role": role, "X-Candidate-Id": subject}


class Notes:
    """A fake Rovix: records what would have been sent."""

    def __init__(self) -> None:
        self.sent: list[dict] = []

    def __call__(self, payload: dict) -> bool:
        self.sent.append(payload)
        return True


@pytest.fixture()
def notes() -> Notes:
    return Notes()


@pytest.fixture()
def client(notes: Notes):
    db.init()
    from sqlmodel import SQLModel

    SQLModel.metadata.drop_all(db.engine)
    # The version table is not on the metadata: drop it too, so the next
    # db.init() builds the tables again from migrations/.
    with db.engine.begin() as connection:
        connection.exec_driver_sql("DROP TABLE IF EXISTS alembic_version_m24")
    db.init()
    routes.set_reader(FixtureReader(), notify=notes)
    with TestClient(app) as c:
        yield c
    routes.set_reader(None)
