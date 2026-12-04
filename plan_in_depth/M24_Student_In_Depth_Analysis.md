# M24 — Student In-Depth Analysis (the Fortnight Report and the Monthly Report)

> **Phase:** 4 · **Owner:** TBD · **Repo:** `Student_In_Depth_Analysis` (to create) · **Ports:** 8124 / 5224 (the
> PORTS.txt formula) · **API noun:** `analysis` · **Shell page:** `/reports` (Progress section)
> **Reads (never writes evidence):** M04, M06, M13, M10, M14, M16, M17, M20, M22, M03, M01, M02, M15, M18 (exclusions
> only) · **Delivers through:** M21 Rovix (the notification), the shell (Today card, `/reports`) · **Hands to:** M16
> (the action the student commits to)
> **Drafted 2026-12-03** from a read of the shipped platform (every route and field named here was checked in the code
> that day) and of the periodic reports people already trust (§16). Illustrations use Varun, the demo student; their
> numbers are examples, not data.

---

## 1. In one paragraph

Every other module reports on one session. This one steps back. Every second week, on a day the student
chooses (by default the 2nd and 4th Monday of the month, at 07:30), it reads everything the platform has learned about
the student in that window: interviews, coding, aptitude sections, group discussions, vivas, drills, the goal's
roadmap and the resume's claims. From that it writes a **three-page report**: how the fortnight went, what is really
behind it, and where to go next. That includes the roles the student's evidence fits today. Every second report is the
**Monthly edition**, which adds three pages: the month in numbers (made to be shared), the trend, and the direction. It is delivered as a notification, a card on Today and a designed PDF,
and every quote, number and action links back into the platform. It is written to do two things at once that most reports
do one of: **show the reality without softening it, and leave the student wanting to act.** It does that with rules,
not adjectives: praise only what was earned and cite it, name one hard truth and pair it with a way through, hold a
high bar and say why the student can reach it. It computes nothing a module already owns; it reads, compares across
time, decides what matters most, and says it well.

---

## 2. Reverse-thinking: the user

### 2.1 Who reads it, and when

**The student**, on a Monday morning, from a notification on their phone, usually opening it properly later on a
laptop. They give it **three minutes**. In the first **ten seconds** (M19 §2.1's rule, kept) they must know: *was this
fortnight good, what is the one thing, and what do I do now.* Page 1 is built for those ten seconds; pages 2 and 3 are for
the three minutes; the links are for the evening they decide to act.

Secondary readers, **only if the student shares** (§2.9): their M16 mentor persona and a placement officer.

### 2.2 The emotional arc the report is designed for

| Moment | What they feel | What the report does |
|---|---|---|
| Opening | Mild dread ("another report card") | Leads with **what they did and what it earned**, in their own numbers (Amabile: progress is the strongest motivator, §16) |
| Page 1 | Recognition ("that's me") | One headline sentence that is specific to *this* fortnight, never a template a classmate also got |
| The reality box | A sting | **One** hard truth, stated plainly, with its evidence, never two, never buried, never softened into "areas of opportunity" |
| Page 2 | Understanding ("oh, *that's* why") | The pattern behind the scores: where it drops, what blocks what, the one line that cost the most |
| Page 3 | Resolve | One primary action with a time cost and a link that starts it; roles within reach; a closing note with a high bar and a reason to believe |

Setbacks weigh two to three times as much as progress (Amabile & Kramer, §16). So the order is fixed: **wins, then
reality, then the way through**, and the reality box is never the first thing on the page.

### 2.3 The notification and the Today card

Rovix notification (M21 `POST /notify`, §6.6), 07:30 on the scheduled day:

```
  Your fortnight report is ready
  You held your ground under push-back for the first time. One thing is in the way of the Zoho drive.
                                                                              [ Read it — 3 min ]
```

The body is the report's own headline sentence (§6.4), never "Your report is ready!" on its own. On Today, for seven
days:

```
┌──────────────────────────────────────────────────────────────────┐
│  FORTNIGHT REPORT · 28 Dec – 10 Jan                    Issue 4   │
│  You held your ground under push-back for the first time.        │
│  One thing is in the way of the Zoho drive.                      │
│                                                                  │
│  This fortnight's one thing:  Recursion on trees — 40 min drill  │
│  [ Open the report ]   [ Start the drill ]   [ PDF ]             │
└──────────────────────────────────────────────────────────────────┘
```

### 2.4 The Fortnight Report, page by page (A4, PDF and web)

The three pages answer Hattie & Timperley's three feedback questions (§16), one per page: **How am I going? What is
behind it? Where to next?** Each page has its own typographic rhythm (§6.5): page 1 is a poster, page 2 is an
analyst's page, and page 3 is a plan.

**Page 1 — How am I going? (the fortnight at a glance)**

```
┌──────────────────────────────────────────────────────────────────────────┐
│ WEPREPARE · FORTNIGHT REPORT          Varun · Issue 4 · 28 Dec – 10 Jan  │  ← masthead, Inter 8 pt caps
│                                                                          │
│ You held your ground under push-back                                     │  ← headline, Lora 34 pt
│ for the first time — and recursion                                       │
│ is the one thing left in the way.                                        │
│                                                                          │
│ Your goal: Software Engineer (SDE) · Zoho drive in 18 days               │  ← Inter 10.5 pt
│ ──────────────────────────────────────────────────────────────────────── │
│   6            142           3              9 of 14                      │  ← hero numerals, Inter 52 pt
│ sessions     minutes       concepts       days you                       │
│              you spoke     newly shown    practised                      │  ← captions, 7.5 pt
│                                                                          │
│ WHAT YOU EARNED                                                          │
│ ✓ Held your point when pushed on hashing (Final Boss, 4 Jan, 11:20) ▸    │  ← each line links to the turn
│ ✓ DBMS indexing: shown three times, now solid                       ▸    │
│ ✓ Fillers down from 9 to 5 a minute since Issue 3                   ▸    │
│                                                                          │
│ ████████████████████████████████████████████████████████████████████████ │
│ ██ THE REALITY █████████████████████████████████████████████████████████ │  ← dark band, white text
│ ██ Zoho's round 2 is dynamic programming. You haven't shown one DP    ██ │
│ ██ problem yet, and at 5 hours a week your roadmap finishes 9 days    ██ │
│ ██ after the drive.                                                   ██ │
│ ████████████████████████████████████████████████████████████████████████ │
│                                                                          │
│ YOUR EIGHT ATTRIBUTES          shown ■  moving ▤  claimed □  not yet ·   │
│ Core CS knowledge       ■■■■■■▤▤··     ▲ 2 shown since Issue 3           │  ← stacked state bars (§6.3.2)
│ Problem solving         ■■■▤▤▤····     ▲ 1                               │
│ Aptitude                ■■■■▤·····     — no section this fortnight       │
│ Communication           ■■■■■■▤▤·      ▲ fillers, pace                   │
│ Composure under pressure■■■▤▤······    ▲ first push-back held            │
│ Group presence          ░░░░░░░░░░     not measured — no GD yet ▸        │  ← hatched, never empty-as-zero
│ Project depth           ■■▤▤□□□····     3 resume claims not yet shown    │
│ Follow-through          ■■■■■■■▤··      kept 2 of 3 commitments          │
│                                                                          │
│                                   Page 2: why recursion keeps breaking ▸ │
└──────────────────────────────────────────────────────────────────────────┘
```

**Page 2 — What is behind it? (strengths, break points, the patterns)**

```
┌──────────────────────────────────────────────────────────────────────────┐
│ WHAT IS BEHIND IT                                                 2 / 3  │  ← Lora 23 pt
│                                                                          │
│ STRENGTHS (earned)                   │ WHERE IT BREAKS                   │  ← two columns, 6 + 6 grid
│                                      │                                   │
│ 1 Explaining your own project        │ 1 Recursion on trees              │
│   "I split the cache by tenant, so   │   Broke 3 times in 2 sessions,    │
│   one noisy tenant can't evict…"     │   always at the base case.        │
│   — Mock, 4 Jan, 06:12  ▸            │   Blocks: DP, backtracking,       │
│   Shown 4 times · steady             │   tree DP (3 of your goal's       │
│   ↳ Watch for: you answer fast; twice│   core topics)  ▸                 │
│     the speed skipped an edge case.  │                                   │
│                                      │ 2 Time pressure in aptitude       │
│ 2 DBMS: indexing and joins           │   Accuracy 82% untimed, 54% in    │
│ 3 SQL under follow-up                │   the last third of a section.    │
│                                      │                                   │
│ WHERE YOUR ANSWERS DROP                                                  │  ← small multiples, Inter 9 pt
│  by difficulty         by minute in session      by pressure             │
│  easy  ████████ 90%    0–15  ███████ 81%        normal   ██████ 76%      │
│  med   ██████   71%    15–30 ██████  74%        pushed   ███    41%      │
│  hard  ██       24%    30–45 ████    52%        (5 turns)                │
│  → the cliff is hard, not medium   → you fade after 30 min               │
│                                                                          │
│ THE ONE LINE THAT COST YOU MOST                                          │
│ “Then… um. I think it just returns null?”                  Mock · 6 Jan  │  ← Lora italic 19 pt, links to audio
│ (the base case of a tree recursion, the third time it has broken)    ▸   │
│                                                                          │
│ HOW YOU SOUNDED         fillers/min ▁▃▂▁  pace ▂▂▃▃  start lag ▃▂▂▁      │  ← M17 sparklines, 4 issues
└──────────────────────────────────────────────────────────────────────────┘
```

**Page 3 — Where to next? (roles, the plan, the note)**

```
┌──────────────────────────────────────────────────────────────────────────┐
│ WHERE TO NEXT                                                     3 / 3  │
│                                                                          │
│ ROLES YOUR EVIDENCE FITS TODAY       shown ■ moving ▤ claimed □   ┊ bar  │
│ Software Engineer (SDE) · your goal  ■■■■■■■▤▤▤□□······┊        48%      │  ← bullet graphs (§6.5)
│ Backend Developer                    ■■■■■■■■▤▤□·······┊        52%      │
│ Data Analyst                         ■■■■■■■■■▤········┊        57%      │
│   ↳ in 61 campus postings this season · closest to what you've shown     │
│ Stretch: Platform Engineer           ■■■▤▤·············┊        22%      │
│ Readiness counts what you have shown, not what is on your resume.        │
│                                                                          │
│ THE ONE THING (next 14 days)                                    ◉        │  ← Lora 19 pt, big tick target
│ Recursion on trees: four 40-minute drills, then one mock that pushes on  │
│ it. Unblocks DP before Zoho's round 2.       [ Start drill 1 — 40 min ▸ ]│
│ Also, if there's time:                                                   │
│ ○ One timed aptitude section, to see if the last-third drop holds  ▸     │
│ ○ Back one resume claim: "Docker" — a 10-min project question     ▸      │
│                                                                          │
│ LAST TIME YOU SAID YOU'D…   ✓ two drills on hashing  ✓ one GD   ✗ resume │
│                                                                          │
│ COMING UP   Zoho drive · 28 Jan (18 days) · round 2 is DP  ▸             │
│                                                                          │
│ ──────────────────────────────────────────────────────────────────────── │
│ I'm holding you to the bar Zoho's DP round sets, not an easier one,      │  ← the closing note, Lora 13 pt
│ because the last two weeks show you can reach it: you fixed hashing in   │
│ nine days. Recursion is the same kind of fix.          — WePrepare       │
│                                                                          │
│ How this was made: 31 pieces of evidence from 6 sessions · not measured: │  ← method footer, 7.5 pt
│ group presence · 1 session not counted (camera check) · live report ▸ ▣QR│
│ WePrepare's admins can see this report; each view is in your log ▸       │
└──────────────────────────────────────────────────────────────────────────┘
```

### 2.5 The Monthly edition (every second issue): six pages

The same three pages, plus three that only a month can say (decided 2026-12-03). Order: **1** your month in numbers
(the cover, and the one page made to be shared) · **2** the fortnight at a glance · **3** your month · **4** what is
behind it · **5** your direction · **6** where to next. Page 2 still passes the ten-second test; the cover only
celebrates, and only with numbers the student earned.

**Page M0 — Your month in numbers** (the cover; Wrapped and Strava's year in sport, scaled to a month, §16):

```
┌──────────────────────────────────────────────────────────────────────────┐
│ WEPREPARE · YOUR MONTH IN NUMBERS             Varun · 28 Dec – 24 Jan    │
│                                                                          │
│   11                4 h 50                 7                             │  ← hero numerals, Inter 52 pt
│   sessions          spoken out loud        concepts shown for            │
│                                            the first time                │
│                                                                          │
│   FIRSTS THIS MONTH                                                      │  ← Lora 23 pt
│   ✓ First push-back held — hashing, 4 Jan                           ▸    │
│   ✓ First aptitude section above the cutoff — 71%, 12 Jan           ▸    │
│   ✓ First project question answered end to end — the cache, 18 Jan  ▸    │
│                                                                          │
│   PERSONAL BESTS                                                         │
│   Fillers 5 a minute (from 9)        Longest answer held under           │
│   Start lag 1.2 s (from 2.6 s)       follow-up: 6 min 40 s               │
│                                                                          │
│   YOUR MONTH'S SHAPE                                                     │
│   Thursdays were your day · DBMS was your most practised topic           │
│                                                                          │
│   [ Share this page ▸ ]   only this page, only the numbers you pick      │
└──────────────────────────────────────────────────────────────────────────┘
```

**Sharing it.** "Share this page" makes a 1080 × 1350 image, and a link, of this page only. The student ticks which
numbers appear (all unticked to start). The card never carries a break point, the reality box, role readiness, a
deadline, a company name or anything from integrity, and nothing is shared unless the student does it: a share card
can say more than its owner meant (§16).

**Page M1 — Your month** (WHOOP's monthly assessment and Strava's year in review, scaled down to a month, §16):

```
┌──────────────────────────────────────────────────────────────────────────┐
│ YOUR MONTH · 28 Dec – 24 Jan                                             │
│                                                                          │
│ The month in one line: steadier, and one topic away from round 2.        │  ← Lora 25 pt line
│                                                                          │
│ ACTIVITY        M  T  W  T  F  S  S                                      │  ← calendar heatmap, 4–5 rows
│ wk 1            ▪  ▫  ▪  ▪  ▫  ▫  ▪                                      │
│ wk 2            ▪  ▪  ▫  ▪  ▫  ▪  ▫                                      │
│ …                                                                        │
│ Your most consistent month so far. Thursdays are your best day.          │
│                                                                          │
│ GOAL READINESS OVER THE MONTH (your goal: SDE)                           │
│ 41% ─────────────╱──────── 48%     ▲ 7 points · 5 from shown, 2 moving   │  ← time series
│                                                                          │
│ THE MONTH'S BIGGEST MOVE           THE MONTH'S STUCK POINT               │
│ Hashing: broke 3 times in Dec,     Recursion: same break, 4 sessions,    │
│ held every time since 4 Jan ▸      no change. Plateau, not decline ▸     │
└──────────────────────────────────────────────────────────────────────────┘
```

**Page M2 — Your direction** (NWEA's growth view: the target as a direction, and an honest "on track / not yet"):

```
┌──────────────────────────────────────────────────────────────────────────┐
│ YOUR DIRECTION                                                           │
│ At this month's pace (5.2 h/week), your SDE roadmap finishes 9 Feb.      │
│ Zoho's drive is 28 Jan.  ◀ NOT YET ON TRACK for that date                │  ← label, never a probability
│ Two ways it closes: 7 h/week from now, or DP first and OOP design after. │
│                                                                          │
│ HOW YOUR ROLE FIT MOVED                Dec   Jan                         │
│ SDE (goal)                             41 → 48                           │
│ Backend Developer                      44 → 52   ← moving fastest        │
│ Data Analyst                           55 → 57                           │
│                                                                          │
│ NEXT MONTH'S FOCUS  1 DP fundamentals  2 Timed aptitude  3 One GD        │
│                                                                          │
│ A NOTE ON THE MONTH  (four sentences, §6.4)                              │
└──────────────────────────────────────────────────────────────────────────┘
```

### 2.6 When there is little or nothing to say

Grammarly sends a different weekly email to light users than to heavy ones (§16). This report does the same, and it
**never pads**: a padded three pages is the dishonesty this module exists to avoid.

| Edition | When (§6.3.1) | What the student gets |
|---|---|---|
| **Full** | ≥ 3 sessions or ≥ 12 evidence items in the window | The three pages (five in a Monthly) |
| **Light** | 1–2 sessions, or 3–11 evidence items | **Two pages:** page 1 (with "Too little to compare" where a delta would be) and page 3. Page 2 says, in one line on page 1, why it isn't there: *"One session can't show a pattern. Two more and page 2 comes back."* |
| **Quiet** | Nothing in the window | No PDF. A short note: *"Nothing new to report this fortnight. That's fine. The next report needs one session to have something to say; a 20-minute interview is enough."* Never a guilt streak, never "you broke your streak". |
| **First** | The student's first issue | Window = since sign-up (≤ 35 days). Deltas say "first report — the next one compares". The closing note introduces the report in two sentences. |

### 2.7 Choosing when it arrives

In Settings → Reports, and from the report itself ("Change when this arrives"):

```
  When your report arrives
  ( • ) Twice a month, on the [ 2nd and 4th ▾ ] [ Monday ▾ ]
  (   ) Every 14 days, starting [ 3 Dec 2026 📅 ]
  At [ 07:30 ▾ ]  India time

  Next four:  Mon 14 Dec (covers 3 weeks — it catches up)  ·  Mon 28 Dec (Monthly)  ·
              Mon 11 Jan  ·  Mon 25 Jan (Monthly)
  [ Save ]
```

Any weekday, any ordinals pair (1st & 3rd, 2nd & 4th), or a strict 14-day cycle from any start date. The preview always
shows the next four dates and **says when a window is not 14 days** (see §6.1: with "2nd and 4th", a month with a
fifth Monday gives a 21-day window). The institution sets the default; the student can always change it.

### 2.8 What the student must never see

Everything in M19 §2.2 holds here (a bare number, a score for what wasn't measured, nine things to fix, an unprompted rank, a
percentile of 12, integrity beside scores). This module adds:

| Never | Because |
|---|---|
| Praise without a citation ("Great job this fortnight!") | Unearned praise reads as a template and spends the trust the reality box needs |
| Praise of the person ("You're a natural") | Feedback aimed at the self is the least effective kind (Hattie & Timperley); praise the process |
| More than one reality box | Two hard truths read as an attack; one reads as honesty |
| A setback first on the page | Setbacks outweigh progress 2–3× (Amabile & Kramer) |
| A placement probability ("68% chance at Zoho") | Not validated (M16 FR-16.14); a label ("not yet on track for that date") and the arithmetic instead |
| A comparison of a 21-day window with a 14-day one in raw counts | It manufactures a trend; rates are per week (§6.1) |
| A streak counter, a "you broke your streak" | Guilt mechanics; consistency is shown as a calendar, without judgement |
| A peer percentile, by default | M19's rule; an opt-in campus comparison exists only with k ≥ 20 (§15) |
| A mental-health reading of a bad fortnight | M16 FR-16.17: never diagnose; the closing note may point to the institute's counselling page, never infer |
| "Weak", "poor", "bad at" | Names the person. Say where it breaks and what unblocks it |
| A comparison with anyone on the numbers page | It is the page made to be shared; a comparison there turns sharing into ranking |

### 2.9 Who else can see a report (decided 2026-12-03)

- **Admins can, by default.** `admin` is the platform's operations role (`ai_core.identity.Role.admin`: "sees
  everything, and every access is worth logging"). An admin can list and open any student's reports without a share.
  Every open is logged with its reason and shown in the student's access log (M19 FR-19.18).
- **The student is told, up front and on every issue.** The report's footer and Settings → Reports both say:
  *"WePrepare's admins can see your reports. Each time one opens a report, it shows in your access log."* A
  surveillance surprise is a trust catastrophe (M19 §2.4); disclosed access is normal.
- **A placement officer sees a report only when the student shares it.** The platform keeps that role aggregate by
  default (`Role.placement_officer`), and this module does too. **Share with…** covers the student's M16 mentor (so
  the next talk starts from it) and, per institution, their placement officer: per report or "always", revocable.
- **Researchers and reviewers** never see an individual report.
- **Anyone else** sees only what the student shares from the monthly numbers page (§2.5).

---

## 3. Reverse-thinking: the developer

### 3.1 The traps

1. **Inventing a score.** The temptation is an "overall 72/100". There is none. Attributes are distributions of
   concept states the platform already decided (M04's `state`, M22's shown/moving/claimed/unassessed), never a new
   number with new thresholds (Rule 3; the "no hardcoding" rule).
2. **Re-deriving what a module owns.** Mastery is M04's, readiness is M22's, communication habits are M17's. Read them.
   A second implementation drifts within a month and the report then disagrees with the page it links to.
3. **Comparing unequal windows.** "2nd and 4th Monday" gives 14- *and* 21-day windows. Counts compared raw make a
   21-day window look like a surge. Every activity comparison is per week; every quality comparison is per attempt.
4. **Motivational fluff.** A line that praises without citing evidence fails the phrasing filter (§6.4). No
   exceptions for "tone".
5. **A model writing numbers.** The phrasing step may only use the numbers in the facts it was given. A sentence with a
   number not in its facts is cut (M17's rule-4 filter, which already does this in production).
6. **Double delivery.** A restart during the 07:30 publish must not notify twice: the issue key is
   `(candidate, due_at)` and the Rovix key is `m24:{issue_id}` (Rovix's `push:` keys are idempotent).
7. **Timezones.** Due times are local (default `Asia/Kolkata`) and stored as UTC instants. A schedule edited at 23:50
   must not create two issues for one day.
8. **Overflowing three pages.** Content is variable; the page count is not. The layout has budgets per block and a
   priority order for what drops (§6.5.4); the font scale never shrinks to make room.
9. **Stubs that invent the producer's shape.** M06's stub once invented M01's `expects` shape and the suite stayed
   green while live notes 500'd. Every upstream client here gets a contract test built from the producer's real route
   (§12).
10. **Mutable history.** A report is a record of what was known that day. Inputs are snapshotted; a later correction
    appears as a note in the next issue, never as a silent rewrite of an old one.
11. **Comparison creep.** "Top 20% of your batch" is the line a stakeholder will ask for. It is off by default and
    behind k ≥ 20 when on (§15).
12. **Integrity leaking into scores.** M18 is read for one thing only: which sessions do not count. The report says
    how many and links to why; it never shows a flag beside a score (M19 FR-19.19).
13. **Admin access without disclosure.** Admins see every report by design (§2.9); the footer line and the access
    log are what make that acceptable. An admin route shipped without both fails AC-24.11.

### 3.2 The non-obvious hard parts

- **Deterministic but not robotic.** The analysis is deterministic (M16 FR-16.1); the phrasing must not read like a
  mail-merge. §6.4 uses templates with slot-specific variants chosen by a hash of `(issue_id, slot)`, so the same issue
  always renders the same, but two students rarely get the same sentence.
- **Choosing the one reality and the one action** from many candidates, by a written priority (§6.3.7, §6.3.9),
  not by whatever the model finds dramatic.
- **Reading twelve services without becoming a monolith.** Each source is optional and degrades its own section
  (§6.2); the report is published with what answered, and says what didn't.
- **Scheduling without a platform scheduler.** THINGS_TO_ADD A2 is still open, and only M06 has an in-process sweeper. M24
  runs its own tick (§6.1.4) and is correct after any downtime because due issues are computed, not queued.

---

## 4. Functional requirements

| ID | Requirement | Pri |
|---|---|---|
| FR-24.1 | Per-student schedule as an RFC 5545 rule: "the Nth and Mth <weekday> of each month" (default 2nd & 4th Monday) or "every 14 days from <date>"; any weekday; local delivery time (default 07:30 Asia/Kolkata) | P0 |
| FR-24.2 | Institution default schedule; the student may change it any time; the next four dates are previewed, and any window ≠ 14 days is labelled | P0 |
| FR-24.3 | Issues are computed from the rule, not queued: after any downtime, every missed due issue is composed once (catch-up), and none twice | P0 |
| FR-24.4 | Window = from the previous issue's due time to this one's; first window = since sign-up, max 35 days; a schedule change never yields a window < 7 days | P0 |
| FR-24.5 | Every second issue is the Monthly edition, covering the last two windows | P0 |
| FR-24.6 | Edition chosen by evidence volume: Full (3 pages; Monthly 6), Light (2 pages), Quiet (no PDF), First | P0 |
| FR-24.7 | Inputs snapshotted per issue (source, route, fetched_at, payload hash); an issue is immutable once published | P0 |
| FR-24.8 | Each upstream source is optional: a missing source marks its sections "not available this time" and names the source; publication is never blocked by one source | P0 |
| FR-24.9 | Eight attributes, each shown as a distribution of concept/skill states read from their owner modules, with a delta vs the previous issue; "not measured" is a hatched state, never 0 | P0 |
| FR-24.10 | Strengths: at most 3, each earned (≥ 3 direct observations, not stale, not declining) and cited with a quote or session | P0 |
| FR-24.11 | Break points: at most 3, ranked by role impact × what they block × recency, each with evidence and its next step | P0 |
| FR-24.12 | "Where it drops": up to 3 pattern panels (difficulty, minute-in-session, pressure, spoken-vs-written, topic chain), each shown only past its minimum-evidence gate and effect size | P1 |
| FR-24.13 | Small wins: up to 3, each a specific first or a kept commitment, always placed before the reality box | P0 |
| FR-24.14 | Exactly one reality box per Full/Light issue, chosen by the written priority in §6.3.7, always with evidence and a way through | P0 |
| FR-24.15 | Role fit: the student's goal role(s) plus up to 2 "within reach" and 1 "stretch" role from M22's catalogue, as readiness decomposed into shown/moving/claimed, with campus-posting demand where M22 has it | P0 |
| FR-24.16 | Plan: at most 3 actions, exactly 1 primary, each with a time cost and a deep link that starts it (M16 FR-16.3) | P0 |
| FR-24.17 | The student can commit to the primary action; the next issue reports whether it happened, without judgement | P1 |
| FR-24.18 | "The one line that cost you most" for the window, with a link to its audio where M11 kept it (M19 FR-19.5's signature element, per window) | P1 |
| FR-24.19 | Communication strip: M17's trend over the last 4 issues as sparklines | P1 |
| FR-24.20 | Monthly pages: the numbers cover (firsts, personal bests, the month's shape), activity calendar, goal-readiness trend, biggest move and stuck point (plateau vs decline, M16 FR-16.5's gates), on-track label against the nearest deadline, role-fit movement, next month's focus | P1 |
| FR-24.21 | Analysis is deterministic; phrasing uses only facts it was given; every number in the text exists in the facts (filter); with no model, templates produce the whole report | P0 |
| FR-24.22 | The closing note follows the wise-feedback form: the standard named, the evidence that the student can meet it; signed "— WePrepare" | P0 |
| FR-24.23 | PDF: A4, exactly 3 pages (Full), 6 (Monthly), 2 (Light); fixed type scale; every quote, action, role and source is a working link; document outline; QR to the live report | P0 |
| FR-24.24 | Web report at `/reports/:id`: the same content, accessible, with expandable evidence, audio for quotes, and the previous issue one click away | P0 |
| FR-24.25 | Delivery: a Rovix notification (body = the headline sentence) and a Today card for 7 days; idempotent per issue | P0 |
| FR-24.26 | Archive of every issue; compare any two issues side by side | P1 |
| FR-24.27 | Visibility: `admin` sees every report by default, each open logged with a reason and shown in the student's access log; the student is told on every issue and in Settings; a placement officer and the M16 mentor see a report only when the student shares it (per issue or always, revocable); researchers and reviewers never see an individual report | P0 |
| FR-24.28 | Sessions M18 excluded are not counted; the report says how many and links to why; no flag appears beside a score | P0 |
| FR-24.29 | Erasure: the student's report history, snapshots and PDFs are deleted with their M04 memory | P0 |
| FR-24.30 | Two-tap feedback per issue ("felt honest?", "made me want to act?"), the pilot's main measure | P1 |
| FR-24.31 | No peer comparison by default; an institution may enable a campus comparison only where k ≥ 20 | P2 |
| FR-24.32 | Never a placement probability; deadline statements are arithmetic on the goal's roadmap and the student's measured pace, labelled "on track / not yet on track" | P0 |
| FR-24.33 | Share card from the monthly numbers page only: the student ticks the numbers; a 1080 × 1350 image and a revocable link; never a break point, the reality box, role readiness, a deadline, a company or anything from integrity; nothing shared until the student does it | P1 |

---

## 5. Data contracts

### 5.1 Pydantic

```python
class Schedule(BaseModel):
    candidate_id: UUID
    rule: str                     # RFC 5545, e.g. "FREQ=MONTHLY;BYDAY=2MO,4MO" or "FREQ=WEEKLY;INTERVAL=2;BYDAY=TH"
    dtstart: date                 # the anchor; for every-14-days, the first delivery date
    at: time = time(7, 30)
    tz: str = "Asia/Kolkata"
    monthly: bool = True          # every second issue is the Monthly edition
    source: Literal["institution", "student"] = "institution"
    updated_at: datetime

class Window(BaseModel):
    start: datetime               # UTC, inclusive
    end: datetime                 # UTC, exclusive (= this issue's due instant)
    days: int                     # 7..35
    weeks: float                  # days / 7, the divisor for every rate

Edition = Literal["full", "light", "quiet", "first"]
Kind = Literal["fortnight", "monthly"]

class EvidenceRef(BaseModel):     # Rule 3: every number and claim carries at least one
    module: str                   # "M06", "M04", "M10", …
    kind: Literal["turn", "session", "attempt", "concept", "drill", "goal", "repo", "claim", "episode"]
    id: str
    at: datetime | None = None
    quote: str | None = None      # the student's own words, when there are any
    link: str                     # the platform path that opens it, e.g. "/turns/<id>"

class Fact(BaseModel):            # the only thing phrasing may use
    key: str                      # "activity.sessions", "reality.deadline_gap", …
    value: float | int | str | None
    unit: str | None = None
    evidence: list[EvidenceRef]
    confidence: Literal["shown", "thin", "not_measured"]

class AttributeView(BaseModel):
    id: Literal["core_cs", "problem_solving", "aptitude", "communication", "composure",
                "group_presence", "project_depth", "follow_through"]
    states: dict[Literal["shown", "moving", "claimed", "not_yet", "not_measured"], float]  # weights, sum 1
    delta_shown: float | None     # vs previous issue; None on a first or light issue
    note_fact: str | None         # Fact.key for the one-line note
    sources: list[str]            # modules that answered

class Strength(BaseModel):
    concept_or_skill: str
    observations: int
    trend: Literal["steady", "rising"]
    evidence: list[EvidenceRef]
    watch_for: str | None         # the balcony/basement line, only with its own evidence

class BreakPoint(BaseModel):
    concept_id: str
    breaks: int
    blocks: list[str]             # concept ids it blocks, from M04's bottlenecks
    role_weight: float            # from the goal graph
    evidence: list[EvidenceRef]
    next_step: "Action"

class DropPanel(BaseModel):
    axis: Literal["difficulty", "minute", "pressure", "mode", "topic_chain"]
    buckets: list[tuple[str, float, int]]   # (label, rate, n)
    effect: float                 # largest gap between buckets
    finding_fact: str

class RoleFit(BaseModel):
    role_id: str
    name: str
    relation: Literal["goal", "within_reach", "stretch"]
    shown: float; moving: float; claimed: float; unassessed: float   # M22 readiness weights, 0..1
    readiness: float              # M22's score, as M22 returns it
    postings: int | None          # M22's Haveloc demand, when present

class Action(BaseModel):
    title: str
    minutes: int
    link: str                     # starts it: a drill, a mock config, an aptitude section, a resume claim
    why_fact: str
    primary: bool

class RealityCheck(BaseModel):
    kind: Literal["deadline_gap", "claimed_not_shown", "avoidance", "regression", "plateau", "inactivity"]
    fact_keys: list[str]
    way_through: Action

class ReportDoc(BaseModel):       # one document, two renderers (PDF and web)
    issue_id: UUID
    candidate_id: UUID
    kind: Kind
    edition: Edition
    window: Window
    issue_no: int
    headline: str
    facts: dict[str, Fact]
    wins: list[str]               # fact keys
    reality: RealityCheck | None
    attributes: list[AttributeView]
    strengths: list[Strength]
    breaks: list[BreakPoint]
    drops: list[DropPanel]
    one_line: EvidenceRef | None
    roles: list[RoleFit]
    actions: list[Action]
    commitments_last: list[tuple[str, bool]] | None
    coming_up: list[str]          # fact keys (deadlines, drives)
    closing_note: str             # signed "— WePrepare" (§6.4)
    monthly: "MonthlyPart | None" # numbers cover (≤ 6 earned facts), calendar, readiness series, move, stuck point, direction
    sources: dict[str, Literal["ok", "missing", "timeout"]]
    excluded_sessions: int
    composed_at: datetime
    analysis_version: str         # bumped when §6.3 changes; issues are compared only within a version (M16 FR-16.18)
```

### 5.2 SQL (all `m24_`, SQLite locally with WAL, Postgres through `M24_DATABASE_URL`, like every module)

```sql
create table m24_schedule (
  candidate_id uuid primary key,
  rule text not null, dtstart date not null, at time not null default '07:30',
  tz text not null default 'Asia/Kolkata', monthly boolean not null default true,
  source text not null default 'institution', updated_at timestamptz not null
);

create table m24_issue (
  id uuid primary key,
  candidate_id uuid not null,
  due_at timestamptz not null,                -- the instant this issue is for
  window_start timestamptz not null, window_end timestamptz not null,
  issue_no int not null, kind text not null, edition text not null,
  status text not null,                       -- due | composing | composed | published | failed
  doc jsonb,                                  -- ReportDoc, frozen on publish
  pdf_sha256 text, pages int,
  analysis_version text not null,
  attempts int not null default 0, last_error text,
  composed_at timestamptz, published_at timestamptz,
  unique (candidate_id, due_at)               -- the idempotency key (trap 6)
);

create table m24_snapshot (                   -- what each source said, for this issue
  issue_id uuid references m24_issue(id) on delete cascade,
  source text not null, route text not null,
  status text not null,                       -- ok | missing | timeout | error
  fetched_at timestamptz not null, payload jsonb, payload_sha256 text,
  primary key (issue_id, source, route)
);

create table m24_pdf (issue_id uuid primary key references m24_issue(id) on delete cascade, bytes bytea not null);

create table m24_commitment (
  issue_id uuid references m24_issue(id) on delete cascade,
  action_key text not null, chosen_at timestamptz not null,
  outcome text,                               -- done | partly | not_done, filled by the next issue
  primary key (issue_id, action_key)
);

create table m24_share (
  candidate_id uuid not null, grantee text not null,     -- "mentor" | a placement officer's principal id
  scope text not null,                                   -- "issue:<id>" | "always"
  granted_at timestamptz not null, revoked_at timestamptz,
  primary key (candidate_id, grantee, scope)
);

create table m24_access (                     -- every read by anyone but the owner; the student sees this log
  issue_id uuid references m24_issue(id) on delete cascade,
  reader text not null, role text not null,   -- admin | placement_officer | mentor
  reason text not null, at timestamptz not null
);

create table m24_feedback (
  issue_id uuid primary key references m24_issue(id) on delete cascade,
  honest smallint, motivating smallint,                  -- 1..5, two taps
  at timestamptz not null
);
```

---

## 6. The pipeline in minute detail

```
 tick (every 10 min, and at start-up)
   └─ due issues = rule occurrences ≤ now − not yet published         §6.1
        └─ compose (from due − 6 h, so retries fit before 07:30)
             ├─ collect: 12 sources in parallel, 2 s budget each        §6.2
             ├─ analyse: pure functions over the snapshot               §6.3
             ├─ phrase: facts → sentences, filtered                     §6.4
             └─ render: ReportDoc → PDF (reportlab) + web JSON          §6.5
        └─ publish at due: freeze doc, notify Rovix, Today card         §6.6
```

### 6.1 Scheduling

**6.1.1 The rule.** Stored as RFC 5545 text and expanded with `dateutil.rrule` in the schedule's timezone. Defaults
and the two shapes the settings screen offers:

| Choice | Rule | Example (verified 2026-12-03 with `dateutil`) |
|---|---|---|
| 2nd & 4th Monday (default) | `FREQ=MONTHLY;BYDAY=2MO,4MO` | 9 Nov, 23 Nov, **14 Dec**, 28 Dec, 11 Jan, 25 Jan 2027 |
| 1st & 3rd Wednesday | `FREQ=MONTHLY;BYDAY=1WE,3WE` | 4 Nov, 18 Nov, 2 Dec, 16 Dec |
| Every 14 days from Thu 3 Dec | `FREQ=WEEKLY;INTERVAL=2;BYDAY=TH`, `DTSTART=2026-12-03` | 3 Dec, 17 Dec, 31 Dec, 14 Jan |

**The 2nd-and-4th trap:** the gap from a 4th Monday to the next 2nd Monday is 21 days whenever the month has a fifth
Monday (23 Nov → 14 Dec 2026 above). Window lengths for the default rule from 9 Nov: 14, **21**, 14, 14, 14, 14, 14 days.
So `Window.weeks` is the divisor for every activity rate, and the report says "this report covers three weeks" when it
does.

**6.1.2 Windows.** `window = [previous issue's due, this due)`. The first issue starts at sign-up, capped at 35 days.
A schedule change takes effect from the next occurrence **at least 7 days after the last issue**; occurrences closer
than that are skipped and the preview says so. After downtime, a window never exceeds 35 days. If more than one
occurrence was missed, only the most recent is composed, and its window starts at the last published issue (capped),
so the student never receives a burst of stale reports.

**6.1.3 Editions.** `kind = monthly` when `monthly` is on and `issue_no` is even (the 4th-Monday issue in the default
rule). The monthly part covers the last two windows. `edition` comes from the evidence counts in §6.3.1.

**6.1.4 The tick.** An in-process loop (as M06's sweeper does) runs every 10 minutes and at start-up:

```python
def tick(now):
    for s in schedules():
        due = latest_occurrence_at_or_before(s, now)            # from the rule, never a queue
        if due is None or published(s.candidate_id, due):
            continue
        if now >= due - COMPOSE_LEAD (6 h) and not composed(s.candidate_id, due):
            compose(s.candidate_id, due)                         # unique (candidate_id, due_at) guards a race
        if now >= due and composed(s.candidate_id, due):
            publish(s.candidate_id, due)                         # Rovix key m24:{issue_id}
```

Composing starts 6 hours early (01:30 for 07:30) so failures retry (3 attempts, 20 min apart) before the student
is notified. Students are spread across that window by `hash(candidate_id)`, so 15K students cost ≈ 45 per minute.
When A2's platform scheduler arrives, it may call `POST /v1/analysis/tick`; nothing else changes.

### 6.2 Collection: what is read, from where (routes verified 2026-12-03)

Every call carries the student's identity the platform way (service auth acting for the candidate, as M22's `reader`
does); timeouts 2 s, one retry; each result is snapshotted (§5.2) before analysis touches it.

| Source | Route(s) | What we take | If it doesn't answer |
|---|---|---|---|
| **M04** Skill graph | `GET /v1/candidates/{id}/mastery`, `…/mastery/{concept}/evidence`, `…/trajectory`, `…/bottlenecks`, `…/retests`, `…/profile` | Per concept: `state`, `label`, `mastery_p` (None ≠ 0), `n_direct`, `last_evidence_at`, `stale`, `blocks`; θ over time; what blocks what | **No Full edition**: M04 is the spine; the issue retries, then publishes Light with "your skill graph didn't answer" |
| **M06** Interviews | `GET /interviews/by-candidate/{id}` (`SessionSummary`), `GET /interviews/{sid}/report`, `…/transcript` | Sessions in the window, their reports, turn order and minutes; the quotes | Interview sections say "not available this time" |
| **M13** Evaluation | `GET /evaluations/{turn_id}/evidence` | The verified spans behind a quoted line; rubric dimensions incl. `push_back`, `closing_questions` | Quotes still shown from M06; "verified" mark omitted |
| **M10** Aptitude | `GET /candidates/{id}/attempts`, `GET /attempts/{aid}/analysis` | Section scores (`marks`, `correct`, `wrong`, `skipped`, `percent`), `time_spent_ms` per question, `median_time_ms` | Aptitude attribute "not measured" |
| **M17** Communication coach | `GET /candidates/{id}/profile`, `…/trend`, `…/card`, `…/prescriptions` | Habits (fillers, pace, pauses, start lag), the focus, trend points, prescriptions done/skipped | Communication strip omitted |
| **M20** Course viva | `GET /v1/viva/progress` (student-scoped), `GET /{viva_id}/report` | Accuracy, fillers, framing per viva | Core-CS attribute uses M04 only |
| **M14** GD Arena | `GET /api/v1/me/history`, `GET /sessions/{sid}/report/{label}` | Participation, initiation, building on others | Group presence "not measured" (**needs a service route, §17**) |
| **M16** Counselor | `GET /candidates/{id}/episodes` | Commitments made in mentor talks; whether a talk happened | Follow-through uses M22/M17 only |
| **M22** Follow Your Goal | `GET /v1/goals/context/{id}`, `GET /{goal_id}/roadmap`, `…/plan`, `…/history`, `POST /v1/goals/preview` (per role), `GET /v1/goals/catalogue` | Goal role(s), deadline, readiness, `focus_concepts`, `gaps`, weighted `competencies`; roadmap `total_hours`, `feasibility`, milestones; 63-role catalogue with posting counts | Roles section shows the goal from M04 alone; no deadline arithmetic |
| **M03** GitHub | `GET /v1/repos`, `GET /v1/coding-profiles/insights` | Repos analysed, understanding confirmed; verified coding-profile stats | Project depth uses M01/M06 only |
| **M01** Resume | `GET /resumes/candidate/{id}`, `GET /resumes/{rid}/skills`, `…/review` | Claims, for "claimed but not shown" | No claimed segment |
| **M02/M15** Jobs, drives | `GET /jds/{jd}/match/{id}`; M15 company variants for the goal's companies | Drive dates and round topics for "coming up" | "Coming up" uses M22 deadlines only |
| **M18** Integrity | `GET /{session_id}` for the window's sessions | Which sessions are excluded, only that | Nothing excluded is assumed; noted in the method footer |
| **M11** Voice | `GET /voice/{session_id}/audio/{turn_id}` (link only, never fetched) | The audio link for "the one line" | The quote shows without ▶ |

### 6.3 Analysis (pure functions over the snapshot; `analysis_version = "1"`)

**6.3.1 Activity and edition.** Count, within the window: sessions per module (excluding M18-excluded ones), minutes
spoken (M06 + M20 + M17), evidence items (M04 observations with `observed_at` in window), concepts newly `shown`
(state changed to demonstrated in window), practice days (distinct local dates with any session). Rates divide by
`Window.weeks`. Edition: Full if sessions ≥ 3 or evidence ≥ 12; Light if sessions ≥ 1 or evidence ≥ 3; else Quiet.

**6.3.2 The eight attributes.** Each is a *set of concepts or skills* with an owner; its view is the weighted share
of each state, never a new score.

| Attribute | Made of | State comes from |
|---|---|---|
| Core CS knowledge | M04 concepts in domains DSA-theory, OS, DBMS, CN, OOP (+ M20 course concepts) | M04 `state` |
| Problem solving | M04 DSA concepts with coding evidence; M03 verified profiles as supporting (never "shown" alone) | M04 `state`; M03 → "claimed" |
| Aptitude | M10 areas (quant, logical, verbal) | M10 section accuracy against the pattern's cutoff: ≥ cutoff in ≥ 2 sections → shown; 1 → moving; attempted below → not yet |
| Communication | M04's 15 communication concepts + M17 habits | M04 `state`; M17 habit trend for the note |
| Composure under pressure | M13 `push_back` (`holds_the_point`), pressure turns in M06, timed vs untimed in M10 | M13 rubric outcome per pushed turn |
| Group presence | M14 report dimensions | M14's own levels |
| Project depth | M03 understanding confirmations, M06 project questions, M01 claims | Confirmed/answered → shown; claim with no evidence → claimed |
| Follow-through | Commitments (M24, M16), M22 roadmap marks, M17 prescriptions | Kept / partly / not kept |

Weights inside an attribute are the goal graph's weights (M22 `competencies[].weight`) where the concept is in the goal;
otherwise equal. An attribute with no owner answering, or no concept ever observed, is `not_measured` (hatched).

**6.3.3 Strengths.** Candidates: concepts/skills with M04 state *shown*, `n_direct ≥ 3`, not `stale`, and trajectory
not declining over the last 3 observations. Rank by goal weight, then by observations. Take 3. **Watch for** (the
balcony/basement line, §16) is added only when a fact supports it, e.g. the same concept also has a M13 "missed edge
case" flag in the window.

**6.3.4 Break points.** Candidates: concepts with ≥ 2 failed direct observations in the window, or in M04's
`bottlenecks`, or in `retests` still failing. Score = `goal_weight × (1 + blocks) × recency` (recency: 1.0 this
window, 0.5 previous). Take 3. Each gets its next step from §6.3.9.

**6.3.5 Where it drops.** For each axis compute bucket rates (correct/full-credit share of answered turns or
questions):

| Axis | Buckets | Source | Gate |
|---|---|---|---|
| difficulty | easy / medium / hard by item difficulty (M05 `b`, via the turn's item) | M06 + M13 | ≥ 5 per bucket |
| minute | 0–15 / 15–30 / 30+ minutes into a session | M06 turn times | ≥ 3 sessions ≥ 30 min |
| pressure | normal turns / pushed turns (Final Boss, push-back) | M13 rubrics | ≥ 4 pushed turns |
| mode | spoken (M06/M20) vs written or coded (M07/M10) on the same concepts | M04 evidence by source | ≥ 3 each on ≥ 2 shared concepts |
| topic chain | prerequisite → dependent along M04 edges | M04 bottlenecks | a blocking concept with ≥ 2 blocked |

Show a panel only if its gate passes and the largest bucket gap is ≥ 20 points; at most 3, largest effect first. The
finding sentence names the cliff ("the cliff is hard, not medium").

**6.3.6 Small wins.** In priority order, up to 3: a concept shown for the first time; a retest passed; a
commitment kept; a personal best (M10 section percent, M17 habit at its best value, a first held push-back); a repo
understanding confirmed; a first GD initiation. Each is a fact with evidence. If there are none, the slot shows effort
honestly ("6 sessions, 142 minutes"), process not person.

**6.3.7 The one reality.** Candidates are computed in this order; the **first** whose gate passes is the reality box:

1. **deadline_gap**: nearest deadline (M22 goal deadline or M15 drive) within 60 days, and the roadmap's remaining hours
   ÷ measured hours/week (last 4 weeks) finishes after it.
2. **claimed_not_shown**: ≥ 30% of the goal's weighted competencies are only *claimed* (M22 readiness), so the resume says
   more than any interview has shown.
3. **avoidance**: a goal-core concept was offered (in M22's plan or M17's prescriptions) ≥ 3 times and never attempted.
4. **regression**: a concept that was shown now fails twice in the window (M16 FR-16.5's gates).
5. **plateau**: a break point unchanged across 3 issues.
6. **inactivity**: sessions fell by ≥ 60% per week against the student's own 4-week average (never against peers).

Each carries `way_through`, an Action from §6.3.9 aimed at it.

**6.3.8 Role fit.** Shortlist = the goal role(s) from M22's context, plus catalogue roles ranked by overlap between the
role's competencies (`GET /v1/goals/catalogue/roles/{id}`) and the student's shown concepts; take the top 5 non-goal
roles and call `POST /v1/goals/preview` for each (≤ 6 calls; cached per issue). Show: the goal(s); the 2 highest
`readiness` non-goal roles as **within reach**; 1 **stretch**, the role with the highest posting demand among those
with readiness between 15% and 35%. Text: *"Your evidence fits these roles most closely today."* Never "you should be".

**6.3.9 The plan.** Candidate actions come from the owners: M22's roadmap next milestone, M17's focus drill, M04
retests, M10 a section on the weak area, M01 "back a claim" (a 10-minute project question), M06 a mock configured on the
break point (M22 goal-interview configs). Primary = the action aimed at the reality box, else at break point 1.
Secondaries: the next two by goal weight, never two of the same kind. Every action has `minutes` from its owner (drill
length, section time, mock minutes) and a `link` that starts it.

**6.3.10 Commitments.** When the student taps "I'll do this" on the primary (and optionally the others), the next
issue resolves each: done (the linked activity happened in the window), partly, or not done. It is shown as ✓ / ½ / ✗
with no adjective.

**6.3.11 Monthly extras.** **The numbers cover:** up to 6 facts from the two windows, each earned and cited: sessions,
minutes spoken, concepts shown for the first time, firsts (a held push-back, a section above its cutoff, a project
question answered end to end, a GD initiation), personal bests (M17 habits, M10 sections, M06 answer length under
follow-up) and the month's shape (most-practised weekday, most-practised topic). A number that would be 0 is left
out, not shown, and nothing on the page compares the student with anyone. Then: calendar of practice days; goal readiness at each of the month's issues (from frozen
docs, so the chart never redraws history); biggest move (largest rise in shown weight) and stuck point (a plateau
or break point present in both windows); role-fit movement; on-track label: *on track* if the roadmap at measured pace
finishes ≥ 3 days before the deadline, *close* within ±3 days, else *not yet on track*, with the two levers that would
close it (hours/week needed; or the reordering M22's roadmap allows).

### 6.4 Phrasing: facts become sentences

- **Templates first, always complete.** Every slot (headline, each win, the reality, each finding, the closing note)
  has 4–8 variants with typed holes (`{concept}`, `{n}`, `{date}`); the variant is chosen by
  `hash(issue_id, slot) mod k`. With no model, this produces the whole report.
- **A model, optionally, for three slots only:** the headline, the reality wording and the closing note. It receives
  the facts as JSON and must return text that uses only those facts. The **filter** (M17's rule-4 pattern, already in
  production): a sentence is dropped, and its template used instead, if it contains a number not in its facts,
  names a concept or company not in its facts, praises without a cited win, uses a banned word (§2.8), or exceeds the
  slot's length. Cost: ~400 output tokens per issue (§11).
- **Headline:** `{biggest win}` + `—` + `{the reality in six words}`, ≤ 22 words, at most two clauses.
- **Closing note (wise feedback):** sentence 1 names the standard ("the bar Zoho's DP round sets"); sentence 2
  gives the reason to believe, citing a fact ("you fixed hashing in nine days"); sentence 3, optional, links them
  ("Recursion is the same kind of fix"). Never "I believe in you" without the evidence. Signed **— WePrepare**
  (decided 2026-12-03), on every issue, in the same place.
- **Voice:** second person, present tense, plain English, no exclamation marks, numbers as digits, dates as "4 Jan".

### 6.5 Rendering: one document, two renderers

**6.5.1 Stack.** The PDF uses **reportlab**, as M06's `q_bank_discovered.pdf` does, with the same bundled fonts (copy
`qbank/fonts`): **Lora** for display, headings and the student's quoted words; **Inter** for body and data, with
tabular figures. Charts are drawn as vector shapes, not images, so they stay sharp and searchable. The web view renders
the same `ReportDoc` with the shell's components.

**6.5.2 The page system.** A4 portrait, margins 16 mm, 12-column grid with a 4 mm gutter, 4 pt baseline.

| Token | Size / leading | Face | Used for |
|---|---|---|---|
| `hero` | 52 / 52 pt | Inter Semibold, tabular | Page 1's four numbers |
| `headline` | 34 / 38 pt | Lora Medium | Page 1's sentence |
| `h1` | 23 / 28 pt | Lora Medium | Page titles |
| `quote` | 19 / 24 pt | Lora Italic | The one line, strength quotes |
| `h2` | 13 / 16 pt | Inter Semibold, caps, +4% tracking | Section labels |
| `body` | 10.5 / 15 pt | Inter Regular | Running text, ≤ 70 characters a line |
| `small` | 9 / 12 pt | Inter Regular | Panels, chart labels |
| `caption` | 7.5 / 10 pt | Inter Medium | Captions, method footer (minimum size anywhere) |

The shuffle the reader feels is deliberate. Page 1 is a **poster**: three sizes (52/34/10.5) and lots of white space.
Page 2 is an **analyst's page**: dense, small multiples at 9 pt, two columns. Page 3 is a **plan**: one large action
in `quote` size, checkboxes, and a quiet note in Lora. Every page keeps the same masthead and footer, so the three
read as one document.

**6.5.3 Components.**
- **State bar** (attributes, roles): stacked segments, shown ■ solid brand, moving ▤ brand hatch 45°, claimed □ outline,
  not yet · light dots, not measured: grey diagonal hatch across the whole bar with the words "not measured". State is
  never colour alone (shape + label), contrast ≥ 4.5:1.
- **Bullet graph** (role fit, Stephen Few's form): the state bar plus a vertical target tick at the goal's
  `target_level` and the readiness number at the end.
- **Delta arrow**: ▲ / ▼ / — with the count, never a percentage of a percentage.
- **Small multiples** (where it drops): identical scales across panels, n printed under each bucket.
- **Sparklines** (communication): 4 points, last point labelled, no axes.
- **Reality band**: full-width dark band (ink on white inverted), white Inter 10.5 pt, 4-line maximum.
- **Pull quote**: Lora Italic, a hanging quote mark in the margin, the source line in `caption`.
- **Calendar heatmap** (monthly): 7 × 5 squares, two shades plus empty; no streak count.

**6.5.4 Fitting exactly three pages.** Each block has a minimum and maximum (e.g., wins 1–3 lines, strengths 1–3, drop
panels 0–3, roles 2–4, secondary actions 0–2). Layout fills in priority order; when a page overflows, items drop from the
lowest-priority block first (drop panels → third strength → stretch role → second secondary action), and **sizes never
shrink**. A golden test with maximum-content fixtures must produce exactly 3 / 6 / 2 pages (AC-24.6).

**6.5.5 Interactive, in a PDF.** Every quote, action, role, win and source is a link to its place in the platform
(`/turns/<id>`, `/coach/drill/<id>`, `/goals/<id>`, `/oa`…), so the PDF is a remote control for the platform, not a
dead end. Page-to-page links ("Page 2: why recursion keeps breaking ▸"), a PDF outline (bookmarks per page and
section), document title and language metadata, and a QR code (reportlab's) to the live report. Text stays text: the
PDF is searchable and copyable.

**6.5.6 The web report** (`/reports/:id`) is the accessible primary: semantic headings, every chart with a table
alternative, keyboard-navigable, the quotes playable (M11 audio), evidence expandable in place, "previous issue"
and "compare" one click away. On a phone it is one column; the PDF is not shown inline there, only downloaded.

### 6.6 Delivery

At `due`: freeze `doc`, store the PDF, then `POST {M21}/v1/rovix/notify` (service-only) with `subject` = candidate,
`key` = `m24:{issue_id}`, `title` = "Your fortnight report is ready" / "Your monthly report is ready", `body` = the
headline (≤ 140 chars), `link` = `/reports/{id}`, `level` = info, `source` = "m24". The Today card reads
`GET /v1/analysis/candidates/{id}/reports?latest=1` and shows for 7 days. Email and WhatsApp are not in v1 (§15).

### 6.7 Privacy, consent, erasure

The report is the student's. Snapshots hold only what the student could already see in each module. Erasure: M04's
memory delete is the platform's "forget me"; M24 listens for it (and offers its own `DELETE`) and removes issues,
snapshots, PDFs, commitments, shares, access rows and feedback. An admin reads any issue by role; a placement officer
or the mentor only through an active share. Every read by anyone but the owner is logged with its reason
(`m24_access`) and appears in the student's access log, and every issue's footer says admins can see it.

---

## 7. API surface (noun `analysis`; every route behind `ai_core.guard` on the router)

| Method & path | Who | Returns |
|---|---|---|
| `GET /v1/analysis/candidates/{id}/reports?latest=&limit=` | student (self), shared staff | Issue list: id, kind, edition, window, headline, issue_no, status |
| `GET /v1/analysis/reports/{issue_id}` | owner, admin (`reason` required), shared | `ReportDoc` |
| `GET /v1/analysis/reports/{issue_id}.pdf` | owner, admin (`reason` required), shared | `application/pdf`, `Content-Disposition: WePrepare-report-<date>.pdf` |
| `GET /v1/analysis/reports/compare?a=&b=` | owner | Two docs aligned by section (same `analysis_version` only) |
| `GET /v1/analysis/candidates/{id}/schedule` | owner | `Schedule` + next 4 occurrences with window lengths |
| `PUT /v1/analysis/candidates/{id}/schedule` | owner | Validated rule (two shapes only, §2.7); returns the preview |
| `GET /v1/analysis/institution/reports?candidate=&since=` | admin | Any student's issue list; `reason` required, logged |
| `GET /v1/analysis/candidates/{id}/access` | owner | The access log: who opened which issue, when, and why |
| `GET /v1/analysis/reports/{issue_id}/card.png?show=` | owner | The share card (monthly numbers page only; `show` = the ticked fact keys) |
| `POST /v1/analysis/reports/{issue_id}/card-link` · `DELETE …/card-link` | owner | A revocable public link to that card |
| `POST /v1/analysis/reports/{issue_id}/commitments` | owner | Chosen action keys |
| `POST /v1/analysis/reports/{issue_id}/feedback` | owner | `{honest: 1..5, motivating: 1..5}` |
| `POST /v1/analysis/candidates/{id}/shares` · `DELETE …/shares/{grantee}` | owner | Share granted / revoked |
| `DELETE /v1/analysis/candidates/{id}/reports` | owner | Erasure (also triggered by M04's) |
| `POST /v1/analysis/compose` `{candidate_id, due_at?, dry_run}` | service, staff (dev) | A composed doc without publishing (dry run) |
| `POST /v1/analysis/tick` | service | Runs §6.1.4 now (for A2's scheduler) |
| `GET /health` · `GET /v1/deps` · `GET /status` | anyone / staff | The platform's standard three |

Institution default schedule: `PUT /v1/analysis/institution/schedule` (placement-cell admin).

---

## 8. UI specification

**Shell wiring.** Menu: **Progress → "Your reports"** (`/reports`), between "Your mentor" and "My answers". Rovix gets
tour words for `/reports` (its coverage test reads the shell's real menu, so this cannot be forgotten). Today: the card
in §2.3 while the latest issue is < 7 days old.

**`/reports` (archive).** Latest issue as a large card (headline, window, edition, [Open] [PDF]); below, earlier issues
as a list (date range, headline, a mini attribute strip). "Change when this arrives" opens §2.7. Empty state, before the
first issue: *"Your first report arrives Mon 14 Dec at 07:30. It will cover everything since you joined."*

**`/reports/:id` (the report).** The three (or five) pages as sections with the same order and wording as the PDF, plus
the interactive layer (§6.5.6). Sticky bar: [Download PDF] [Share…] [Previous issue] [Compare]. At the end: the
two-tap feedback ("Did this feel honest?" "Did it make you want to act?"). The footer of every issue carries the
visibility line from §2.9 and a link to the access log. On a monthly issue, the numbers page has **Share this page**:
a dialog with one checkbox per number (all unticked), a live preview of the 1080 × 1350 card, [Download image]
[Copy link], and one line saying what the card will never include.

**States.** Composing (before 07:30 on the day: "Your report is being written — it arrives at 07:30"); published;
Light (with the "why only two pages" line); Quiet (the note, no PDF button); Failed (§10); a section whose source was
missing shows "Not available this time — <module> didn't answer" in place, never an empty chart.

**Accessibility.** Contrast ≥ 4.5:1; state never by colour alone; every chart has a data table toggle; quotes have
text before audio; motion only on user action. **Desktop first** (1280–1440 px); phone is one column.

---

## 9. Edge cases

| Case | Behaviour |
|---|---|
| A 21-day window (2nd & 4th rule, fifth-Monday month) | Rates per week; the masthead says "covers 3 weeks"; no raw count comparisons |
| Schedule changed 2 days before an issue | That occurrence is skipped (< 7 days); preview says so; next issue covers the whole gap |
| Service down for 10 days across two due dates | One catch-up issue, window from the last published issue (≤ 35 days), labelled "catches up" |
| First issue, no history | Edition "first": no deltas, no commitments row, a two-sentence introduction |
| Student joined 2 days before a due date | Window < 7 days → issue skipped; first issue is the next occurrence |
| Goal changed mid-window | Role fit uses the goal at compose time; a line notes the change ("you set a new goal on 3 Jan") |
| No goal at all | Roles section shows "within reach" roles only and a link to set a goal; no deadline arithmetic |
| Drive date passed in the window | "Coming up" drops it; if the student logged an outcome in M22/M15, the closing note acknowledges it; rejection → M16 FR-16.16's delay rule: the report does not analyse a rejection in the same week |
| Sessions excluded by M18 | Not counted; footer "1 session not counted (why ▸)"; nothing about integrity near any score |
| M04 mastery dispute open on a concept | The concept is excluded from strengths, break points and deltas until resolved |
| A concept's evidence corrected after an issue was published | Old issue unchanged; next issue: "Correction: Issue 3 counted 'joins' as shown; M04 has since revised it" |
| Mastery up but interview quality down | Say both; do not average them away ("Your knowledge grew; your answers under time got shorter") |
| Very high activity (30 sessions) | Same budgets; top items by priority; the method footer gives the totals |
| Only aptitude activity | Light edition unless the thresholds are met; attributes other than aptitude show "— no new evidence" |
| Model unavailable or over quota | Templates for every slot; no visible difference in structure |
| Fonts missing on the server | Bundled with the module (copied from M06); start-up check fails loudly in `/status` |
| Erasure requested | All M24 data deleted within the request; any shared copy revoked; Rovix notification items left to Rovix's own delete |
| Timezone other than IST | Rule expands in `Schedule.tz`; stored UTC; DST-safe because `dateutil` expands in local time |
| Student shares with a placement officer, then revokes | Access stops immediately; the officer's access remains in the student's log |
| An admin opens a report | Allowed by role; `reason` required; logged; in the student's access log the same day |
| A placement officer without a share | 403: "This student hasn't shared this report." |
| The student revokes a share-card link | The link stops working at once; an image already downloaded is theirs |
| Two issues would fall on the same local date after a rule change | Unique `(candidate_id, due_at)` plus the 7-day rule leave one |

---

## 10. Failure modes & fallbacks

| Failure | What the student sees |
|---|---|
| Composition fails 3 times before 07:30 | At 07:30, no notification. On `/reports`: *"This fortnight's report is late — we're retrying. It'll be here by this evening."* A staff `/status` alarm. A retry every 2 h until 21:00 |
| M04 down all night | A Light issue with what answered, and *"Your skill graph didn't answer, so this report can't compare topics. The full one returns next time."* |
| PDF render fails | Web report published; [PDF] says "Preparing the PDF" and retries; the notification still goes |
| Rovix down at publish | Report published; notification retried for 6 h, then dropped (the Today card still shows) |
| A link's target was deleted (a session removed) | The link opens a "this was removed" page, not a 404 |

---

## 11. Performance & cost budget

| Step | Budget |
|---|---|
| Collect (≈ 20 calls, parallel, 2 s cap each) | ≤ 6 s p95 |
| Analyse (pure Python over the snapshot) | ≤ 500 ms |
| M22 previews (≤ 6, cached per issue) | ≤ 3 s |
| Phrase, templates only / with model | ≤ 50 ms / ≤ 4 s |
| Render PDF (reportlab, 3–5 pages, vector) | ≤ 1.5 s |
| Whole issue | ≤ 15 s p95 |
| 15K students, one fortnight | Spread across 01:30–07:00: ≈ 45 issues/min, one worker |
| Storage | ≈ 120 KB PDF + ≈ 60 KB doc + snapshots ≈ 300 KB per issue; 15K × 26 issues/yr ≈ 117 GB/yr: snapshots older than 90 days are pruned to their hashes |
| Model tokens | Templates by default. With the model on for 3 slots: ≈ 1.2K in + 0.4K out per issue; on Groq's free tier (200K tokens/day per model, see the Groq memory) that is ≈ 125 issues a day, so **the model is a per-institution switch, off by default** |

---

## 12. Test plan

- **Schedule (property tests):** for 10 years of dates and every weekday/ordinal pair, occurrences match RFC 5545
  semantics; windows are 7–35 days; the 21-day windows appear exactly in fifth-weekday months; no two issues per local
  date across random edit sequences; catch-up composes exactly one issue.
- **Golden students (6 fixtures, end to end, PDF and doc snapshots):** new (first edition), steady, plateau,
  regression, sprinting before a drive (deadline gap), inactive (quiet). Each has a hand-written expected reality box
  and primary action.
- **Rule 3 trace test:** every number in the rendered text and every chart value maps to a `Fact` with ≥ 1
  `EvidenceRef` (parse the PDF text; walk the doc).
- **Rule 2 test:** with each source removed in turn, nothing reads as 0; the affected sections say "not measured" /
  "not available this time".
- **Layout test:** maximum-content fixtures render to exactly 3 / 6 / 2 pages; no text below 7.5 pt; no clipped
  block (compare drawn bounds with frames).
- **Phrasing adversarial set (≥ 100 lines):** injected numbers, unearned praise, banned words, person-praise,
  invented companies; the filter must drop 100%.
- **Contract tests that copy the producers** (trap 9): each upstream client's fixtures are recorded from the real route
  of a running module, not written by hand; CI checks out the sibling repos (`ref: main`, with
  `WEPREPARE_READ_TOKEN`) and validates the fixtures against the producers' response models.
- **Headless look:** render web and PDF pages to PNG (Edge headless, as the shell's UI checks do) for the 6 golden
  students at 1280 and 1440 px; a person reads them before each release.
- **Manual QA script:** read three real students' reports aloud with them; ask the two pilot questions.

---

## 13. Metrics & acceptance gates

| ID | Gate |
|---|---|
| AC-24.1 | Schedule property suite passes; zero duplicate notifications in a 30-day soak with random restarts |
| AC-24.2 | 100% of numbers in the 6 golden reports trace to evidence (Rule 3) |
| AC-24.3 | With any single source missing, no section shows 0 for something unmeasured (Rule 2) |
| AC-24.4 | Every Full/Light issue has exactly one reality box and one primary action; every win and strength has a citation |
| AC-24.5 | Phrasing filter drops 100% of the adversarial set; reports are complete with the model off |
| AC-24.6 | PDFs are exactly 3 / 6 / 2 pages on maximum-content fixtures; minimum type 7.5 pt; every link resolves to a platform path |
| AC-24.7 | 99% of issues published by their due time (07:30 local) in a 15K-student load run; p95 compose ≤ 15 s |
| AC-24.8 | Erasure removes every M24 row and PDF for the student (verified by a full-table scan in the test) |
| AC-24.9 | **Pilot:** median "felt honest" ≥ 4/5 **and** median "made me want to act" ≥ 4/5, both, over ≥ 30 students × 2 issues; either alone fails |
| AC-24.10 | **Pilot:** ≥ 40% of primary actions committed to are done by the next issue; ≥ 60% of issues opened within 3 days |
| AC-24.11 | Every admin open creates an access row the student can see; the visibility line is on every rendered issue; a placement officer without a share gets 403 |
| AC-24.12 | Over 1,000 random monthly fixtures, the share card never contains a break point, the reality text, a role, a deadline, a company or an integrity fact |

---

## 14. Build order

| Day | Build | Done when |
|---|---|---|
| 1 | Repo from the platform template (Counselor's shape), module.json, PORTS row (8124/5224) in every PORTS.txt copy, guard, `/health` `/v1/deps` `/status`, `m24_` tables | Health green; tables migrate |
| 2 | Schedule engine (RFC 5545, windows, editions, tick, catch-up) + settings API | AC-24.1 property suite passes |
| 3 | Upstream clients for M04, M06, M13, M22 with **recorded** contract fixtures; snapshotting | Contract tests green against running modules |
| 4 | Remaining clients (M10, M17, M20, M16, M03, M01, M02/M15, M18); degradation per source | Rule 2 test passes with each source removed |
| 5 | Analysis: activity, edition, attributes, strengths, break points, small wins | Golden "steady" and "first" docs match |
| 6 | Analysis: where it drops, reality priority, role fit (M22 preview), plan, commitments | All 6 golden docs match; AC-24.4 |
| 7 | Phrasing: templates for every slot, the filter, optional model for 3 slots | AC-24.5 |
| 8 | PDF renderer: page system, components, fit algorithm, links, outline, QR | AC-24.6 on fixtures; headless PNGs read by a person |
| 9 | Monthly pages, incl. the numbers cover and its share card; web report and archive in the shell; Rovix notify; Today card; Rovix tour words | A full fortnight → monthly cycle runs on Varun's seeded data |
| 10 | Admin view, shares, access log and the visibility line, erasure, feedback taps; load run; QA script | AC-24.7, AC-24.8, AC-24.11; ready for the pilot |

---

## 15. Open decisions

**Decided by the user, 2026-12-03:**
- **The closing note is signed "— WePrepare"**, not by the M16 mentor persona (§6.4, FR-24.22).
- **Admins can see every report** by default, disclosed on every issue and logged in the student's access log; a
  placement officer sees one only when the student shares it (§2.9, FR-24.27).
- **The Monthly edition has six pages**, opening with "Your month in numbers", the one page made to be shared, and
  only by the student (§2.5, FR-24.33).

**Still open:**
1. **M19's student longitudinal dashboard (FR-19.13) and this module.** Proposal: M24 owns the periodic report; M19,
   when built, owns the always-on dashboard and its Evidence Ledger, and M24 then reads the ledger instead of
   modules one by one. Until then, M24 reads modules directly (§6.2).
2. **Default schedule per institution.** 2nd & 4th Monday at 07:30 is the user's default; a college may prefer the
   day after its weekly test. The student can always override (FR-24.2).
3. **Peer comparison.** Off (proposed). If an institution enables it: campus level only, k ≥ 20, as a range ("most
   students at your stage are between…"), never a rank, and never on the share card.
4. **Email / WhatsApp delivery.** Not in v1: no mail infrastructure exists. Rovix + Today + PDF.
5. **Model for phrasing.** Off by default (§11); which model and quota when an institution turns it on.
6. **Language.** English in v1; vernacular summaries would follow M17's P2 vernacular work.

---

## 16. References: what we took, and what we refused

| Reference | What it does well | What M24 takes | What M24 refuses |
|---|---|---|---|
| Hattie & Timperley, *The Power of Feedback* (2007) | Feedback answers three questions: where am I going, how am I going, where to next; task/process/self-regulation levels work, self-level praise doesn't | One page per question; praise the process, never the person | Person-level praise ([BERA summary](https://www.bera.ac.uk/blog/how-to-optimise-the-use-of-hattie-and-timperleys-feedback-levels-for-student-learning)) |
| Yeager et al., "wise feedback" (2014) | A note of high standards plus assurance the student can meet them raised revision rates (88% vs 34% in one group) | The closing note's form: the bar, then the evidence for belief | Reassurance without a standard ([SPARQ](https://sparq.stanford.edu/solutions/wise-critiques-help-students-succeed), [paper](https://sparq.stanford.edu/sites/g/files/sbiybj19021/files/media/file/yeager_et_al._2014_-_breaking_the_cycle_of_mistrust.pdf)) |
| Amabile & Kramer, *The Progress Principle* (2011) | Progress on meaningful work is the strongest motivator; small wins count; setbacks weigh 2–3× more | Wins first, cited; one setback, never first; a way through attached | Leading with what went wrong ([HBS Working Knowledge](https://www.library.hbs.edu/working-knowledge/how-small-wins-unleash-creativity)) |
| WHOOP Weekly / Monthly Performance Assessment | A Monday recap; unlocks only after enough data; the monthly turns the weekly scatter into a time series | Monday default; the edition thresholds; monthly trend pages | Opaque composite scores ([WHOOP](https://whoop.com/thelocker/new-feature-weekly-performance-assessment), [monthly](https://www.whoop.com/thelocker/monthly-performance-assessment)) |
| Chess.com / Lichess Insights | Accuracy by game phase shows *where* play breaks (e.g., opening 93 → middlegame 79) | "Where your answers drop" panels by difficulty, minute and pressure | Paywalled depth: here it is everyone's ([Chess.com Insights](https://support.chess.com/en/articles/8708925-what-is-insights-on-chess-com)) |
| Spotify Wrapped, Strava Year in Sport | The reader as protagonist; story over charts; bold type and big numbers | Page 1 as a poster; hero numerals; the headline sentence | Default share cards: they can reveal more than intended; any sharing is opt-in ([UX Collective](https://uxdesign.cc/before-you-ship-your-wrapped-this-year-a0a47ee191f8), [Juice Analytics](https://www.juiceanalytics.com/writing/how-year-in-review-personalized-data-storytelling-became-a-business-strategy)) |
| Gallup CliftonStrengths | Develop from strengths; each strength's "balcony" and "basement" | Strengths first; the "watch for" line on a strength | Personality typing: we describe behaviour, not type ([Gallup](https://www.gallup.com/cliftonstrengths/en/251207/balconies-basements-strength-ever-problem.aspx)) |
| NWEA MAP Growth Student Profile | A growth target as a *direction*; "on track / not on track" against a projection | The monthly direction page and its on-track label | Projections presented as certainty ([NWEA](https://www.nwea.org/blog/2026/lets-put-the-student-back-in-the-map-growth-student-profile-report/)) |
| Grammarly weekly insights email | Monday cadence; different versions for light and heavy users; streaks; tips | Editions by evidence volume | "More productive than 84% of users": peer percentiles and streak mechanics ([Grammarly](https://www.grammarly.com/blog/product/introducing-grammarly-insights/), [archive](https://reallygoodemails.com/emails/youve-reached-a-new-weekly-streak-milestone/text)) |
| Stephen Few (bullet graphs), Edward Tufte (sparklines, small multiples) | Dense, honest charts with identical scales | Role-fit bullet graphs; communication sparklines; drop panels | Decorative charts, gauges, radar plots |
| This platform: M19 §2.2, M16 FR-16.1–16.19, M17's phrasing filter, M06's qbank PDF | Never-show list; deterministic diagnosis; filter for model text; the PDF design language | All of them, cited where used | Re-implementing any of them |

---

## 17. Needs from other modules

| Module | Need | Until then |
|---|---|---|
| M14 GD Arena | A service route (or forwarded identity) for a student's GD history: `/api/v1/me/history` is behind GD's own login today | Group presence "not measured" |
| M07 Live Coding | A per-candidate list of coding turns with verdicts (its routes are turn-scoped today) | Problem solving uses M04's coding evidence only |
| M22 Follow Your Goal | Optional: a batch role-fit route (readiness for N roles in one call) | ≤ 6 `POST /preview` calls per issue, cached |
| M15 Company Guider | Upcoming drives for the companies in a student's goals (dates and round topics) | M22 goal deadlines only |
| M10 Aptitude | Write results to M04 (its page says "not yet written to your skill profile") | M24 reads M10 directly for the aptitude attribute |
| M21 Rovix | Tour words for `/reports` | The tour's coverage test will fail until added, by design |
| Shell | Menu entry, page routes, proxy noun `analysis` (no collision with any noun as of 2026-12-03), Today card | — |
| PORTS.txt (every full copy) | `M24 Student In-Depth Analysis 8124 5224` | Day 1 |

---

## 18. Build notes (2026-12-03): where the build departed from this spec, and why

Built the same day, read against the shipped modules (fixtures recorded live). Each departure follows the
"read, don't re-derive" rule; the spec above is otherwise what was built.

- **Attributes use Core's mastery states**, not shown/moving/claimed: `ai_core.mastery.MasteryState` with its
  own labels ("strong", "solid", "needs work", "just started") and textures, which survive greyscale. Role fit
  keeps M22's split (demonstrated / in progress / claimed / unassessed). "Core CS knowledge" became
  **Technical knowledge** (M04 domains cs_core, system_design, tooling, ml); "Composure" became **Composure
  under follow-up** (behavioural concepts plus how M06 answers held when followed up).
- **The deadline arithmetic is M22's**: its goal plan already returns `pace` (measured and planned hours a
  week, projected finish, weeks late, hours needed). M24 reads it.
- **A seventh reality rule**, last in the order: the plan has not started (no hours logged).
- **"Where it drops" ships with one axis**, how far answers held through follow-ups (M06 `depth_reached` /
  `break_depth`). M06 transcripts carry no per-turn time or item difficulty yet; those axes join when they do.
  A bucket needs 3 answers; the cliff is the biggest fall.
- **A full edition whose page 2 would be empty becomes light**: Varun's recorded data had 7 short sessions and
  nothing repeated, so two honest pages, not three.
- **The first action is a first step**: a plan topic offers its first 45 minutes and names its total hours.
- **M06 gaps arrive as "topic: what happened"**; the topic names the break point and the rest describes it.
- **Templates only**: no model is wired; the phrasing filter runs as a test on every sentence.
- **Commitments resolve by kind** (a mock in the window, plan hours logged, drills done increased, a section
  taken, the topic answered again).
- **Design revised 2026-12-04** after studying reference reports (Piktochart's student report card and monthly
  report, Visme's annual report card, WHOOP's ring metrics, Venngage's dark monthly report). What they share,
  and what the PDF and the web report now do: warm paper with white cards; a deep-green hero band on page 1
  with the goal-readiness **ring** and the four numbers on cards riding its edge; a title band on every page;
  numbered section strips; **gold** for what was earned, Core's amber for "needs work"; strengths and break
  points as tinted panels with accent edges; topics as chips; the fortnight as a day strip; roles as rings; the
  one thing on a forest card with a gold button; the closing note on a card with a gold edge; the monthly cover
  as a full colour field. Type scale: headline 30 pt, stepping to 27 or 24 only when a headline needs four
  lines (never truncated), h1 22, quote 16; the rest as §6.5.2.
