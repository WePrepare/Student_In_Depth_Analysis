"""Where M24 keeps things. Every path, port and default can be overridden from the environment; nothing here
is a secret."""

import os
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parent

#: PORTS.txt: M24 is API 8124, web 5224 (the formula: 8100 + N, 5200 + N).
PORT = int(os.getenv("BACKEND_PORT", "8124"))
DATABASE_URL = os.getenv("M24_DATABASE_URL", f"sqlite:///{(BACKEND / 'dev.db').as_posix()}")
MODULE_JSON = ROOT / "module.json"
FONTS = Path(__file__).with_name("fonts")

#: How long one upstream call may take before the report does without it (spec §6.2).
UPSTREAM_TIMEOUT_S = float(os.getenv("M24_UPSTREAM_TIMEOUT", "6"))

#: The institution's default schedule (spec §6.1, the user's choice): the 2nd and 4th Monday,
#: 07:30, India time.
DEFAULT_RULE = os.getenv("M24_DEFAULT_RULE", "FREQ=MONTHLY;BYDAY=2MO,4MO")
DEFAULT_AT = os.getenv("M24_DEFAULT_AT", "07:30")
DEFAULT_TZ = os.getenv("M24_DEFAULT_TZ", "Asia/Kolkata")

#: Composing starts this long before an issue is due, so a failure can retry before the student is told.
COMPOSE_LEAD_H = float(os.getenv("M24_COMPOSE_LEAD_HOURS", "6"))
#: How long a due report waits for the skill graph or the interviews; then it is written without them.
SOURCES_WAIT_H = float(os.getenv("M24_SOURCES_WAIT_HOURS", "24"))
#: The in-process tick (no platform scheduler exists yet: THINGS_TO_ADD A2).
TICK_S = float(os.getenv("M24_TICK_SECONDS", "600"))
TICK_ENABLED = os.getenv("M24_TICK", "on").lower() != "off"

#: A window is never shorter than a week or longer than five (spec §6.1.2).
MIN_WINDOW_DAYS = 7
MAX_WINDOW_DAYS = 35

#: Where links in the PDF point: the platform shell.
PLATFORM_URL = os.getenv("M24_PLATFORM_URL", "http://localhost:5173").rstrip("/")

#: Bumped whenever the analysis changes meaning; issues are compared only within one version.
ANALYSIS_VERSION = "1"
