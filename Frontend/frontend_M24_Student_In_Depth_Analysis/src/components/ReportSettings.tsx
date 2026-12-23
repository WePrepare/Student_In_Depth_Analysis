/**
 * /reports/settings — when the report arrives (spec §2.7) and who has seen it (§2.9).
 *
 * Two shapes only, the two the backend accepts: twice a month on a weekday (1st & 3rd, or 2nd & 4th), or every
 * 14 days from a start date. The preview always shows the next four dates and says when one covers three weeks.
 */

import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { Button, Card, ErrorNote, Spinner, candidateIdOf, detailOf, useSession } from "@ai/core";

import { useAccess, usePutSchedule, useSchedule, useShare, useUnshare } from "../api";
import { shortDay } from "./bits";

const DAYS: [string, string][] = [
  ["MO", "Monday"], ["TU", "Tuesday"], ["WE", "Wednesday"], ["TH", "Thursday"], ["FR", "Friday"], ["SA", "Saturday"], ["SU", "Sunday"],
];
const JS_DAY = ["SU", "MO", "TU", "WE", "TH", "FR", "SA"];

function parse(rule: string) {
  const monthly = rule.match(/^FREQ=MONTHLY;BYDAY=([1-4])([A-Z]{2}),([1-4])[A-Z]{2}$/);
  if (monthly) return { mode: "monthly" as const, pair: `${monthly[1]},${monthly[3]}`, day: monthly[2] };
  const fortnight = rule.match(/BYDAY=([A-Z]{2})$/);
  return { mode: "fortnight" as const, pair: "2,4", day: fortnight?.[1] ?? "MO" };
}

export function ReportSettings() {
  const cid = candidateIdOf(useSession());
  const schedule = useSchedule(cid);
  const save = usePutSchedule(cid);
  const [mode, setMode] = useState<"monthly" | "fortnight">("monthly");
  const [pair, setPair] = useState("2,4");
  const [day, setDay] = useState("MO");
  const [start, setStart] = useState(new Date().toISOString().slice(0, 10));
  const [at, setAt] = useState("07:30");
  const [monthlyEdition, setMonthlyEdition] = useState(true);

  useEffect(() => {
    if (!schedule.data) return;
    const p = parse(schedule.data.rule);
    setMode(p.mode);
    setPair(p.pair);
    setDay(p.day);
    setAt(schedule.data.at);
    setMonthlyEdition(schedule.data.monthly);
    if (p.mode === "fortnight") setStart(schedule.data.start);
  }, [schedule.data]);

  if (!cid) return <p className="p-8 text-ink-soft">Report settings are a student's.</p>;
  if (schedule.isLoading) return <Spinner label="Reading your schedule" />;

  const submit = () => {
    const [a, b] = pair.split(",");
    const startDay = JS_DAY[new Date(`${start}T12:00:00`).getDay()];
    save.mutate({
      rule: mode === "monthly" ? `FREQ=MONTHLY;BYDAY=${a}${day},${b}${day}` : `FREQ=WEEKLY;INTERVAL=2;BYDAY=${startDay}`,
      start: mode === "fortnight" ? start : undefined,
      at,
      tz: schedule.data?.tz ?? "Asia/Kolkata",
      monthly: monthlyEdition,
    });
  };

  return (
    <div className="mx-auto max-w-3xl space-y-8 px-6 py-8">
      <div className="flex items-center justify-between">
        <h1 className="text-title font-semibold text-ink">When your report arrives</h1>
        <Link to="/reports" className="text-sm font-medium text-brand">
          Your reports
        </Link>
      </div>

      <Card title="Schedule" meta={schedule.data ? `now: ${schedule.data.says}` : undefined}>
        <fieldset className="space-y-4">
          <label className="flex flex-wrap items-center gap-2 text-sm">
            <input type="radio" name="mode" checked={mode === "monthly"} onChange={() => setMode("monthly")} />
            Twice a month, on the
            <select aria-label="Which weeks of the month" className="rounded border border-line bg-surface px-2 py-1" value={pair} onChange={(e) => setPair(e.target.value)} disabled={mode !== "monthly"}>
              <option value="1,3">1st and 3rd</option>
              <option value="2,4">2nd and 4th</option>
            </select>
            <select aria-label="Day of the week" className="rounded border border-line bg-surface px-2 py-1" value={day} onChange={(e) => setDay(e.target.value)} disabled={mode !== "monthly"}>
              {DAYS.map(([v, n]) => (
                <option key={v} value={v}>
                  {n}
                </option>
              ))}
            </select>
          </label>
          <label className="flex flex-wrap items-center gap-2 text-sm">
            <input type="radio" name="mode" checked={mode === "fortnight"} onChange={() => setMode("fortnight")} />
            Every 14 days, starting
            <input type="date" aria-label="First report date" className="rounded border border-line bg-surface px-2 py-1" value={start} onChange={(e) => setStart(e.target.value)} disabled={mode !== "fortnight"} />
          </label>
          <label className="flex items-center gap-2 text-sm">
            At
            <input type="time" className="rounded border border-line bg-surface px-2 py-1" value={at} onChange={(e) => setAt(e.target.value)} />
            <span className="text-ink-faint">{schedule.data?.tz === "Asia/Kolkata" ? "India time" : schedule.data?.tz}</span>
          </label>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={monthlyEdition} onChange={(e) => setMonthlyEdition(e.target.checked)} />
            Make every second report the monthly one (six pages, with your month in numbers)
          </label>
          <Button onClick={submit} disabled={save.isPending}>
            {save.isPending ? "Saving" : "Save"}
          </Button>
          {save.error && <ErrorNote message={detailOf(save.error, "That schedule couldn't be saved.")} />}
        </fieldset>
        {schedule.data && (
          <div className="mt-6 border-t border-line pt-4">
            <p className="text-sm font-medium text-ink">The next four</p>
            <ul className="mt-2 space-y-1 text-sm text-ink-soft">
              {schedule.data.next
                .filter((n) => !n.skipped)
                .map((n) => (
                  <li key={n.due}>
                    {n.local}
                    {n.kind === "monthly" ? " · monthly" : ""}
                    {n.note ? ` · ${n.note}: it catches up` : ""}
                  </li>
                ))}
            </ul>
          </div>
        )}
      </Card>

      <WhoCanSee cid={cid} />
    </div>
  );
}

function WhoCanSee({ cid }: { cid: string }) {
  const access = useAccess(cid);
  const share = useShare(cid);
  const unshare = useUnshare(cid);
  const [officer, setOfficer] = useState("");
  return (
    <Card title="Who can see your reports">
      <p className="text-sm text-ink-soft">
        WePrepare's admins can see your reports. Each time one opens a report, it shows below, with the reason they
        gave. Your placement officer sees a report only if you share it.
      </p>
      <div className="mt-4 flex flex-wrap items-center gap-2 text-sm">
        <input
          className="min-w-[14rem] flex-1 rounded border border-line bg-surface px-2 py-1"
          placeholder="Your placement officer's id"
          value={officer}
          onChange={(e) => setOfficer(e.target.value)}
        />
        <Button size="sm" variant="secondary" disabled={!officer.trim() || share.isPending} onClick={() => share.mutate(officer.trim())}>
          Share every report
        </Button>
        <Button size="sm" variant="ghost" disabled={!officer.trim() || unshare.isPending} onClick={() => unshare.mutate(officer.trim())}>
          Stop sharing
        </Button>
      </div>
      {(share.isSuccess || unshare.isSuccess) && <p className="mt-2 text-xs text-ink-faint">Saved.</p>}
      <div id="access" className="mt-6 border-t border-line pt-4">
        <p className="text-sm font-medium text-ink">Your access log</p>
        {access.data && access.data.length === 0 && <p className="mt-1 text-sm text-ink-faint">Nobody but you has opened a report.</p>}
        <ul className="mt-2 space-y-1 text-sm">
          {access.data?.map((r, i) => (
            <li key={`${r.at}-${i}`} className="text-ink-soft">
              {shortDay(r.at)} · {r.role === "admin" ? "an admin" : r.role === "placement_officer" ? "your placement officer" : r.role} ({r.reader}) ·{" "}
              {r.reason}
              {r.issue_id && (
                <>
                  {" · "}
                  <Link to={`/reports/${r.issue_id}`} className="text-brand">
                    which report
                  </Link>
                </>
              )}
            </li>
          ))}
        </ul>
      </div>
    </Card>
  );
}
