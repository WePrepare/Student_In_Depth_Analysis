"""What M24 reads from other modules, always on the student's behalf (spec §6.2).

Every call forwards the student's identity (`ai_core.guard.identity_headers`) with the service header, so
each module applies its own rule about what may be read: M24 is never given more than the student could
see themselves. Every failure is `None`, never a raise: a module that is down narrows the report, it does
not stop it (FR-24.8), and the report names which.

Routes as verified against the running modules on 2026-12-03; the test fixtures were recorded from them.
"""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from functools import lru_cache
from typing import Any, Protocol

from ai_core import service
from ai_core.dependencies import DependencyRegistry
from ai_core.guard import identity_headers

from . import config

log = logging.getLogger("uvicorn.error")


class Reader(Protocol):
    """GET or POST a module's route on a student's behalf. `Upstreams` over HTTP; a fake in the tests."""

    def get(self, module: str, path: str, candidate_id: str) -> Any | None: ...

    def post(self, module: str, path: str, body: dict, candidate_id: str) -> Any | None: ...


@lru_cache(maxsize=1)
def registry() -> DependencyRegistry:
    return DependencyRegistry.from_manifest(config.MODULE_JSON)


class Upstreams:
    def __init__(self, timeout_s: float = config.UPSTREAM_TIMEOUT_S) -> None:
        self.timeout_s = timeout_s

    def _call(self, module: str, path: str, candidate_id: str, body: dict | None = None) -> Any | None:
        dep = registry().get(module)
        if dep is None:
            return None
        data = json.dumps(body).encode("utf-8") if body is not None else None
        headers = {**identity_headers(candidate_id), **service.headers(), "Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(
            f"{dep.base_url.rstrip('/')}{path}", data=data, headers=headers, method="POST" if data else "GET"
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_s) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as exc:
            log.info("M24: %s %s answered %s", module, path, exc.code)
        except Exception as exc:  # noqa: BLE001 - an absent module narrows the report
            log.info("M24: %s %s unreachable: %s", module, path, exc)
        return None

    def is_up(self, module: str) -> bool:
        """Whether the module answers at all. A `None` from `get` cannot say: it is also a refusal."""
        return registry().is_available(module, force=True)

    def get(self, module: str, path: str, candidate_id: str) -> Any | None:
        return self._call(module, path, candidate_id)

    def post(self, module: str, path: str, body: dict, candidate_id: str) -> Any | None:
        return self._call(module, path, candidate_id, body)


def notify(payload: dict) -> bool:
    """Tell the student through Rovix (M21 `POST /v1/rovix/notify`, service-only). The payload's `key`
    makes a retry a no-op on Rovix's side: one issue, one notification (spec trap 6)."""
    dep = registry().get("M21")
    if dep is None:
        return False
    request = urllib.request.Request(
        f"{dep.base_url.rstrip('/')}/v1/rovix/notify",
        data=json.dumps(payload).encode("utf-8"),
        headers={**service.headers(), "Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=config.UPSTREAM_TIMEOUT_S) as response:
            return 200 <= response.status < 300
    except Exception as exc:  # noqa: BLE001 - the report is published either way; Today still shows it
        log.info("M24: Rovix notify failed: %s", exc)
        return False
