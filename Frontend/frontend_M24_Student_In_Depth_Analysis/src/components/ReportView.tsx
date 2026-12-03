/**
 * /reports/:issueId — the report, on the web (spec §6.5.6). The same document and the same order as the PDF;
 * on top: every piece of evidence opens where it came from, the primary action can be committed to, and two
 * taps say whether it felt honest and whether it made the student want to act (the pilot's measure).
 */

import { useState } from "react";
import { Link, useParams } from "react-router-dom";

import { Button, Card, EmptyState, ErrorNote, Icon, Spinner, detailOf } from "@ai/core";

import { openPdf, useCommit, useFeedback, useReport } from "../api";
import type { Action, ReportDoc } from "../types";
import { Eyebrow, RoleBar, Spark, StateBar, Swatch, shortDay } from "./bits";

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

function Report({ doc, issueId }: { doc: ReportDoc; issueId: string }) {
  const t = doc.text;
  const a = doc.activity;
  const full = doc.edition === "full";
  return (
    <article className="mx-auto max-w-5xl space-y-10 px-6 py-8">
      <header className="space-y-4 border-b border-line pb-8">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Eyebrow tone="brand">
            {doc.kind === "monthly" ? "Monthly report" : "Fortnight report"} · Issue {doc.issue_no} · {t.window}
          </Eyebrow>
          <div className="flex gap-2">
            <Button size="sm" variant="secondary" onClick={() => void openPdf(issueId)}>
              <Icon name="document" size={14} /> PDF
            </Button>
            <Link to="/reports" className="text-sm font-medium text-brand">
              All reports
            </Link>
          </div>
        </div>
        <h1 className="font-serif text-4xl font-semibold leading-tight text-ink md:text-5xl">{t.headline}</h1>
        {t.goal_line && <p className="text-ink-soft">{t.goal_line}</p>}
        {(t.first_note || t.window_note) && <p className="text-sm italic text-ink-faint">{t.first_note ?? t.window_note}</p>}
      </header>

      {doc.kind === "monthly" && doc.monthly && <MonthNumbers doc={doc} />}

      <section aria-label="The fortnight in numbers" className="grid grid-cols-2 gap-6 md:grid-cols-4">
        {[
          [a.sessions, "sessions"],
          [a.minutes, "minutes in interviews"],
          [a.new_concepts.length, "topics marked for the first time"],
          [`${a.days}`, `days you practised (of ${doc.window.days})`],
        ].map(([value, caption]) => (
          <div key={String(caption)}>
            <p className={`text-5xl font-semibold tabular-nums ${value === 0 ? "text-ink-faint" : "text-ink"}`}>{value}</p>
            <p className="mt-1 text-xs text-ink-faint">{caption}</p>
          </div>
        ))}
      </section>

      <section aria-label="What you earned" className="space-y-3">
        <Eyebrow>What you earned</Eyebrow>
        {doc.wins.length ? (
          <ul className="space-y-2">
            {doc.wins.map((w) => {
              const link = doc.facts[w.fact]?.evidence?.[0]?.link;
              return (
                <li key={w.fact} className="flex items-start gap-2">
                  <Icon name="check" size={16} className="mt-0.5 text-brand" />
                  {link ? (
                    <Link to={link} className="text-ink hover:text-brand">
                      {w.text}
                    </Link>
                  ) : (
                    <span className="text-ink">{w.text}</span>
                  )}
                </li>
              );
            })}
          </ul>
        ) : (
          <p className="text-sm text-ink-soft">
            Nothing to name yet: a win here is a topic that held or a commitment you kept.
          </p>
        )}
      </section>

      {t.reality && (
        <section aria-label="The reality" className="rounded-xl bg-[#15191E] px-6 py-5 text-white">
          <p className="text-xs font-semibold uppercase tracking-wide text-[#9FD8BF]">The reality</p>
          <p className="mt-2 text-lg leading-relaxed">{t.reality}</p>
          {doc.goal?.goal_id && (
            <Link to={`/goals/${doc.goal.goal_id}`} className="mt-3 inline-block text-sm font-medium text-[#9FD8BF]">
              Open your plan →
            </Link>
          )}
        </section>
      )}

      <section aria-label="Your eight attributes" className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Eyebrow>Your eight attributes</Eyebrow>
          <ul className="flex flex-wrap gap-4 text-xs text-ink-faint">
            {[["strong", "solid-green-full"], ["solid", "solid-green"], ["needs work", "solid-amber"], ["just started", "hatched"], ["not measured", "not_measured"]].map(
              ([label, tex]) => (
                <li key={label} className="flex items-center gap-1.5">
                  <Swatch texture={tex} />
                  {label}
                </li>
              ),
            )}
          </ul>
        </div>
        <div className="space-y-3">
          {doc.attributes.map((attr) => (
            <div key={attr.id} className="grid grid-cols-[12rem_minmax(0,18rem)_1fr] items-center gap-4">
              <p className="text-sm font-medium text-ink">{attr.name}</p>
              <StateBar segments={attr.segments} notMeasured={attr.not_measured} paceShare={attr.pace_share} label={attr.name} />
              <p className="truncate text-xs text-ink-faint" title={attr.delta_text || attr.note}>
                {attr.delta_text || attr.note}
              </p>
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

function Behind({ doc }: { doc: ReportDoc }) {
  const t = doc.text;
  return (
    <section aria-label="What is behind it" className="space-y-8 border-t border-line pt-8">
      <h2 className="font-serif text-3xl font-semibold text-ink">What is behind it</h2>
      <div className="grid gap-8 md:grid-cols-2">
        <div className="space-y-4">
          <Eyebrow tone="brand">Strengths (earned)</Eyebrow>
          {doc.strengths.length ? (
            doc.strengths.map((s, i) => (
              <div key={s.concept_id}>
                <p className="font-semibold text-ink">
                  {i + 1} {s.name}
                </p>
                {s.quote?.quote && (
                  <Link to={s.quote.link} className="mt-1 block font-serif italic text-ink-soft hover:text-brand">
                    “{s.quote.quote}”
                  </Link>
                )}
                <p className="text-xs text-ink-faint">
                  Shown {s.observations} times · {s.trend}
                </p>
              </div>
            ))
          ) : (
            <p className="text-sm text-ink-soft">{t.no_strength}</p>
          )}
        </div>
        <div className="space-y-4">
          <Eyebrow tone="warn">Where it breaks</Eyebrow>
          {doc.breaks.length ? (
            doc.breaks.map((b, i) => (
              <div key={b.fact}>
                <p className="font-semibold text-ink">
                  {i + 1} {b.name}
                </p>
                <p className="text-sm text-ink-soft">
                  {[
                    b.session && !b.concept_id && b.at ? `Didn't hold in your ${shortDay(b.at)} interview` : null,
                    b.detail,
                    b.label ? `Your skill graph says: ${b.label}` : null,
                    b.blocks ? `it blocks ${b.blocks} other topic${b.blocks === 1 ? "" : "s"}` : null,
                    b.weight ? "it is core to your goal" : null,
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                </p>
                {b.quote?.quote && (
                  <Link to={b.quote.link} className="mt-1 block font-serif italic text-ink-soft hover:text-brand">
                    “{b.quote.quote}”
                  </Link>
                )}
              </div>
            ))
          ) : (
            <p className="text-sm text-ink-soft">{t.no_break}</p>
          )}
        </div>
      </div>

      {doc.marked.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <Eyebrow>Every topic marked so far</Eyebrow>
            <Link to="/skills" className="text-xs font-medium text-brand">
              Your skill graph →
            </Link>
          </div>
          <ul className="grid gap-x-8 gap-y-2 md:grid-cols-2">
            {doc.marked.map((m) => (
              <li key={m.concept_id} className="flex items-center gap-2 text-sm">
                <Swatch texture={m.texture} />
                <span className="min-w-0 flex-1 truncate text-ink">{m.name}</span>
                <span className="text-xs text-ink-faint">
                  {m.label} · {m.answers} answer{m.answers === 1 ? "" : "s"}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {doc.drops.map((panel) => (
        <div key={panel.axis} className="space-y-2">
          <Eyebrow>{panel.title}</Eyebrow>
          {panel.buckets.map((b) => (
            <div key={b.label} className="grid grid-cols-[9rem_1fr_6rem] items-center gap-3 text-sm">
              <span className="text-ink">{b.label}</span>
              <span className="h-2.5 rounded-sm" style={{ width: `${b.rate}%`, background: b.label === panel.cliff ? "var(--color-mastery-weak)" : "var(--color-mastery-ok)" }} />
              <span className="text-xs tabular-nums text-ink-faint">
                {b.rate}% ({b.n})
              </span>
            </div>
          ))}
          <p className="text-sm italic text-ink-faint">The cliff is at the {panel.cliff}.</p>
        </div>
      ))}

      {doc.one_line && (
        <figure className="border-l-4 pl-5" style={{ borderColor: "var(--color-mastery-weak)" }}>
          <Eyebrow>The one line that cost you most</Eyebrow>
          <blockquote className="mt-2 font-serif text-2xl italic leading-snug text-ink">
            <Link to={doc.one_line.link} className="hover:text-brand">
              “{doc.one_line.quote}”
            </Link>
          </blockquote>
          <figcaption className="mt-2 text-xs text-ink-faint">Asked: {doc.one_line.question}</figcaption>
        </figure>
      )}

      <div className="space-y-2">
        <Eyebrow>How you sounded</Eyebrow>
        {Object.keys(doc.sounded.series).length > 0 && (
          <div className="flex flex-wrap gap-8">
            {Object.entries(doc.sounded.series).map(([k, s]) => (
              <Spark key={k} values={s.values} label={s.label} />
            ))}
          </div>
        )}
        {t.sounded && (
          <p className="text-sm text-ink-soft">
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
    <section aria-label="Your month in numbers" className="rounded-2xl bg-surface-sunken px-6 py-8">
      <Eyebrow tone="brand">Your month in numbers · {m.days} days</Eyebrow>
      <div className="mt-4 grid gap-6 md:grid-cols-3">
        {m.numbers.map((n) => (
          <div key={n.unit}>
            <p className="text-6xl font-semibold tabular-nums text-brand">{n.value}</p>
            <p className="text-sm text-ink-soft">{n.unit}</p>
          </div>
        ))}
      </div>
      {m.wins.length > 0 && (
        <ul className="mt-6 space-y-1">
          {m.wins.map((w) => (
            <li key={w} className="flex gap-2 font-serif text-lg text-ink">
              <Icon name="check" size={16} className="mt-1.5 text-brand" />
              {w}
            </li>
          ))}
        </ul>
      )}
      {m.best_day && <p className="mt-4 font-serif text-xl italic text-ink">{m.best_day}s were your day.</p>}
    </section>
  );
}

function Month({ doc }: { doc: ReportDoc }) {
  const m = doc.monthly!;
  if (!m.biggest_move && !m.stuck) return null;
  return (
    <section aria-label="Your month" className="grid gap-6 border-t border-line pt-8 md:grid-cols-2">
      {m.biggest_move && (
        <div>
          <Eyebrow tone="brand">The month's biggest move</Eyebrow>
          <p className="mt-2 font-serif text-lg text-ink">{m.biggest_move.text}</p>
        </div>
      )}
      {m.stuck && (
        <div>
          <Eyebrow tone="warn">The month's stuck point</Eyebrow>
          <p className="mt-2 font-serif text-lg text-ink">{m.stuck.text}</p>
        </div>
      )}
    </section>
  );
}

function Next({ doc, issueId }: { doc: ReportDoc; issueId: string }) {
  const t = doc.text;
  const primary = doc.actions.find((x) => x.primary);
  const others = doc.actions.filter((x) => !x.primary);
  return (
    <section aria-label="Where to next" className="space-y-8 border-t border-line pt-8">
      <h2 className="font-serif text-3xl font-semibold text-ink">Where to next</h2>
      {doc.roles.length > 0 && (
        <div className="space-y-3">
          <Eyebrow>Roles your evidence fits today</Eyebrow>
          {doc.roles.map((r) => (
            <RoleBar key={r.role_id} role={r} />
          ))}
          <p className="text-xs italic text-ink-faint">
            Readiness counts what you have shown at your target level, not what is on your resume. Solid: shown ·
            hatched: on its way · outline: only claimed.
          </p>
        </div>
      )}

      {primary && <OneThing primary={primary} others={others} issueId={issueId} />}

      {doc.commitments_last.length > 0 && (
        <div className="space-y-1">
          <Eyebrow>Last time you said you'd</Eyebrow>
          <ul className="flex flex-wrap gap-x-6 gap-y-1 text-sm">
            {doc.commitments_last.map((c) => (
              <li key={c.action_key} className="flex items-center gap-1.5">
                <span className={c.outcome === "done" ? "text-brand" : "text-[var(--color-mastery-weak)]"}>
                  {c.outcome === "done" ? "✓" : "✗"}
                </span>
                {c.title}
              </li>
            ))}
          </ul>
        </div>
      )}

      {doc.coming_up.length > 0 && (
        <p className="text-sm text-ink-soft">
          <span className="font-medium text-ink">Coming up: </span>
          {doc.coming_up.map((c) => `${c.label} · ${shortDay(c.date)} (${c.days} days)`).join("   ")}
        </p>
      )}

      {t.closing && (
        <blockquote className="border-t border-line pt-6">
          <p className="font-serif text-xl font-semibold leading-relaxed text-ink">{t.closing}</p>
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
    <Card eyebrow="The one thing · next 14 days" title={primary.title}>
      <p className="text-sm text-ink-soft">{primary.detail}</p>
      <div className="mt-4 flex flex-wrap items-center gap-3">
        <Link
          to={primary.link}
          className="inline-flex items-center gap-2 rounded-full bg-brand px-4 py-2 text-sm font-semibold text-on-brand hover:bg-brand-hover"
        >
          Start · {primary.minutes} min <Icon name="arrowRight" size={14} />
        </Link>
        <Button variant="secondary" size="sm" disabled={done || commit.isPending} onClick={() => commit.mutate(picked)}>
          {done ? "Saved: the next report says whether it happened" : "I'll do this"}
        </Button>
      </div>
      {commit.error && <ErrorNote message={detailOf(commit.error, "That couldn't be saved.")} />}
      {others.length > 0 && (
        <div className="mt-5 space-y-2 border-t border-line pt-4">
          <p className="text-sm text-ink-faint">Also, if there's time:</p>
          {others.map((o) => (
            <label key={o.key} className="flex items-center gap-3 text-sm">
              <input
                type="checkbox"
                disabled={done}
                checked={picked.includes(o.key)}
                onChange={(e) => setPicked((p) => (e.target.checked ? [...p, o.key] : p.filter((k) => k !== o.key)))}
              />
              <Link to={o.link} className="text-ink hover:text-brand">
                {o.title}
              </Link>
              <span className="text-ink-faint">· {o.minutes} min</span>
            </label>
          ))}
        </div>
      )}
    </Card>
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
    <div className="space-y-2 rounded-xl bg-surface-sunken px-5 py-4">
      {ask("honest", "Did this feel honest?")}
      {ask("motivating", "Did it make you want to act?")}
    </div>
  );
}
