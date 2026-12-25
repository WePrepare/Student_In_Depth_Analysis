"""Golden students. Each is Varun's recorded responses (the producers' real shapes) with values changed inside
those shapes, never a new field. Shapes the recording had empty were read from the producers' code:
M04 bottleneck items (`service.bottlenecks`: concept_id, name, domain, blocks, weighted_blocks, theta, se,
n_direct) and M17 trend segments (`compare.trend`: {"version", "values"}).

"Meera" is a steady student two weeks before her second report: a fortnight with real evidence, one topic
that keeps breaking and blocks four others, a plan behind its deadline.
"""

from __future__ import annotations

import copy
import hashlib
from datetime import UTC, datetime

from .fixture_reader import load

#: The issue Meera's fortnight report is for: Mon 28 Dec 2026, 07:30 India time (02:00 UTC).
DUE = datetime(2026, 12, 28, 2, 0, tzinfo=UTC)
PREVIOUS_DUE = datetime(2026, 12, 14, 2, 0, tzinfo=UTC)


def _concept(
    template: dict, cid: str, name: str, domain: str, state: str, label: str, n: int, at: str, theta: float
) -> dict:
    c = copy.deepcopy(template)
    c.update(
        concept_id=f"concept:{cid}",
        name=name,
        domain=domain,
        state=state,
        label=label,
        n_direct=n,
        last_evidence_at=at,
        theta=theta,
        stale=False,
        retest_queued=False,
        blocks=None,
        mastery_p=None,
    )
    return c


def meera() -> dict:
    mastery = load("m04_mastery")
    t = mastery["measured"][0]
    rows = [
        ("arrays", "Arrays", "dsa", "strong", "strong", 6, "2026-12-22T10:00:00", 1.6),
        ("hashing", "Hashing", "dsa", "adequate", "solid", 4, "2026-12-22T10:10:00", 0.9),
        ("recursion", "Recursion", "dsa", "weak", "needs work", 3, "2026-12-26T09:30:00", -0.8),
        ("trees", "Trees", "dsa", "weak", "needs work", 2, "2026-12-19T11:00:00", -0.4),
        (
            "dynamic_programming",
            "Dynamic Programming",
            "dsa",
            "emerging",
            "just started",
            1,
            "2026-12-26T09:50:00",
            0.0,
        ),
        ("sql_joins", "SQL Joins", "cs_core", "strong", "strong", 5, "2026-12-17T12:00:00", 1.4),
        (
            "database_indexing",
            "Database Indexing",
            "cs_core",
            "adequate",
            "solid",
            3,
            "2026-12-17T12:20:00",
            0.8,
        ),
        (
            "process_vs_thread",
            "Processes and Threads",
            "cs_core",
            "emerging",
            "just started",
            1,
            "2026-12-15T16:00:00",
            0.1,
        ),
        ("deadlocks", "Deadlocks", "cs_core", "weak", "needs work", 2, "2026-12-15T16:20:00", -0.5),
        (
            "active_listening",
            "Listening to the Question",
            "communication",
            "adequate",
            "solid",
            3,
            "2026-12-22T10:30:00",
            0.7,
        ),
        (
            "structured_answers",
            "Structuring an Answer",
            "communication",
            "emerging",
            "just started",
            2,
            "2026-12-19T11:30:00",
            0.2,
        ),
        (
            "star_method",
            "Telling a Story with STAR",
            "behavioural",
            "adequate",
            "solid",
            3,
            "2026-12-19T11:40:00",
            0.7,
        ),
        (
            "caching_strategies",
            "Caching Strategies",
            "system_design",
            "emerging",
            "just started",
            1,
            "2026-12-26T10:10:00",
            0.0,
        ),
    ]
    mastery["measured"] = [_concept(t, *r) for r in rows]
    mastery["totals"]["measured"] = len(rows)

    trajectory = load("m04_trajectory")
    p0 = trajectory["series"][0]["points"][0]

    def series(cid: str, name: str, points: list[tuple[str, float]]) -> dict:
        return {
            "concept_id": f"concept:{cid}",
            "name": name,
            "points": [{**p0, "observed_at": at, "theta": th, "se": 0.6} for at, th in points],
        }

    trajectory["series"] = [
        series(
            "hashing",
            "Hashing",
            [("2026-12-03T10:00:00", -0.6), ("2026-12-09T10:00:00", 0.1), ("2026-12-22T10:10:00", 0.9)],
        ),
        series(
            "recursion",
            "Recursion",
            [("2026-12-05T10:00:00", -0.7), ("2026-12-19T11:10:00", -0.8), ("2026-12-26T09:30:00", -0.8)],
        ),
        series(
            "arrays",
            "Arrays",
            [("2026-12-01T10:00:00", 1.2), ("2026-12-15T10:00:00", 1.5), ("2026-12-22T10:00:00", 1.6)],
        ),
        series("dynamic_programming", "Dynamic Programming", [("2026-12-26T09:50:00", 0.0)]),
        series("caching_strategies", "Caching Strategies", [("2026-12-26T10:10:00", 0.0)]),
    ]

    bottlenecks = {
        "bottlenecks": [
            {
                "concept_id": "concept:recursion",
                "name": "Recursion",
                "domain": "dsa",
                "blocks": 4,
                "weighted_blocks": 2.6,
                "theta": -0.8,
                "se": 0.5,
                "n_direct": 3,
            }
        ],
        "reason": None,
    }

    s0 = load("m06_sessions")[0]
    ends = [
        "2026-12-15T16:30:00",
        "2026-12-17T12:40:00",
        "2026-12-19T11:50:00",
        "2026-12-22T10:40:00",
        "2026-12-26T10:20:00",
    ]
    sessions = [
        {
            **s0,
            "id": f"00000000-0000-4000-8000-00000000000{i}",
            "mode": "mock",
            "status": "ended",
            "requested_minutes": 30,
            "started_at": e,
            "ended_at": e,
        }
        for i, e in enumerate(ends, 1)
    ]
    sessions.append(
        {
            **s0,
            "id": "00000000-0000-4000-8000-0000000000aa",
            "status": "ended",
            "started_at": "2026-12-08T10:00:00",
            "ended_at": "2026-12-08T10:25:00",
        }
    )

    rep_t = load("m06_report_2")
    q_t = rep_t["questions"][0]

    def question(text: str, depth: int, broke: int | None, answers: list[tuple[int, str, str]]) -> dict:
        q = copy.deepcopy(q_t)
        exchanges = []
        for d, role, words in answers:
            exchanges.append(
                {
                    "role": role,
                    "text": words,
                    "move": None,
                    "depth": d,
                    "turn_id": "t-" + hashlib.md5(f"{text}|{d}|{role}".encode()).hexdigest()[:10],
                    "retry": False,
                    "unsure": [],
                }
            )
        q.update(
            question=text,
            depth_reached=depth,
            break_depth=broke,
            exchanges=exchanges,
            scored=True,
            scoring_status="scored",
        )
        return q

    def report(
        sid: str, ended: str, minutes: float, qs: list[dict], held: list[str], gaps: list[str]
    ) -> dict:
        r = copy.deepcopy(rep_t)
        r.update(
            session_id=sid,
            mode="mock",
            status="ended",
            ended_at=ended,
            started_at=ended,
            minutes_used=minutes,
            questions=qs,
        )
        r["summary"] = {**r["summary"], "held": held, "gaps": gaps}
        return r

    i_ = "interviewer"
    c_ = "candidate"
    reports = {
        sessions[0]["id"]: report(
            sessions[0]["id"],
            ends[0],
            24,
            [
                question(
                    "When do two threads deadlock?",
                    2,
                    2,
                    [
                        (0, i_, "q"),
                        (
                            0,
                            c_,
                            "When each holds a lock the other one is waiting for, so neither can move on.",
                        ),
                        (1, c_, "You can avoid it by always taking the locks in the same order."),
                        (2, c_, "Then the OS just picks one and kills it, I think?"),
                    ],
                ),
                question(
                    "Explain an index on a large table.",
                    1,
                    None,
                    [
                        (
                            0,
                            c_,
                            "An index is a sorted structure, usually a B-tree, that lets a lookup skip the full scan.",
                        ),
                        (1, c_, "Writes get slower because every insert also updates the index."),
                    ],
                ),
            ],
            ["database indexing"],
            ["deadlock recovery"],
        ),
        sessions[1]["id"]: report(
            sessions[1]["id"],
            ends[1],
            28,
            [
                question(
                    "Write a join that finds customers with no orders.",
                    2,
                    None,
                    [
                        (
                            0,
                            c_,
                            "A left join from customers to orders, keeping the rows where the order id is null.",
                        ),
                        (1, c_, "Not exists works too and is often clearer to the planner."),
                        (2, c_, "With an index on the customer id in orders both are fast."),
                    ],
                ),
            ],
            ["SQL joins"],
            [],
        ),
        sessions[2]["id"]: report(
            sessions[2]["id"],
            ends[2],
            26,
            [
                question(
                    "Find the height of a binary tree.",
                    2,
                    1,
                    [
                        (0, c_, "Recursively, one plus the larger of the two subtree heights."),
                        (1, c_, "Then… um. I think it just returns null at the leaf?"),
                    ],
                ),
                question(
                    "Tell me about a time you disagreed with a teammate.",
                    1,
                    None,
                    [
                        (
                            0,
                            c_,
                            "In our project the cache design split us; I proposed per-tenant keys and we tested both.",
                        ),
                        (1, c_, "The test settled it, and I learned to bring data, not opinions."),
                    ],
                ),
            ],
            ["telling a story with STAR"],
            ["recursion base cases"],
        ),
        sessions[3]["id"]: report(
            sessions[3]["id"],
            ends[3],
            31,
            [
                question(
                    "How does a hash map handle collisions?",
                    3,
                    None,
                    [
                        (0, c_, "With chaining, colliding keys go in a list at the same bucket."),
                        (1, c_, "Java turns a long chain into a balanced tree after eight entries."),
                        (2, c_, "Open addressing probes for the next free slot instead."),
                        (
                            3,
                            c_,
                            "Resizing doubles the table and rehashes, so the load factor stays under 0.75.",
                        ),
                    ],
                ),
                question(
                    "Reverse a linked list.",
                    1,
                    None,
                    [
                        (0, c_, "Walk it once, pointing each node back at the previous one."),
                        (1, c_, "Three pointers: previous, current and next."),
                    ],
                ),
            ],
            ["hashing internals"],
            [],
        ),
        sessions[4]["id"]: report(
            sessions[4]["id"],
            ends[4],
            29,
            [
                question(
                    "Count the ways to climb n stairs.",
                    2,
                    1,
                    [
                        (0, c_, "Recursively, ways of n minus one plus ways of n minus two."),
                        (1, c_, "The base case is… zero stairs has zero ways? Or one?"),
                    ],
                ),
                question(
                    "What would you cache in a feed service?",
                    1,
                    None,
                    [
                        (0, c_, "The rendered top of the feed per user, with a short expiry."),
                        (1, c_, "Invalidate on a new post from someone they follow."),
                    ],
                ),
            ],
            [],
            ["recursion base cases"],
        ),
    }
    transcripts = {}
    for sid, rep in reports.items():
        turns = []
        for q in rep["questions"]:
            cid = (
                "concept:recursion"
                if "tree" in q["question"] or "stairs" in q["question"]
                else "concept:sql_joins"
                if "join" in q["question"]
                else "concept:hashing"
                if "hash" in q["question"]
                else None
            )
            for ex in q["exchanges"]:
                turns.append(
                    {
                        "turn_id": ex["turn_id"],
                        "turn_index": len(turns),
                        "segment_index": 0,
                        "role": ex["role"],
                        "text": ex["text"],
                        "question_text": q["question"],
                        "modality": "voice",
                        "question_id": "q",
                        "question_source": "bank",
                        "rubric_round_type": None,
                        "concept_id": cid,
                        "probe_depth": ex["depth"],
                        "probe_move": None,
                        "hint_level_used": 0,
                        "deliberately_false": False,
                        "retry": False,
                        "skipped": False,
                        "replaced": False,
                    }
                )
        transcripts[sid] = turns

    card = load("m17_card")
    card["answers"] = {**card["answers"], "spoken": 14}
    card["drills_done"] = 4
    trends = {}
    for m, values in (
        ("fillers_per_100w", [9.2, 8.1, 6.7, 5.4, 5.0]),
        ("pace_wpm", [128.0, 134.0, 139.0, 141.0, 143.0]),
        ("time_to_first_word_ms", [2600.0, 2200.0, 1900.0, 1500.0, 1200.0]),
    ):
        tr = load(f"m17_trend_{m}")
        tr["segments"] = [{"version": "1", "values": values}]
        tr["answers"] = 14
        trends[f"m17_trend_{m}"] = tr

    plan = load("m22_goal_plan")
    plan["pace"] = {
        **plan["pace"],
        "measured_hours_per_week": 5.2,
        "done_hours": 18.0,
        "remaining_hours": 520.0,
        "projected_finish": "2028-12-01",
        "weeks_late": 91.0,
        "needed_hours_per_week": 56.0,
    }
    plan["projects"] = {
        **(plan.get("projects") or {}),
        "shown": ["api_design"],
        "missing": ["authentication", "message_queues"],
    }

    previews = {}
    for role, readiness in (
        ("backend", (34.0, 21.0, 9.0, 4.0, 66.0)),
        ("data_analyst", (41.0, 30.0, 8.0, 0.0, 62.0)),
    ):
        pv = load(f"m22_preview_{role}")
        score, dem, prog, claimed, un = readiness
        pv["readiness"] = {
            **pv["readiness"],
            "score": score,
            "demonstrated": dem,
            "in_progress": prog,
            "claimed": claimed,
            "unassessed": un,
        }
        previews[f"m22_preview_{role}"] = pv
    previews["m22_preview_software_engineer"] = {
        **copy.deepcopy(previews["m22_preview_backend"]),
        "role": "Software Engineer (SDE)",
    }
    previews["m22_preview_software_engineer"]["readiness"].update(
        score=38.0, demonstrated=26.0, in_progress=10.0, claimed=2.0, unassessed=62.0
    )

    # The goal's page and its preview are the same calculation, so the sample must agree with itself.
    context = load("m22_context")
    context["goals"][0]["readiness"] = 34.0

    profile = {**load("m04_profile"), "display_name": "Meera", "onboarded_at": "2026-11-20T09:00:00"}
    out = {
        "m04_profile": profile,
        "m04_mastery": mastery,
        "m04_trajectory": trajectory,
        "m04_bottlenecks": bottlenecks,
        "m06_sessions": sessions,
        "m17_card": card,
        "m22_context": context,
        "m22_goal_plan": plan,
        **trends,
        **previews,
    }
    for sid, rep in reports.items():
        out[f"m06_report_{sid}"] = rep
        out[f"m06_transcript_{sid}"] = transcripts[sid]
    return out
