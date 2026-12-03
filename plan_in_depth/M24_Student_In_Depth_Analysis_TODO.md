# M24 — TODO · Student In-Depth Analysis (the Fortnight and Monthly Reports)

> **Completion: 80%** — 23 of 33 functional requirements met, 7 partly, 3 not started (`(23 + ½ × 7) ÷ 33`,
> counted 2026-12-03 against the spec's §4). The backend, the analysis, the phrasing and the PDF are built and
> tested (53 tests, ruff clean) and were run live against M04, M06, M10, M17, M20, M21 and M22 for Varun: a
> 3-page report in 2.3 s, its notification in his Rovix feed. **The student-facing page in the shell is not built
> yet** (FR-24.24), so today a report is read as its PDF or its JSON.

Task list for taking **M24** to 100% of [M24_Student_In_Depth_Analysis.md](M24_Student_In_Depth_Analysis.md).

## Requirements

| FR | | State |
|---|---|---|
| 24.1 | RFC 5545 schedule, 2nd & 4th Monday default, any weekday, every-14-days, local time | ✅ `schedule.py`, property tests |
| 24.2 | Institution default; student changes it; next four previewed; non-14-day windows labelled | 🟡 env default only: no `PUT /institution/schedule` yet |
| 24.3 | Issues computed, catch-up once, never twice | ✅ `compose.tick`, unique (candidate, due) |
| 24.4 | Window rules (since last issue; first since joining ≤ 35 d; < 7 d skipped) | ✅ |
| 24.5 | Every second issue monthly | ✅ |
| 24.6 | Editions full / light / quiet / first | ✅ (and a full edition with an empty page 2 becomes light) |
| 24.7 | Inputs snapshotted; issue immutable once published | ✅ `m24_snapshot` |
| 24.8 | Each source optional, named when missing | ✅ |
| 24.9 | Eight attributes as states, delta, not measured ≠ 0 | ✅ Core's `MasteryState`, labels and textures |
| 24.10 | ≤ 3 earned strengths, cited | ✅ |
| 24.11 | ≤ 3 break points by role impact × blocks × recency | ✅ (M06 gaps parsed "topic: detail", deduped against concepts) |
| 24.12 | "Where it drops" panels | 🟡 one axis (follow-up depth); difficulty, minute and pressure need data M06 doesn't send yet |
| 24.13 | ≤ 3 small wins before the reality | ✅ |
| 24.14 | Exactly one reality, by the written priority | ✅ (+ "plan not started" as the last rule) |
| 24.15 | Roles: goal, 2 within reach, 1 stretch, from M22's catalogue and previews | ✅ |
| 24.16 | ≤ 3 actions, 1 primary, minutes and a link | ✅ |
| 24.17 | Commit to an action; the next issue resolves it | 🟡 API and resolution built; no button until the web page exists |
| 24.18 | The one line that cost the most | 🟡 quote and link; the audio link (M11) not yet |
| 24.19 | Communication sparklines from M17 | ✅ (one counter version per line) |
| 24.20 | Monthly pages | ✅ numbers cover, calendar, readiness series, biggest move / stuck point (M04 trajectory), direction |
| 24.21 | Deterministic analysis; numbers only from facts; works with no model | ✅ templates only; the filter is a test |
| 24.22 | Wise-feedback closing note, signed "— WePrepare" | ✅ |
| 24.23 | PDF: exact pages, type scale, links, outline, QR | ✅ 3 / 6 / 2 |
| 24.24 | Web report at `/reports/:id` in the shell | ⬜ **next** |
| 24.25 | Rovix notification + Today card | 🟡 notification ✅ (live); Today card ⬜ |
| 24.26 | Archive; compare two issues | 🟡 archive ✅; compare ⬜ |
| 24.27 | Visibility: admin by default (logged), officer by share, disclosure | ✅ `access.py` on Core's `may_see` |
| 24.28 | M18 exclusions | ⬜ M18's routes are per session; needs a per-student list |
| 24.29 | Erasure | 🟡 M24's own `DELETE` ✅; not yet triggered by M04's forget-me |
| 24.30 | Two-tap feedback | ✅ API (the taps live on the web page) |
| 24.31 | No peer comparison by default | ✅ (none exists) |
| 24.32 | Never a probability; on track / not yet | ✅ |
| 24.33 | Share card from the numbers page | ⬜ |

## Next, in order

1. ⬜ **The page in the shell** (`/reports`, `/reports/:id`, under Progress → "Your reports"): the same document,
   expandable evidence, the commit button, the two taps, the share card, the schedule settings with the
   four-date preview, the access log. Rovix tour words for `/reports` (its menu test will insist).
2. ⬜ Today card while the latest issue is under 7 days old.
3. ⬜ `PUT /v1/analysis/institution/schedule` (placement-cell admin).
4. ⬜ Erasure on M04's forget-me; M18 exclusions once M18 can list a student's excluded sessions.
5. ⬜ PORTS row in every PORTS.txt copy (PRs opened 2026-12-03) and the shell's proxy noun `analysis`.

## Needs from other modules (spec §17)

M14 a service route for a student's GD history · M07 a per-candidate list of coding turns · M15 upcoming drives
per student · M10 writing results to M04 · M22 (optional) batch role fit · M06 timing and item difficulty per
turn, for the other "where it drops" axes.
