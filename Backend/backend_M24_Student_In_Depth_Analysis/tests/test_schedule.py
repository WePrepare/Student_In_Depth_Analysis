"""The schedule (spec §6.1, AC-24.1): occurrences, windows, editions, the 21-day trap."""

from datetime import UTC, date, datetime, time, timedelta

import pytest

from backend_M24_Student_In_Depth_Analysis import schedule
from backend_M24_Student_In_Depth_Analysis.schedule import Rule, ScheduleError

DEFAULT = Rule(
    rule="FREQ=MONTHLY;BYDAY=2MO,4MO", dtstart=date(2026, 11, 1), at=time(7, 30), tz="Asia/Kolkata"
)


def _occurrences(rule: Rule, start: datetime, n: int) -> list[datetime]:
    return schedule.next_dues(rule, start, n)


def test_the_default_is_the_2nd_and_4th_monday_at_0730_india_time():
    got = _occurrences(DEFAULT, datetime(2026, 11, 1, tzinfo=UTC), 6)
    local = [d.astimezone(DEFAULT.zone).strftime("%a %d %b %Y %H:%M") for d in got]
    # verified with dateutil on 2026-12-03, and written into the spec (§6.1.1)
    assert local == [
        "Mon 09 Nov 2026 07:30",
        "Mon 23 Nov 2026 07:30",
        "Mon 14 Dec 2026 07:30",
        "Mon 28 Dec 2026 07:30",
        "Mon 11 Jan 2027 07:30",
        "Mon 25 Jan 2027 07:30",
    ]
    assert got[0] == datetime(2026, 11, 9, 2, 0, tzinfo=UTC)  # 07:30 IST is 02:00 UTC


def test_2nd_and_4th_is_not_every_14_days_a_fifth_monday_month_gives_21():
    got = _occurrences(DEFAULT, datetime(2026, 11, 1, tzinfo=UTC), 8)
    gaps = [(b - a).days for a, b in zip(got, got[1:], strict=False)]
    assert gaps == [14, 21, 14, 14, 14, 14, 14]


def test_a_21_day_window_divides_its_rates_by_three_weeks():
    w = schedule.window_for(
        datetime(2026, 12, 14, 2, tzinfo=UTC), datetime(2026, 11, 23, 2, tzinfo=UTC), None
    )
    assert w.days == 21 and w.weeks == 3


def test_every_14_days_keeps_its_phase_from_the_start_date():
    rule = Rule(
        rule="FREQ=WEEKLY;INTERVAL=2;BYDAY=TH", dtstart=date(2026, 12, 3), at=time(7, 30), tz="Asia/Kolkata"
    )
    got = _occurrences(rule, datetime(2026, 12, 1, tzinfo=UTC), 4)
    assert [d.astimezone(rule.zone).date().isoformat() for d in got] == [
        "2026-12-03",
        "2026-12-17",
        "2026-12-31",
        "2027-01-14",
    ]


@pytest.mark.parametrize(
    "rule",
    [
        "FREQ=MONTHLY;BYDAY=1MO,4MO",
        "FREQ=MONTHLY;BYDAY=2MO,4TU",
        "FREQ=WEEKLY;INTERVAL=1;BYDAY=MO",
        "FREQ=DAILY",
        "FREQ=MONTHLY;BYDAY=2MO",
    ],
)
def test_only_the_two_offered_shapes_are_accepted(rule):
    with pytest.raises(ScheduleError):
        schedule.validate(rule)


@pytest.mark.parametrize(
    "rule",
    ["FREQ=MONTHLY;BYDAY=1WE,3WE", "RRULE:FREQ=MONTHLY;BYDAY=2SU,4SU", "freq=weekly;interval=2;byday=fr"],
)
def test_any_weekday_and_either_pair_is_fine(rule):
    assert schedule.validate(rule).startswith("FREQ=")


def test_a_window_under_a_week_is_skipped_and_over_five_weeks_is_capped():
    due = datetime(2027, 1, 11, 2, tzinfo=UTC)
    assert schedule.window_for(due, due - timedelta(days=5), None) is None
    long = schedule.window_for(due, due - timedelta(days=60), None)
    assert long.days == 35 and long.catches_up


def test_the_first_window_starts_when_the_student_joined_capped_at_35_days():
    due = datetime(2027, 1, 11, 2, tzinfo=UTC)
    assert schedule.window_for(due, None, due - timedelta(days=20)).days == 20
    assert schedule.window_for(due, None, due - timedelta(days=90)).days == 35
    assert schedule.window_for(due, None, None).days == 14


def test_every_second_issue_is_monthly_unless_monthly_is_off():
    assert [schedule.kind_for(DEFAULT, n) for n in (1, 2, 3, 4)] == [
        "fortnight",
        "monthly",
        "fortnight",
        "monthly",
    ]
    off = Rule(**{**DEFAULT.__dict__, "monthly": False})
    assert {schedule.kind_for(off, n) for n in range(1, 6)} == {"fortnight"}


def test_after_downtime_the_latest_due_is_found_from_the_rule_not_a_queue():
    assert schedule.latest_due(DEFAULT, datetime(2026, 12, 31, tzinfo=UTC)) == datetime(
        2026, 12, 28, 2, tzinfo=UTC
    )
    assert schedule.latest_due(DEFAULT, datetime(2026, 12, 28, 1, 59, tzinfo=UTC)) == datetime(
        2026, 12, 14, 2, tzinfo=UTC
    )


def test_the_preview_says_when_a_report_covers_three_weeks():
    got = schedule.preview(
        DEFAULT, datetime(2026, 11, 24, tzinfo=UTC), datetime(2026, 11, 23, 2, tzinfo=UTC), 3
    )
    assert got[0]["days"] == 21 and got[0]["note"] == "covers 3 weeks"
    assert [g["kind"] for g in got] == ["fortnight", "monthly", "fortnight", "monthly"]


def test_describe_says_the_rule_in_words():
    assert schedule.describe(DEFAULT) == "the 2nd and 4th Monday of each month, at 07:30"
