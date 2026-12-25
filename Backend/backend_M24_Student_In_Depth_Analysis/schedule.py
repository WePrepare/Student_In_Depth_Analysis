"""When reports arrive, and what each one covers (spec §6.1). Pure: the caller passes `now`.

A schedule is an RFC 5545 rule expanded in the student's own timezone, so "07:30 on the 2nd and 4th Monday"
stays 07:30 local whatever the UTC offset. Two shapes only, the two the settings screen offers:

    FREQ=MONTHLY;BYDAY=2MO,4MO          the Nth and Mth <weekday> of each month (the default)
    FREQ=WEEKLY;INTERVAL=2;BYDAY=TH     every 14 days, from a start date (DTSTART)

Issues are COMPUTED from the rule, never queued: after any downtime the latest due occurrence is simply
there to be composed, and a unique (candidate, due) row makes it happen once (spec FR-24.3).

The trap the windows exist for: "2nd and 4th" is not "every 14 days". From a 4th Monday to the next 2nd
Monday is 21 days whenever the month has a fifth Monday (23 Nov -> 14 Dec 2026). Every rate in a report is
therefore per week (`Window.weeks`), and a three-week window says so.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from dateutil.rrule import rrulestr

from . import config

DAYS = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")
DAY_NAMES = dict(
    zip(DAYS, ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"), strict=True)
)
ORDINAL_NAMES = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}
_MONTHLY = re.compile(r"^FREQ=MONTHLY;BYDAY=([1-4])(MO|TU|WE|TH|FR|SA|SU),([1-4])(MO|TU|WE|TH|FR|SA|SU)$")
_FORTNIGHT = re.compile(r"^FREQ=WEEKLY;INTERVAL=2;BYDAY=(MO|TU|WE|TH|FR|SA|SU)$")


class ScheduleError(ValueError):
    """A rule the settings screen does not offer, said in words a student can act on."""


@dataclass(frozen=True)
class Rule:
    rule: str
    dtstart: date
    at: time
    tz: str
    monthly: bool = True

    @property
    def zone(self) -> ZoneInfo:
        return ZoneInfo(self.tz)


@dataclass(frozen=True)
class Window:
    start: datetime  # UTC, inclusive
    end: datetime  # UTC, exclusive: the issue's due instant
    catches_up: bool = False  # capped at 35 days after a long gap
    tz: str = config.DEFAULT_TZ  # the student's own: which day an evening interview falls on

    @property
    def days(self) -> int:
        return max(1, round((self.end - self.start).total_seconds() / 86400))

    @property
    def weeks(self) -> float:
        """The divisor for every activity rate: a 21-day window is 3 weeks, never "a surge"."""
        return self.days / 7

    def day_of(self, at: datetime | str) -> date:
        """The student's calendar day: 01:00 in India is still the evening before in UTC."""
        return as_utc(at).astimezone(ZoneInfo(self.tz)).date()

    def contains(self, at: datetime | None) -> bool:
        return at is not None and self.start <= as_utc(at) < self.end


def as_utc(value: datetime | str | None) -> datetime | None:
    """Every timestamp the platform sends, as an aware UTC datetime. Naive ones are UTC
    (Core's convention)."""
    if value is None:
        return None
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


def parse_at(text: str) -> time:
    m = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", text.strip())
    if not m:
        raise ScheduleError("Pick a time like 07:30.")
    return time(int(m.group(1)), int(m.group(2)))


def validate(rule: str) -> str:
    """The rule, normalised, or a ScheduleError saying what is allowed."""
    rule = rule.strip().upper().removeprefix("RRULE:")
    m = _MONTHLY.match(rule)
    if m:
        first, second = int(m.group(1)), int(m.group(3))
        if m.group(2) != m.group(4):
            raise ScheduleError("Both reports in a month fall on the same weekday.")
        if second - first != 2:
            raise ScheduleError(
                "Pick the 1st and 3rd, or the 2nd and 4th, so the reports are two weeks apart."
            )
        return rule
    if _FORTNIGHT.match(rule):
        return rule
    raise ScheduleError(
        "Choose twice a month (the 1st and 3rd, or 2nd and 4th, of a weekday) or every 14 days."
    )


def rule_for(row) -> Rule:  # noqa: ANN001 - a models.Schedule, or anything with its fields
    return Rule(
        rule=validate(row.rule), dtstart=row.dtstart, at=parse_at(row.at), tz=row.tz, monthly=row.monthly
    )


def default_rule(today: date) -> Rule:
    return Rule(
        rule=validate(config.DEFAULT_RULE),
        dtstart=today,
        at=parse_at(config.DEFAULT_AT),
        tz=config.DEFAULT_TZ,
    )


def _rrule(rule: Rule, start_from: date | None = None):
    """The rule anchored in local time. Monthly rules may start from any date (their anchor carries no
    phase); every-14-days rules always start from their own first delivery date, which sets the phase."""
    anchor = rule.dtstart
    if start_from and _MONTHLY.match(rule.rule) and start_from > anchor:
        anchor = start_from
    local = datetime.combine(anchor, rule.at, tzinfo=rule.zone)
    return rrulestr(f"RRULE:{rule.rule}", dtstart=local)


def latest_due(rule: Rule, now: datetime) -> datetime | None:
    """The most recent occurrence at or before `now`, in UTC."""
    now = as_utc(now)
    local_now = now.astimezone(rule.zone)
    hit = _rrule(rule, (local_now - timedelta(days=70)).date()).before(local_now, inc=True)
    return hit.astimezone(UTC) if hit else None


def next_dues(rule: Rule, now: datetime, n: int = 4) -> list[datetime]:
    now = as_utc(now)
    local_now = now.astimezone(rule.zone)
    out: list[datetime] = []
    for hit in _rrule(rule, (local_now - timedelta(days=1)).date()):
        if hit > local_now:
            out.append(hit.astimezone(UTC))
        if len(out) == n:
            break
    return out


def window_for(due: datetime, previous_due: datetime | None, joined_at: datetime | None) -> Window | None:
    """What an issue due at `due` covers, or None when it would cover less than a week (spec §6.1.2).

    After a previous issue: from that issue to this one. The first issue: since the student joined, at most
    35 days back (14 when nobody knows when they joined). A gap longer than 35 days is capped, and says so.
    """
    due = as_utc(due)
    if previous_due is not None:
        start = as_utc(previous_due)
    elif joined_at is not None:
        start = max(as_utc(joined_at), due - timedelta(days=config.MAX_WINDOW_DAYS))
    else:
        start = due - timedelta(days=14)
    if (due - start) < timedelta(days=config.MIN_WINDOW_DAYS):
        return None
    if (due - start) > timedelta(days=config.MAX_WINDOW_DAYS):
        return Window(start=due - timedelta(days=config.MAX_WINDOW_DAYS), end=due, catches_up=True)
    return Window(start=start, end=due)


def kind_for(rule: Rule, issue_no: int) -> str:
    """Every second issue is the Monthly edition (the 4th-Monday one in the default rule)."""
    return "monthly" if rule.monthly and issue_no % 2 == 0 else "fortnight"


def describe(rule: Rule) -> str:
    """The rule in words, for Settings and the masthead."""
    m = _MONTHLY.match(rule.rule)
    when = rule.at.strftime("%H:%M")
    if m:
        a, b, day = ORDINAL_NAMES[int(m.group(1))], ORDINAL_NAMES[int(m.group(3))], DAY_NAMES[m.group(2)]
        return f"the {a} and {b} {day} of each month, at {when}"
    day = DAY_NAMES[_FORTNIGHT.match(rule.rule).group(1)]
    return f"every other {day} from {rule.dtstart:%d %b %Y}, at {when}"


def preview(
    rule: Rule,
    now: datetime,
    last_due: datetime | None,
    issue_no_next: int,
    joined_at: datetime | None = None,
) -> list[dict]:
    """The next four dates, each with what it will cover, for the settings screen (spec §2.7). The first
    report needs a week since the student joined, so a report day sooner than that is not promised."""
    out: list[dict] = []
    previous = last_due
    number = issue_no_next
    for due in next_dues(rule, now, 6):
        window = window_for(due, previous, joined_at)
        if window is None:
            why = "less than a week after the last one" if previous else "less than a week after you joined"
            out.append({"due": due.isoformat(), "skipped": True, "why": why})
            continue
        out.append(
            {
                "due": due.isoformat(),
                "local": due.astimezone(rule.zone).strftime("%a %d %b %Y, %H:%M"),
                "days": window.days,
                "kind": kind_for(rule, number),
                "note": f"covers {window.days // 7} weeks" if window.days >= 20 else None,
            }
        )
        previous = due
        number += 1
        if sum(1 for x in out if not x.get("skipped")) == 4:
            break
    return out
