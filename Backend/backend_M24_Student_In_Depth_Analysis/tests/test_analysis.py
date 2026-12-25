"""The analysis and its words (spec §6.3–6.4), on Varun's recorded data and on the golden student."""

import copy
from datetime import UTC, datetime, timedelta

from backend_M24_Student_In_Depth_Analysis import analysis, phrasing, schedule
from backend_M24_Student_In_Depth_Analysis.collect import collect
from backend_M24_Student_In_Depth_Analysis.tests import golden
from backend_M24_Student_In_Depth_Analysis.tests.fixture_reader import VARUN, FixtureReader, load

VARUN_DUE = datetime(2026, 11, 23, 2, 0, tzinfo=UTC)


def varun(reader=None, **kw):  # noqa: ANN001, ANN201
    window = schedule.window_for(VARUN_DUE, None, datetime(2026, 11, 14, tzinfo=UTC))
    doc = analysis.analyse(
        collect(reader or FixtureReader(), VARUN, window), issue_no=1, kind="fortnight", now=VARUN_DUE, **kw
    )
    return phrasing.phrase(doc, seed="test")


def meera(kind="fortnight", previous=None, overrides=None):  # noqa: ANN001, ANN201
    o = golden.meera()
    o.update(overrides or {})
    window = schedule.window_for(golden.DUE, golden.PREVIOUS_DUE, None)
    doc = analysis.analyse(
        collect(FixtureReader(o), "meera", window),
        issue_no=2 if kind == "monthly" else 3,
        kind=kind,
        previous=previous or [],
        now=golden.DUE,
    )
    return phrasing.phrase(doc, seed="test")


def _all_text(doc: dict) -> list[str]:
    t = doc["text"]
    out = [v for v in t.values() if isinstance(v, str)]
    out += (
        [w["text"] for w in doc["wins"]]
        + [a["title"] for a in doc["actions"]]
        + [a.get("note") or "" for a in doc["attributes"]]
    )
    return out


# ── Varun, as recorded ──────────────────────────────────────────────────────────────────────────


def test_varun_is_a_light_edition_because_nothing_repeated_enough_for_page_2():
    doc = varun()
    assert doc["activity"]["sessions"] == 7
    assert doc["edition"] == "light"
    assert "Nothing repeated often enough" in doc["text"]["light_note"]


def test_varun_wins_are_earned_and_cited():
    doc = varun()
    texts = [w["text"] for w in doc["wins"]]
    assert "Held your answer on hashing internals when it was probed" in texts
    for w in doc["wins"]:
        assert doc["facts"][w["fact"]]["evidence"], w


def test_varun_reality_is_his_plan_behind_its_deadline_in_m22s_own_numbers():
    doc = varun()
    assert doc["reality"]["kind"] == "deadline_gap"
    assert (
        doc["facts"]["reality.needed_hours"]["value"]
        == load("m22_goal_plan")["pace"]["needed_hours_per_week"]
    )
    assert "45.1 hours a week" in doc["text"]["reality"]


def test_not_measured_is_never_zero():
    doc = varun()
    off = {a["id"]: a for a in doc["attributes"] if a["not_measured"]}
    assert {"aptitude", "group_presence", "project_depth"} <= set(off)
    for a in off.values():
        assert a["segments"] == [] and a["note"].startswith("not measured")


def test_every_number_in_every_sentence_is_a_fact():
    for doc in (varun(), meera(), meera("monthly")):
        for sentence in _all_text(doc):
            assert phrasing.check(sentence, doc) == [], sentence


def test_the_filter_catches_an_invented_number_and_unearned_praise():
    doc = varun()
    assert phrasing.check("You are in the top 17% of your batch.", doc)
    assert phrasing.check("Great job this fortnight!", doc)


def test_a_module_that_is_down_narrows_the_report_and_is_named():
    doc = varun(FixtureReader(down={"M06"}))
    assert doc["sources"]["M06"] == "missing"
    assert "your interviews" in doc["text"]["method"]
    assert not any(w["kind"] == "held" for w in doc["wins"])


def test_without_m04_nothing_reads_as_zero():
    doc = varun(FixtureReader(down={"M04"}))
    for a in doc["attributes"]:
        if a["id"] in ("technical", "problem_solving", "aptitude", "communication"):
            assert a["not_measured"], a


# ── the golden student ──────────────────────────────────────────────────────────────────────────


def test_meera_is_a_full_edition_with_earned_strengths():
    doc = meera()
    assert doc["edition"] == "full"
    assert [s["name"] for s in doc["strengths"]] == ["Arrays", "SQL Joins", "Hashing"]
    for s in doc["strengths"]:
        assert s["observations"] >= analysis.STRENGTH_MIN_DIRECT


def test_the_first_break_point_blocks_most_and_quotes_where_it_broke():
    doc = meera()
    first = doc["breaks"][0]
    assert first["name"] == "Recursion" and first["blocks"] == 4
    assert "zero stairs" in first["quote"]["quote"]


def test_an_m06_gap_naming_a_listed_concept_is_not_a_second_break():
    names = [b["name"].lower() for b in meera()["breaks"]]
    assert "deadlocks" in names and "deadlock recovery" not in names


def test_where_it_drops_names_the_biggest_fall_and_ignores_tiny_buckets():
    panel = meera()["drops"][0]
    assert panel["cliff"] == "2nd follow-up"
    assert all(b["n"] >= 3 for b in panel["buckets"])


def test_one_reality_at_most_three_actions_one_primary_never_two_of_a_kind():
    doc = meera()
    assert doc["reality"]["kind"] == "deadline_gap"
    assert len(doc["actions"]) <= 3
    assert sum(a["primary"] for a in doc["actions"]) == 1
    assert len({a["kind"] for a in doc["actions"]}) == len(doc["actions"])
    assert doc["actions"][0]["kind"] == "plan"  # aimed at the reality


def test_a_plateau_is_the_reality_when_no_deadline_presses():
    plan = golden.meera()["m22_goal_plan"]
    plan["pace"]["status"] = "on_track"
    previous = [{"breaks": [{"name": "Recursion"}], "activity": {"per_week": 2.5}}] * 2
    doc = meera(previous=previous, overrides={"m22_goal_plan": plan})
    assert doc["reality"]["kind"] == "plateau" and doc["reality"]["concept"] == "Recursion"


def test_inactivity_is_measured_against_the_student_not_anyone_else():
    plan = golden.meera()["m22_goal_plan"]
    plan["pace"]["status"] = "on_track"
    sessions = golden.meera()["m06_sessions"][:1]
    previous = [{"breaks": [], "activity": {"per_week": 4.0}}] * 2
    doc = meera(previous=previous, overrides={"m22_goal_plan": plan, "m06_sessions": sessions})
    assert doc["reality"]["kind"] == "inactivity"


def test_the_closing_note_names_the_bar_gives_a_cited_reason_and_is_signed_weprepare():
    doc = meera()
    assert "Backend Developer interview" in doc["text"]["closing"]
    assert "because you held your answer on" in doc["text"]["closing"]
    assert doc["text"]["signature"] == "WePrepare"


def test_the_monthly_numbers_leave_out_zeros_and_compare_with_no_one():
    doc = meera("monthly")
    assert doc["monthly"]["numbers"] and all(n["value"] for n in doc["monthly"]["numbers"])
    assert doc["monthly"]["biggest_move"]["name"] == "Hashing"
    assert doc["monthly"]["stuck"]["name"] == "Recursion"


def test_comparisons_are_within_one_analysis_version():
    doc = meera(
        previous=[
            {
                "attributes": [{"id": "problem_solving", "solid": 1, "not_measured": False}],
                "activity": {"per_week": 1},
            }
        ]
    )
    ps = next(a for a in doc["attributes"] if a["id"] == "problem_solving")
    assert ps["delta_solid"] == ps["solid"] - 1


def test_rates_are_per_week_whatever_the_window_length():
    o = golden.meera()
    window = schedule.Window(start=golden.DUE - timedelta(days=21), end=golden.DUE)
    doc = analysis.analyse(
        collect(FixtureReader(o), "meera", window), issue_no=3, kind="fortnight", now=golden.DUE
    )
    assert doc["activity"]["per_week"] == round(doc["activity"]["sessions"] / 3, 2)
    assert copy.deepcopy(doc)["window"]["days"] == 21


def test_the_latest_interview_decides_a_topic_that_broke_then_held_is_a_comeback():
    o = golden.meera()
    first, later = o["m06_sessions"][0]["id"], o["m06_sessions"][3]["id"]
    o[f"m06_report_{first}"]["summary"]["gaps"] = ["hashing internals: misunderstands load factor impact"]
    window = schedule.window_for(golden.DUE, golden.PREVIOUS_DUE, None)
    doc = phrasing.phrase(
        analysis.analyse(
            collect(FixtureReader(o), "meera", window), issue_no=3, kind="fortnight", now=golden.DUE
        ),
        seed="t",
    )
    assert "Came back on hashing internals" in " ".join(w["text"] for w in doc["wins"])
    assert "hashing internals" not in [b["name"].lower() for b in doc["breaks"]]
    assert later


def test_a_topic_that_held_then_broke_is_a_break_not_a_win():
    o = golden.meera()
    last = o["m06_sessions"][4]["id"]
    o[f"m06_report_{last}"]["summary"]["gaps"] = ["hashing internals: lost it on resizing"]
    window = schedule.window_for(golden.DUE, golden.PREVIOUS_DUE, None)
    doc = phrasing.phrase(
        analysis.analyse(
            collect(FixtureReader(o), "meera", window), issue_no=3, kind="fortnight", now=golden.DUE
        ),
        seed="t",
    )
    assert not any("hashing internals" in w["text"] for w in doc["wins"])
