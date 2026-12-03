/**
 * M24 — Student In-Depth Analysis · public surface.
 *
 * Platform_Shell mounts `m24Routes` (/reports, /reports/settings, /reports/:issueId) and puts
 * `ReportsTodayCard` on Today. Rovix links a report's notification to `/reports/:issueId`.
 */

export { m24Routes } from "./routes";
export { ReportsTodayCard } from "./components/ReportsTodayCard";
export type { IssueSummary, ReportDoc } from "./types";
