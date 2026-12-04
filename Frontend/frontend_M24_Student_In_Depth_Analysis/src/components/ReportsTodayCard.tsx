/**
 * The Today card (spec §2.3): while the latest report is under seven days old, its headline and its one thing.
 * Renders nothing otherwise, so Today never shows a stale report.
 */

import { Link } from "react-router-dom";

import { Icon, candidateIdOf, useSession } from "@ai/core";

import { openPdf, useReport, useReports } from "../api";
import { shortDay } from "./bits";

const WEEK_MS = 7 * 24 * 3600 * 1000;

export function ReportsTodayCard({ className = "" }: { className?: string }) {
  const cid = candidateIdOf(useSession());
  const reports = useReports(cid);
  const latest = reports.data?.[0];
  const fresh = latest?.published_at && Date.now() - new Date(latest.published_at).getTime() < WEEK_MS;
  const report = useReport(fresh && latest?.edition !== "quiet" ? latest?.id : undefined);
  if (!latest || !fresh || latest.edition === "quiet") return null;
  const primary = report.data?.doc.actions.find((a) => a.primary);
  return (
    <section className={`panel p-6 ${className}`} aria-label="Your report">
      <div className="flex items-center justify-between">
        <p className="flex items-center gap-2 text-xs font-medium text-ink-faint">
          <Icon name="document" size={14} />
          {latest.kind === "monthly" ? "Monthly report" : "Fortnight report"}
          {latest.window ? ` · ${shortDay(latest.window.start)} – ${shortDay(latest.window.end)}` : ""}
        </p>
        <Link to="/reports" className="text-xs font-medium text-brand">
          All reports
        </Link>
      </div>
      <Link to={`/reports/${latest.id}`} className="mt-3 block font-serif text-xl font-semibold leading-snug text-ink hover:text-brand">
        {latest.headline}
      </Link>
      {primary && (
        <Link
          to={primary.link}
          className="mt-3 flex items-start gap-1.5 rounded-lg bg-surface-sunken px-2.5 py-2 text-sm text-ink hover:text-brand"
        >
          <Icon name="arrowRight" size={14} className="mt-0.5 shrink-0 text-brand" />
          <span>
            This fortnight's one thing: {primary.title} · {primary.minutes} min
          </span>
        </Link>
      )}
      <div className="mt-3 flex gap-4 text-sm">
        <Link to={`/reports/${latest.id}`} className="font-medium text-brand">
          Open the report
        </Link>
        <button type="button" className="font-medium text-ink-soft hover:text-brand" onClick={() => void openPdf(latest.id)}>
          PDF
        </button>
      </div>
    </section>
  );
}
