"""A Reader that answers from responses recorded off the running modules (2026-12-03, Varun, the demo
student): the producers' own shapes, never invented ones (the "stubs must copy the producer" rule).

`overrides` lets a test change values inside those shapes, e.g. a richer mastery list, a deadline nearer,
a source that is down (map its module to None).
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

FIXTURES = Path(__file__).with_name("fixtures")
VARUN = "22e2e000-0000-4000-8000-0000000000f8"


def load(name: str) -> Any:
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


class FixtureReader:
    def __init__(self, overrides: dict[str, Any] | None = None, down: set[str] | None = None) -> None:
        self.overrides = overrides or {}
        self.down = down or set()
        self.calls: list[tuple[str, str]] = []
        self._reports = {load(f"m06_report_{i}")["session_id"]: i for i in range(3)}

    def _fixture(self, name: str) -> Any:
        if name in self.overrides:
            return copy.deepcopy(self.overrides[name])
        path = FIXTURES / f"{name}.json"
        return load(name) if path.exists() else None

    def get(self, module: str, path: str, candidate_id: str) -> Any | None:
        self.calls.append((module, path))
        if module in self.down:
            return None
        if m := re.fullmatch(r"/v1/candidates/[^/]+/(profile|mastery|trajectory|bottlenecks|retests)", path):
            return self._fixture(f"m04_{m.group(1)}")
        if path.startswith("/v1/interviews/by-candidate/"):
            return self._fixture("m06_sessions")
        if m := re.fullmatch(r"/v1/interviews/([^/]+)/(report|transcript)", path):
            sid, leaf = m.groups()
            if f"m06_{leaf}_{sid}" in self.overrides:
                return self._fixture(f"m06_{leaf}_{sid}")
            i = self._reports.get(sid)
            return None if i is None else self._fixture(f"m06_{leaf}_{i}")
        if re.fullmatch(r"/v1/oa/candidates/[^/]+/attempts", path):
            return self._fixture("m10_attempts")
        if m := re.fullmatch(r"/v1/coach/candidates/[^/]+/(card|profile|prescriptions)", path):
            return self._fixture(f"m17_{m.group(1)}")
        if m := re.fullmatch(r"/v1/coach/candidates/[^/]+/trend\?measure=(\w+)", path):
            return self._fixture(f"m17_trend_{m.group(1)}")
        if path == "/v1/vivas/progress":
            return self._fixture("m20_progress")
        if re.fullmatch(r"/v1/goals/context/[^/]+", path):
            return self._fixture("m22_context")
        if re.fullmatch(r"/v1/goals/[^/]+/plan", path):
            return self._fixture("m22_goal_plan")
        if path == "/v1/goals/catalogue":
            return self._fixture("m22_catalogue")
        return None

    def post(self, module: str, path: str, body: dict, candidate_id: str) -> Any | None:
        self.calls.append((module, path))
        if module in self.down:
            return None
        if path == "/v1/goals/preview":
            role = body.get("role_id")
            name = {"backend_engineer": "m22_preview_backend"}.get(role, f"m22_preview_{role}")
            return self._fixture(name)
        return None
