/**
 * /reports/:issueId — the report, on the web (spec §6.5.6). The same document, order and design as the PDF
 * (revised 2026-12-04 from reference reports): a forest hero band with the goal-readiness ring and the four
 * numbers on cards riding its edge; numbered strips; gold for what was earned; tinted panels for strengths
 * and break points; chips and a day strip; role rings; the one thing on a forest card. On top of the PDF:
 * every piece of evidence opens where it came from, the primary action can be committed to, and two taps say
 * whether it felt honest and whether it made the student want to act (the pilot's measure).
 */

import { useState } from "react";
import { Link, useParams } from "react-router-dom";

import { Button, EmptyState, ErrorNote, Icon, Spinner, detailOf } from "@ai/core";

import { openPdf, useCommit, useFeedback, useReport } from "../api";
import type { Action, ReportDoc, Role } from "../types";
import { FOREST, GOLD, MINT, Ring, Spark, StateBar, Strip, Swatch, shortDay } from "./bits";

export function ReportView() {
  const { issueId } = useParams();
  const report = useReport(issueId);
  if (report.isLoading) return <Spinner label="Opening your report" />;
  if (report.error || !report.data)
    return (
      <div className="p-8">
        <ErrorNote message={detailOf(report.error, "This report couldn't be opened.")} />
      </div>
    );
  const doc = report.data.doc;
  if (doc.edition === "quiet")
    return (
      <div className="mx-auto max-w-3xl px-6 py-10">
        <EmptyState title="Nothing new to report">{doc.text.quiet_note}</EmptyState>
      </div>
    );
  return <Report doc={doc} issueId={report.data.id} />;
}

const goalRole = (doc: ReportDoc) => doc.roles.find((r) => r.relation === "goal");

function Report({ doc, issueId }: { doc: ReportDoc; issueId: string }) {
  const t = doc.text;
  const full = doc.edition === "full";
  return (
    <article className="mx-auto max-w-5xl space-y-10 px-6 pb-12 pt-6">
      <Hero doc={doc} issueId={issueId} />
      {doc.kind === "monthly" && doc.monthly && <MonthNumbers doc={doc} />}

      <section aria-label="What you earned" className="space-y-3">
        <Strip n="1" title="What you earned" tone="gold" />
        {doc.wins.length ? (
          <ul className="space-y-2">
            {doc.wins.map((w) => {
              const link = doc.facts[w.fact]?.evidence?.[0]?.link;
              return (
                <li key={w.fact} className="flex items-center gap-3">
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-white" style={{ background: GOLD }}>
                    <Icon name="check" size={14} />
                  </span>
                  {link ? (
                    <Link to={link} className="text-[0.95rem] text-ink hover:text-brand">
                      {w.text}
                    </Link>
                  ) : (
                    <span className="text-[0.95rem] text-ink">{w.text}</span>
                  )}
                </li>
              );
            })}
          </ul>
        ) : (
          <p className="text-sm text-ink-soft">Nothing to name yet: a win here is a topic that held or a commitment you kept.</p>
        )}
      </section>

      {t.reality && (
        <section aria-label="The reality" className="relative overflow-hidden rounded-2xl border border-line bg-surface py-5 pl-7 pr-6 text-ink">
          <span aria-hidden className="absolute inset-y-0 left-0 w-1.5" style={{ background: GOLD }} />
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="text-xs font-semibold uppercase tracking-wide" style={{ color: GOLD }}>
              The reality
            </p>
            <a href="#next" className="text-xs font-medium text-brand">
              The way through is below ↓
            </a>
          </div>
          <p className="mt-2 text-lg leading-relaxed">{t.reality}</p>
        </section>
      )}

      <section aria-label="Your eight attributes" className="space-y-4">
        <Strip
          n="2"
          title="Your eight attributes"
          right={
            <ul className="hidden flex-wrap gap-3 text-xs text-ink-faint md:flex">
              {[["strong", "solid-green-full"], ["solid", "solid-green"], ["needs work", "solid-amber"], ["just started", "hatched"], ["not measured", "not_measured"]].map(
                ([label, tex]) => (
                  <li key={label} className="flex items-center gap-1.5">
                    <Swatch texture={tex} />
                    {label}
                  </li>
                ),
              )}
            </ul>
          }
        />
        <div className="grid gap-3 md:grid-cols-2">
          {doc.attributes.map((attr) => (
            <div key={attr.id} className="rounded-xl border border-line bg-surface px-4 py-3">
              <p className="text-sm font-semibold text-ink">{attr.name}</p>
              <div className="mt-2">
                <StateBar segments={attr.segments} notMeasured={attr.not_measured} paceShare={attr.pace_share} label={attr.name} />
              </div>
              <p className="mt-1.5 text-xs text-ink-faint">{attr.delta_text || attr.note}</p>
            </div>
          ))}
        </div>
        {t.light_note && <p className="text-sm italic text-ink-faint">{t.light_note}</p>}
      </section>

      {full && <Behind doc={doc} />}
      {doc.kind === "monthly" && doc.monthly && <Month doc={doc} />}
      <Next doc={doc} issueId={issueId} />
    </article>
  );
}

function Hero({ doc, issueId }: { doc: ReportDoc; issueId: string }) {
  const t = doc.text;
  const a = doc.activity;
  const goal = goalRole(doc);
  const stats: [number | string, string][] = [
    [a.sessions, "sessions"],
    [a.minutes, "minutes in interviews"],
    [a.new_concepts.length, "topics marked for the first time"],
    [a.days, `days you practised, of ${doc.window.days}`],
  ];
  return (
    <header>
      <div className="relative overflow-hidden rounded-3xl px-8 pb-20 pt-7 text-white" style={{ background: FOREST }}>
        <div
          aria-hidden
          className="pointer-events-none absolute inset-y-0 right-0 w-1/2 opacity-[0.07]"
          style={{ backgroundImage: "repeating-linear-gradient(45deg, #fff 0 3px, transparent 3px 12px)" }}
        />
        <div className="relative flex flex-wrap items-center justify-between gap-3">
          <p className="text-xs font-semibold uppercase tracking-wide" style={{ color: MINT }}>
            WePrepare · {doc.kind === "monthly" ? "Monthly report" : "Fortnight report"} · Issue {doc.issue_no} · {t.window}
          </p>
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => void openPdf(issueId)}
              className="inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-sm font-semibold"
              style={{ background: GOLD, color: FOREST }}
            >
              <Icon name="document" size={14} /> PDF
            </button>
            <Link to="/reports" className="text-sm" style={{ color: MINT }}>
              All reports
            </Link>
          </div>
        </div>
        <div className="relative mt-6 flex flex-wrap items-center justify-between gap-8">
          <div className="min-w-0 max-w-2xl flex-1">
            <h1 className="text-4xl font-light leading-tight md:text-5xl">{t.headline}</h1>
            {t.goal_line && <p className="mt-4 text-sm" style={{ color: MINT }}>{t.goal_line}</p>}
            {(t.first_note || t.window_note) && (
              <p className="mt-1 text-xs italic" style={{ color: MINT }}>
                {t.first_note ?? t.window_note}
              </p>
            )}
          </div>
          {goal ? (
            <div className="flex flex-col items-center gap-2">
              <Ring
                size={140}
                stroke={11}
                track="#1B5A46"
                label={`${goal.readiness}% ready for ${goal.name}`}
                parts={[
                  { pct: goal.demonstrated, color: GOLD },
                  { pct: goal.in_progress, color: MINT },
                ]}
              >
                <span className="text-3xl font-semibold tabular-nums">{goal.readiness}%</span>
              </Ring>
              <p className="text-xs" style={{ color: MINT }}>
                ready for
              </p>
              <Link to={goal.link} className="max-w-[11rem] text-center text-sm font-semibold text-white hover:underline">
                {goal.name}
              </Link>
            </div>
          ) : null}
        </div>
      </div>
      <div className="relative -mt-12 grid grid-cols-2 gap-3 px-4 md:grid-cols-4">
        {stats.map(([value, caption], i) => (
          <div key={caption} className="rounded-2xl border border-line bg-surface px-5 py-4 shadow-card">
            <span className="block h-1 w-6 rounded-full" style={{ background: i === 0 ? GOLD : "var(--color-brand)" }} />
            <p className={`mt-2 text-4xl font-semibold tabular-nums ${value === 0 ? "text-ink-faint" : "text-ink"}`}>{value}</p>
            <p className="mt-1 text-xs text-ink-faint">{caption}</p>
          </div>
        ))}
      </div>
    </header>
  );
}

function Panel({ title, tone, children }: { title: string; tone: "brand" | "amber"; children: React.ReactNode }) {
  const edge = tone === "brand" ? "var(--color-brand)" : "var(--color-mastery-weak)";
  // Mixed into the page's surface, so it is a quiet tint in dark too (round 3: these were pale boxes on the night page).
  const tint = `color-mix(in srgb, ${edge} 12%, var(--color-surface))`;
  return (
    <div className="relative overflow-hidden rounded-2xl py-5 pl-7 pr-5" style={{ background: tint }}>
      <span aria-hidden className="absolute inset-y-0 left-0 w-1.5" style={{ background: edge }} />
      <p className="text-xs font-semibold uppercase tracking-wide" style={{ color: edge }}>
        {title}
      </p>
      <div className="mt-3 space-y-4 text-ink">{children}</div>
    </div>
  );
}

function Behind({ doc }: { doc: ReportDoc }) {
  const t = doc.text;
  const dates = new Set(doc.activity.dates ?? []);
  // The report says which days to draw, in the student's own calendar; one written before 25 Dec 2026 has only its window.
  const end = new Date(doc.window.end);
  const n = Math.min(doc.window.days, 21);
  const isos =
    doc.activity.strip ??
    Array.from({ length: n }, (_, i) => new Date(end.getTime() - (n - i) * 86400000).toISOString().slice(0, 10));
  const days = isos.map((iso) => ({ iso, letter: "SMTWTFS"[new Date(`${iso}T00:00:00Z`).getUTCDay()] }));
  return (
    <section aria-label="What is behind it" className="space-y-8">
      <div className="relative overflow-hidden rounded-2xl px-7 py-5 text-white" style={{ background: FOREST }}>
        <div aria-hidden className="absolute inset-y-0 right-0 w-2/5 opacity-[0.07]" style={{ backgroundImage: "repeating-linear-gradient(45deg, #fff 0 3px, transparent 3px 12px)" }} />
        <h2 className="relative text-3xl font-light">
          <span style={{ color: GOLD }}>02</span> What is behind it
        </h2>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <Panel title="Strengths · earned" tone="brand">
          {doc.strengths.length ? (
            doc.strengths.map((s, i) => (
              <div key={s.concept_id}>
                <p className="font-semibold">
                  {i + 1} {s.name}
                </p>
                {s.quote?.quote && (
                  <Link to={s.quote.link} className="mt-1 block font-voice italic hover:underline">
                    “{s.quote.quote}”
                  </Link>
                )}
                <p className="text-xs text-ink-soft">
                  {s.observations} marked answers · {s.trend}
                </p>
              </div>
            ))
          ) : (
            <p className="text-sm text-ink-soft">{t.no_strength}</p>
          )}
        </Panel>
        <Panel title="Where it breaks" tone="amber">
          {doc.breaks.length ? (
            doc.breaks.map((b, i) => (
              <div key={b.fact}>
                <p className="font-semibold">
                  {i + 1} {b.name}
                </p>
                <p className="text-sm text-ink-soft">
                  {[
                    b.session && !b.concept_id && b.at ? `Didn't hold in your ${shortDay(b.at)} interview` : null,
                    b.detail,
                    b.label ? `Your skill graph says: ${b.label}` : null,
                    b.blocks ? `it blocks ${b.blocks} other topic${b.blocks === 1 ? "" : "s"}` : null,
                    b.weight ? "your goal needs it" : null,
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                </p>
                {b.quote?.quote && (
                  <Link to={b.quote.link} className="mt-1 block font-voice italic hover:underline">
                    “{b.quote.quote}”
                  </Link>
                )}
              </div>
            ))
          ) : (
            <p className="text-sm text-ink-soft">{t.no_break}</p>
          )}
        </Panel>
      </div>

      {doc.marked.length > 0 && (
        <div className="space-y-3">
          <Strip n="◆" title="Topics marked most recently" right={<Link to="/skills" className="text-xs font-medium text-brand">Your skill graph →</Link>} />
          <ul className="flex flex-wrap gap-2">
            {doc.marked.map((m) => (
              <li key={m.concept_id}>
                <Link to="/skills" className="flex items-center gap-2 rounded-full border border-line bg-surface px-3 py-1.5 text-xs text-ink hover:border-brand">
                  <Swatch texture={m.texture} />
                  {m.name} <span className="text-ink-faint">· {m.label}</span>
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}

      {days.length > 0 && (
        <div className="space-y-3">
          <Strip n="◷" title="Your fortnight, day by day" tone="gold" right={<span className="text-xs text-ink-faint">{doc.activity.days} of {doc.window.days} days</span>} />
          <div className="flex gap-1.5">
            {days.map((d) => (
              <div key={d.iso} className="flex flex-1 flex-col items-center gap-1">
                <span
                  title={d.iso}
                  className={`aspect-square w-full max-w-8 rounded-md border ${dates.has(d.iso) ? "border-transparent" : "border-line bg-surface"}`}
                  style={dates.has(d.iso) ? { background: "var(--color-brand)" } : undefined}
                />
                <span className="text-[0.65rem] text-ink-faint">{d.letter}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {doc.drops.map((panel) => (
        <div key={panel.axis} className="space-y-2 rounded-2xl border border-line bg-surface px-5 py-4">
          <p className="text-xs font-semibold uppercase tracking-wide text-ink-faint">{panel.title}</p>
          {panel.buckets.map((b) => (
            <div key={b.label} className="grid grid-cols-[9rem_1fr_6rem] items-center gap-3 text-sm">
              <span className="text-ink">{b.label}</span>
              <span className="h-2.5 rounded-full" style={{ width: `${b.rate}%`, background: b.label === panel.cliff ? "var(--color-mastery-weak)" : "var(--color-mastery-ok)" }} />
              <span className="text-xs tabular-nums text-ink-faint">
                {b.rate}% ({b.n})
              </span>
            </div>
          ))}
          <p className="text-sm italic text-ink-faint">The cliff is at the {panel.cliff}.</p>
        </div>
      ))}

      {doc.one_line && (
        <figure className="relative overflow-hidden rounded-2xl border border-line bg-surface py-5 pl-16 pr-6 shadow-card">
          <span aria-hidden className="absolute inset-y-0 left-0 w-1.5" style={{ background: "var(--color-mastery-weak)" }} />
          <span aria-hidden className="absolute left-6 top-6 font-voice text-6xl leading-none" style={{ color: GOLD }}>
            “
          </span>
          <p className="text-xs font-semibold uppercase tracking-wide text-[var(--color-mastery-weak)]">The one line that cost you most</p>
          <blockquote className="mt-2 font-voice text-2xl italic leading-snug text-ink">
            <Link to={doc.one_line.link} className="hover:text-brand">
              {doc.one_line.quote}”
            </Link>
          </blockquote>
          <figcaption className="mt-2 text-xs text-ink-faint">Asked: {doc.one_line.question}</figcaption>
        </figure>
      )}

      <div className="space-y-3">
        <Strip n="♪" title="How you sounded" />
        {Object.keys(doc.sounded.series).length > 0 && (
          <div className="grid gap-3 md:grid-cols-3">
            {Object.entries(doc.sounded.series).map(([k, s]) => (
              <div key={k} className="rounded-xl border border-line bg-surface px-4 py-3">
                <Spark values={s.values} label={s.label} />
              </div>
            ))}
          </div>
        )}
        {t.sounded && (
          <p className="rounded-xl bg-brand-soft px-4 py-3 text-sm text-ink">
            {t.sounded}{" "}
            <Link to="/coach" className="font-medium text-brand">
              Your coach →
            </Link>
          </p>
        )}
      </div>
    </section>
  );
}

function MonthNumbers({ doc }: { doc: ReportDoc }) {
  const m = doc.monthly!;
  return (
    <section aria-label="Your month in numbers" className="relative overflow-hidden rounded-3xl px-8 py-8 text-white" style={{ background: FOREST }}>
      <div aria-hidden className="absolute inset-0 opacity-[0.05]" style={{ backgroundImage: "repeating-linear-gradient(45deg, #fff 0 3px, transparent 3px 14px)" }} />
      <p className="relative text-xs font-semibold uppercase tracking-wide" style={{ color: GOLD }}>
        Your month in numbers · {m.days} days
      </p>
      <div className="relative mt-4 grid gap-6 md:grid-cols-3">
        {m.numbers.map((n) => (
          <div key={n.unit}>
            <p className="text-6xl font-semibold tabular-nums" style={{ color: GOLD }}>
              {n.value}
            </p>
            <span className="mt-2 block h-0.5 w-7" style={{ background: GOLD }} />
            <p className="mt-2 text-sm">{n.unit}</p>
          </div>
        ))}
      </div>
      {m.wins.length > 0 && (
        <ul className="relative mt-6 space-y-2">
          {m.wins.map((w) => (
            <li key={w} className="flex items-center gap-3 text-lg">
              <span className="flex h-6 w-6 items-center justify-center rounded-full" style={{ background: GOLD, color: FOREST }}>
                <Icon name="check" size={14} />
              </span>
              {w}
            </li>
          ))}
        </ul>
      )}
      {m.best_day && <p className="relative mt-5 text-2xl font-light">{m.best_day}s were your day.</p>}
    </section>
  );
}

function Month({ doc }: { doc: ReportDoc }) {
  const m = doc.monthly!;
  if (!m.biggest_move && !m.stuck) return null;
  return (
    <section aria-label="Your month" className="grid gap-4 md:grid-cols-2">
      {m.biggest_move && (
        <Panel title="The month's biggest move" tone="brand">
          <p className="text-lg">{m.biggest_move.text}</p>
        </Panel>
      )}
      {m.stuck && (
        <Panel title="The month's stuck point" tone="amber">
          <p className="text-lg">{m.stuck.text}</p>
        </Panel>
      )}
    </section>
  );
}

function RoleCard({ role }: { role: Role }) {
  const tag = { goal: "your goal", within_reach: "within reach", stretch: "stretch", other: "" }[role.relation];
  return (
    <div className="flex flex-col items-center gap-2 rounded-2xl border border-line bg-surface px-4 py-5 text-center shadow-card">
      <Ring
        size={96}
        stroke={9}
        label={`${role.name}: ${role.readiness}% ready`}
        parts={[
          { pct: role.demonstrated, color: "var(--color-brand)" },
          { pct: role.in_progress, color: MINT },
          { pct: role.claimed, color: "#FBF1D8" },
        ]}
      >
        <span className="text-xl font-semibold tabular-nums text-ink">{role.readiness}%</span>
      </Ring>
      <Link to={role.link} className="font-semibold text-ink hover:text-brand">
        {role.name}
      </Link>
      <div className="flex items-center gap-2 text-xs">
        {tag && (
          <span className={`rounded-full px-2 py-0.5 font-semibold ${role.relation === "goal" ? "bg-brand text-on-brand" : "bg-brand-soft text-brand"}`}>{tag}</span>
        )}
        {role.postings ? <span className="text-ink-faint">{role.postings} posting{role.postings === 1 ? "" : "s"}</span> : null}
      </div>
    </div>
  );
}

function Next({ doc, issueId }: { doc: ReportDoc; issueId: string }) {
  const t = doc.text;
  const primary = doc.actions.find((x) => x.primary);
  const others = doc.actions.filter((x) => !x.primary);
  return (
    <section id="next" aria-label="Where to next" className="space-y-8">
      <div className="relative overflow-hidden rounded-2xl px-7 py-5 text-white" style={{ background: FOREST }}>
        <div aria-hidden className="absolute inset-y-0 right-0 w-2/5 opacity-[0.07]" style={{ backgroundImage: "repeating-linear-gradient(45deg, #fff 0 3px, transparent 3px 12px)" }} />
        <h2 className="relative text-3xl font-light">
          <span style={{ color: GOLD }}>03</span> Where to next
        </h2>
      </div>
      {doc.roles.length > 0 && (
        <div className="space-y-3">
          <Strip n="◎" title="Roles your evidence fits today" />
          <div className="grid gap-3" style={{ gridTemplateColumns: `repeat(${Math.min(doc.roles.length, 4)}, minmax(0, 1fr))` }}>
            {doc.roles.slice(0, 4).map((r) => (
              <RoleCard key={r.role_id} role={r} />
            ))}
          </div>
          <p className="text-xs italic text-ink-faint">
            Rings count what you have shown at your target level, not what is on your resume. Green: shown · light: on its way ·
            gold: only claimed.
          </p>
        </div>
      )}

      {primary && <OneThing primary={primary} others={others} issueId={issueId} />}

      <div className="flex flex-wrap gap-2 text-sm">
        {doc.commitments_last.length > 0 && <span className="text-ink-faint">Last time you said you'd:</span>}
        {doc.commitments_last.map((c) => (
          <span
            key={c.action_key}
            className={`rounded-full px-3 py-1 text-xs font-medium ${c.outcome === "done" ? "bg-brand-soft text-brand" : "bg-[color-mix(in_srgb,var(--color-mastery-weak)_14%,transparent)] text-[var(--color-mastery-weak)]"}`}
          >
            {c.outcome === "done" ? "✓" : "✗"} {c.title}
          </span>
        ))}
      </div>
      {doc.coming_up.length > 0 && (
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span className="text-ink-faint">Coming up:</span>
          {doc.coming_up.map((c) => (
            <span key={c.label} className="rounded-full bg-surface-sunken px-3 py-1 text-xs font-medium text-ink">
              {shortDay(c.date)} · {c.label} · {c.days} days
            </span>
          ))}
        </div>
      )}

      {t.closing && (
        <blockquote className="relative overflow-hidden rounded-2xl border border-line bg-surface py-6 pl-8 pr-6 shadow-card">
          <span aria-hidden className="absolute inset-y-0 left-0 w-1.5" style={{ background: GOLD }} />
          <p className="text-xl font-light leading-relaxed text-ink">{t.closing}</p>
          <p className="mt-2 text-right font-serif italic text-ink-soft">— {t.signature}</p>
        </blockquote>
      )}

      <Feedback issueId={issueId} />

      <footer className="space-y-1 border-t border-line pt-4 text-xs text-ink-faint">
        <p>{t.method}</p>
        <p>
          {t.visibility}{" "}
          <Link to="/reports/settings#access" className="font-medium text-brand">
            Your access log
          </Link>
        </p>
      </footer>
    </section>
  );
}

function OneThing({ primary, others, issueId }: { primary: Action; others: Action[]; issueId: string }) {
  const commit = useCommit(issueId);
  const [picked, setPicked] = useState<string[]>([primary.key]);
  const done = commit.isSuccess;
  return (
    <div className="space-y-3">
      <div className="relative overflow-hidden rounded-2xl px-7 py-6 text-white" style={{ background: FOREST }}>
        <div aria-hidden className="absolute inset-y-0 right-0 w-2/5 opacity-[0.06]" style={{ backgroundImage: "repeating-linear-gradient(45deg, #fff 0 3px, transparent 3px 12px)" }} />
        <p className="relative text-xs font-semibold uppercase tracking-wide" style={{ color: GOLD }}>
          The one thing · next 14 days
        </p>
        <h3 className="relative mt-2 text-2xl font-light">{primary.title}</h3>
        <p className="relative mt-1 text-sm" style={{ color: MINT }}>
          {primary.detail}
        </p>
        <div className="relative mt-4 flex flex-wrap items-center gap-3">
          <Link to={primary.link} className="inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm font-semibold" style={{ background: GOLD, color: FOREST }}>
            Start · {primary.minutes} min <Icon name="arrowRight" size={14} />
          </Link>
          <Button variant="secondary" size="sm" disabled={done || commit.isPending} onClick={() => commit.mutate(picked)}>
            {done ? "Saved: the next report says whether it happened" : "I'll do this"}
          </Button>
        </div>
        {commit.error && <ErrorNote message={detailOf(commit.error, "That couldn't be saved.")} />}
      </div>
      {others.length > 0 && (
        <div className="grid gap-3 md:grid-cols-2">
          {others.map((o) => (
            <label key={o.key} className="flex items-start gap-3 rounded-xl border border-line bg-surface px-4 py-3 text-sm">
              <input
                type="checkbox"
                className="mt-1"
                disabled={done}
                checked={picked.includes(o.key)}
                onChange={(e) => setPicked((p) => (e.target.checked ? [...p, o.key] : p.filter((k) => k !== o.key)))}
              />
              <span className="min-w-0">
                <span className="block text-xs font-semibold uppercase tracking-wide text-ink-faint">Also, if there's time · {o.minutes} min</span>
                <Link to={o.link} className="font-medium text-ink hover:text-brand">
                  {o.title}
                </Link>
              </span>
            </label>
          ))}
        </div>
      )}
    </div>
  );
}

/** The pilot's two questions (AC-24.9): both must be high, or the report is failing one of its two jobs. */
function Feedback({ issueId }: { issueId: string }) {
  const send = useFeedback(issueId);
  const [given, setGiven] = useState<Record<string, number>>({});
  const ask = (key: "honest" | "motivating", question: string) => (
    <div className="flex flex-wrap items-center gap-3">
      <span className="w-64 text-sm text-ink">{question}</span>
      {[1, 2, 3, 4, 5].map((n) => (
        <button
          key={n}
          type="button"
          aria-pressed={given[key] === n}
          onClick={() => {
            setGiven((g) => ({ ...g, [key]: n }));
            send.mutate({ [key]: n });
          }}
          className={`h-8 w-8 rounded-full border text-sm ${given[key] === n ? "border-brand bg-brand text-on-brand" : "border-line text-ink-soft hover:border-brand"}`}
        >
          {n}
        </button>
      ))}
    </div>
  );
  return (
    <div className="space-y-2 rounded-2xl bg-surface-sunken px-5 py-4">
      {ask("honest", "Did this feel honest?")}
      {ask("motivating", "Did it make you want to act?")}
    </div>
  );
}
