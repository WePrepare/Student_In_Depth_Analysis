# M24 — Student In-Depth Analysis

**The Fortnight Report and the Monthly Report.** Every second week, on a day each student chooses (by
default the **2nd and 4th Monday, 07:30 India time**), this module reads everything the platform has learned
about the student in that window and writes a designed PDF:

- **Page 1 · How am I going?** One headline sentence, the fortnight in four numbers, what was earned (cited),
  **one** hard truth with the way through, and eight attributes in Core's own mastery states.
- **Page 2 · What is behind it?** Earned strengths with the student's own words, where it breaks (and what each
  break blocks), the topics marked most recently, how far answers held under follow-up, the one line that cost
  the most, how the student sounded over time.
- **Page 3 · Where to next?** The roles their evidence fits today (M22's readiness, never a guess), one primary
  action with a link that starts it, what they said they'd do last time, and a closing note that names the
  bar and says why they can reach it, signed **— WePrepare**.

Every second report is the **Monthly edition** (6 pages: *your month in numbers*, then the fortnight, *your
month*, the detail, *your direction*, the plan). A fortnight with too little to say is a 2-page **light**
edition, never three padded pages; a fortnight with nothing new has no PDF, only a note.

The spec is [`plan_in_depth/M24_Student_In_Depth_Analysis.md`](plan_in_depth/M24_Student_In_Depth_Analysis.md);
what is done and what is left is in [`plan_in_depth/M24_Student_In_Depth_Analysis_TODO.md`](plan_in_depth/M24_Student_In_Depth_Analysis_TODO.md).

## The rules it keeps

- **It reads, it never writes evidence.** Mastery states are Core's (`ai_core.mastery`), readiness and pace are
  M22's, habits are M17's. A second implementation would drift and the report would disagree with the page it
  links to.
- **Every number is a fact with its evidence** (Rule 3). A filter checks every sentence: a number no fact
  holds fails the tests.
- **Not measured is never 0** (Rule 2): a hatched bar and the words "not measured".
- **Wins first, one reality, a way through.** Setbacks weigh 2–3× more than progress (Amabile), so the report
  never opens with one.
- **Who can read it** (the user's decision, 2026-12-03): the student; **admins**, with a reason, every open
  shown in the student's access log; a placement officer only when the student shares. Every report says so.

## Run it

```
cd Backend
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m uvicorn backend_M24_Student_In_Depth_Analysis.app:app --port 8124
```

or `start_analysis.bat` (`-Check` to verify prerequisites). It reads M04, M06, M10, M17, M20 and M22 and
notifies through M21; each is optional (`/v1/deps` names what is missing). Set `M24_TICK=off` to stop the
in-process schedule (there is no platform scheduler yet, THINGS_TO_ADD A2).

A report now, for a student (dev identity headers):

```
curl -X POST -H "X-Role: student" -H "X-Candidate-Id: <id>" http://127.0.0.1:8124/v1/analysis/candidates/<id>/compose
curl -H "X-Role: student" -H "X-Candidate-Id: <id>" http://127.0.0.1:8124/v1/analysis/reports/<issue>.pdf -o report.pdf
```

## Check it

```
cd Backend
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m ruff check . && .venv\Scripts\python -m ruff format --check .
```

The tests read responses **recorded from the running modules** (`tests/fixtures/`, Varun, 2026-12-03) and a
golden student built inside those same shapes (`tests/golden.py`): never an invented shape.

## API (`/v1/analysis`)

| Route | Who |
|---|---|
| `GET /candidates/{id}/reports` | the student; admin with `?reason=`; a placement officer the student shared with |
| `GET /reports/{id}` · `GET /reports/{id}.pdf` | same |
| `POST /candidates/{id}/compose` | the student or an admin: a report now |
| `GET` · `PUT /candidates/{id}/schedule` | the student or an admin |
| `POST /reports/{id}/commitments` · `POST /reports/{id}/feedback` | the student |
| `POST /candidates/{id}/shares` · `DELETE …/shares/{grantee}` · `GET …/access` | the student |
| `DELETE /candidates/{id}/reports` | the student (erasure) |
| `POST /tick` | the platform (service header) |
| `GET /health` · `GET /v1/deps` · `GET /status` | ops |
