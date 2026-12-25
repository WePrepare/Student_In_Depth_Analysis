/** /reports — every report, newest first; the next date before the first one; one now, on request. */

import { Link } from "react-router-dom";

import { Button, EmptyState, ErrorNote, Icon, PageHeader, Spinner, candidateIdOf, detailOf, useSession } from "@ai/core";

import { openPdf, useCompose, useReports, useSchedule } from "../api";
import type { IssueSummary } from "../types";
import { Eyebrow, shortDay } from "./bits";

const EDITION: Record<IssueSummary["edition"], string> = {
  full: "",
  light: "Light: too little yet for the analysis page",
  quiet: "", // its headline says it: nothing happened, or nothing could be read
};

export function ReportsHome() {
  const cid = candidateIdOf(useSession());
  const reports = useReports(cid);
  const schedule = useSchedule(cid);
  const compose = useCompose(cid);
  if (!cid) return <p className="p-8 text-ink-soft">Reports are a student's. Sign in as a student to see yours.</p>;

  const next = schedule.data?.next.find((n) => !n.skipped);
  const [latest, ...earlier] = reports.data ?? [];
  return (
    <div className="mx-auto max-w-5xl space-y-8 px-6 py-8">
      <PageHeader
        eyebrow="Progress"
        title="Your reports"
        subtitle={`How it's going, what's behind it, and where to next.${schedule.data?.monthly === false ? "" : " Every second one is your monthly report."}`}
        actions={
          <>
            <Button variant="secondary" size="sm" disabled={compose.isPending} onClick={() => compose.mutate()}>
              {compose.isPending ? "Writing it" : "Write one now"}
            </Button>
            <Link to="/reports/settings" className="text-sm font-medium text-brand">
              Change when it arrives
            </Link>
          </>
        }
      >
        {schedule.data && (
          <p className="text-sm text-ink-soft">
            Arrives {schedule.data.says}
            {next?.local ? ` · next: ${next.local}${next.kind === "monthly" ? " (monthly)" : ""}` : ""}
            {next?.note ? ` · ${next.note}` : ""}
          </p>
        )}
      </PageHeader>

      {compose.error && <ErrorNote message={detailOf(compose.error, "The report couldn't be written just now.")} />}
      {reports.isLoading && <Spinner label="Finding your reports" />}
      {reports.error && <ErrorNote message={detailOf(reports.error, "Your reports couldn't be loaded.")} />}

      {reports.data && !latest && (
        <EmptyState title="No report yet">
          {next?.local
            ? `Your first report arrives ${next.local}. It covers your practice since you joined, up to five weeks back.`
            : "Your first report arrives on the next report day."}{" "}
          Once you have been practising for a week, you can also write one now.
        </EmptyState>
      )}

      {latest && (
        <section className="rounded-2xl border border-line bg-surface px-6 py-6 shadow-card">
          <Eyebrow tone="brand">
            {latest.kind === "monthly" ? "Monthly report" : "Fortnight report"} · Issue {latest.issue_no}
            {latest.window ? ` · ${shortDay(latest.window.start)} – ${shortDay(latest.window.end)}` : ""}
          </Eyebrow>
          <h2 className="mt-3 text-3xl font-light leading-snug text-ink">
            {latest.headline ?? "Nothing new to report this fortnight."}
          </h2>
          {EDITION[latest.edition] && <p className="mt-2 text-sm italic text-ink-faint">{EDITION[latest.edition]}</p>}
          <div className="mt-5 flex flex-wrap gap-3">
            {latest.edition !== "quiet" && (
              <Link
                to={`/reports/${latest.id}`}
                className="inline-flex items-center gap-2 rounded-full bg-brand px-4 py-2 text-sm font-semibold text-on-brand hover:bg-brand-hover"
              >
                Open the report <Icon name="arrowRight" size={14} />
              </Link>
            )}
            {latest.pages ? (
              <Button variant="secondary" size="sm" onClick={() => void openPdf(latest.id)}>
                PDF · {latest.pages} page{latest.pages === 1 ? "" : "s"}
              </Button>
            ) : null}
          </div>
        </section>
      )}

      {earlier.length > 0 && (
        <section className="space-y-3">
          <Eyebrow>Earlier reports</Eyebrow>
          <ul className="divide-y divide-line rounded-xl border border-line bg-surface">
            {earlier.map((r) => (
              <li key={r.id} className="flex items-center gap-4 px-5 py-3">
                <span className="w-32 shrink-0 text-xs text-ink-faint">
                  {r.window ? `${shortDay(r.window.start)} – ${shortDay(r.window.end)}` : shortDay(r.due_at)}
                </span>
                <Link to={`/reports/${r.id}`} className="min-w-0 flex-1 truncate text-sm text-ink hover:text-brand">
                  {r.headline ?? "Nothing new to report"}
                </Link>
                <span className="text-xs text-ink-faint">{r.kind === "monthly" ? "monthly" : `issue ${r.issue_no}`}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
