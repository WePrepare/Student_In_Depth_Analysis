"""M24 — Student In-Depth Analysis, on its reserved port 8124 (PORTS.txt).

.venv\\Scripts\\python -m uvicorn backend_M24_Student_In_Depth_Analysis.app:app --port 8124

The schedule runs in-process (no platform scheduler exists yet: THINGS_TO_ADD A2), every M24_TICK_SECONDS.
Issues are computed from each student's rule, so a restart loses nothing: the next tick composes what is due.
"""

from __future__ import annotations

import logging
import threading
from contextlib import asynccontextmanager

from ai_core import capacity
from ai_core.dependencies import DependencyRegistry
from ai_core.signed_identity import install_from_env
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlmodel import Session, select

from . import compose, config, db
from . import router as routes
from .models import Issue, Schedule

log = logging.getLogger("uvicorn.error")
_stop = threading.Event()


def _loop() -> None:
    while not _stop.wait(config.TICK_S):
        try:
            with Session(db.engine) as session:
                done = compose.tick(session, routes.get_reader(), routes.notifier())
                if any(done.values()):
                    log.info("M24 tick: %s", done)
        except Exception:  # noqa: BLE001 - one bad tick must not stop the next
            log.exception("M24 tick failed")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # With IDENTITY_SECRET set (the shell's), only the shell's signed X-Identity names
    # a caller; X-Role and X-Candidate-Id no longer do (FINDINGS B2). A deployment sets
    # AI_REQUIRE_SIGNED_IDENTITY=1 so a missing secret stops the boot, here, loudly.
    install_from_env()
    capacity.install()  # how many requests can wait at once
    db.init()
    with Session(db.engine) as session:
        compose.recover(session)
    thread = None
    if config.TICK_ENABLED:
        _stop.clear()
        thread = threading.Thread(target=_loop, name="m24-tick", daemon=True)
        thread.start()
    yield
    _stop.set()


app = FastAPI(title="M24 — Student In-Depth Analysis", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5224", "http://127.0.0.1:5224", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(routes.router)


@app.get("/health", tags=["ops"])
def health() -> dict:
    with Session(db.engine) as session:
        return {
            "status": "ok",
            "module": "M24",
            "students": session.exec(select(func.count()).select_from(Schedule)).one(),
            "reports": session.exec(select(func.count()).select_from(Issue)).one(),
            "tick": "on" if config.TICK_ENABLED else "off",
            "words_by": "template",
        }


@app.get("/v1/deps", tags=["ops"])
def deps() -> list:
    """What M24 degrades without (the platform's shape)."""
    if not config.MODULE_JSON.exists():
        return []
    return DependencyRegistry.from_manifest(config.MODULE_JSON).statuses()


@app.get("/status", tags=["ops"])
def status() -> dict:
    """For the staff System page: fonts present, the schedule's last failures."""
    with Session(db.engine) as session:
        failed = session.exec(select(Issue).where(Issue.status == "failed")).all()
    fonts = sorted(p.name for p in config.FONTS.glob("*.ttf"))
    return {
        "fonts": fonts,
        "fonts_ok": len(fonts) >= 8,
        "failed_issues": len(failed),
        "last_errors": [f.last_error for f in failed[-5:]],
    }
