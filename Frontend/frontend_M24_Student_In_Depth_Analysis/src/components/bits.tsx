/**
 * The report's small parts, drawn the way the PDF draws them: the same textures for the same states, so a
 * student who reads the PDF and the page sees one report. Textures are inline styles because the shell scans
 * this module's classes but never loads its stylesheet. State is never colour alone: every bar has its words.
 */

import type { CSSProperties } from "react";
import { Link } from "react-router-dom";

import type { Role, Segment } from "../types";

const hatch = (color: string, gap = 5): CSSProperties => ({
  backgroundColor: "var(--color-surface-sunken)",
  backgroundImage: `repeating-linear-gradient(45deg, ${color} 0 1.5px, transparent 1.5px ${gap}px)`,
});

/** Core's STATE_TEXTURE names (ai_core.mastery), and the report's own few. */
export function textureStyle(texture: string): CSSProperties {
  switch (texture) {
    case "solid-green-full":
      return { background: "var(--color-mastery-strong)" };
    case "solid-green":
      return { background: "var(--color-mastery-ok)" };
    case "solid-amber":
      return { background: "var(--color-mastery-weak)" };
    case "hatched":
      return hatch("var(--color-mastery-ok)");
    case "dashed":
      return { border: "1px dashed var(--color-ink-faint)" };
    case "dotted":
      return { background: "var(--color-surface-sunken)" };
    default:
      return hatch("var(--color-line-strong)", 7);
  }
}

export function Swatch({ texture }: { texture: string }) {
  return <span aria-hidden className="inline-block h-3 w-3 shrink-0 rounded-sm" style={textureStyle(texture)} />;
}

/** One attribute: its segments in order, or "not measured" hatched across the whole bar. */
export function StateBar({
  segments,
  notMeasured,
  paceShare,
  label,
}: {
  segments: Segment[];
  notMeasured: boolean;
  paceShare?: number | null;
  label: string;
}) {
  const total = segments.reduce((s, x) => s + x.n, 0) || 1;
  const words = notMeasured
    ? "not measured"
    : segments.length
      ? segments.map((s) => `${s.n} ${s.label}`).join(", ")
      : paceShare != null
        ? `${Math.round(paceShare * 100)}% of planned hours`
        : "";
  return (
    <div
      role="img"
      aria-label={`${label}: ${words}`}
      title={words}
      className="flex h-3 w-full overflow-hidden rounded-sm"
      style={notMeasured ? textureStyle("not_measured") : undefined}
    >
      {!notMeasured &&
        segments.map((s) => (
          <span key={s.state} style={{ ...textureStyle(s.texture), width: `${(100 * s.n) / total}%` }} />
        ))}
      {!notMeasured && !segments.length && paceShare != null && (
        <span className="relative w-full" style={textureStyle("dashed")}>
          <span
            className="absolute inset-y-0 left-0"
            style={{ ...textureStyle(paceShare >= 0.8 ? "solid-green" : "solid-amber"), width: `${Math.min(100, paceShare * 100)}%` }}
          />
        </span>
      )}
    </div>
  );
}

const RELATION: Record<Role["relation"], string> = {
  goal: "your goal",
  within_reach: "within reach",
  stretch: "stretch",
  other: "",
};

/** A role's readiness, as M22 decomposes it: shown, on its way, only claimed, not yet assessed. */
export function RoleBar({ role }: { role: Role }) {
  const parts: [keyof Role, string, string][] = [
    ["demonstrated", "solid-green-full", "shown"],
    ["in_progress", "hatched", "on its way"],
    ["claimed", "dashed", "only claimed"],
  ];
  return (
    <div className="grid grid-cols-[minmax(0,14rem)_1fr_4.5rem] items-center gap-4">
      <div className="min-w-0">
        <Link to={role.link} className="block truncate font-medium text-ink hover:text-brand">
          {role.name}
        </Link>
        <p className={`text-xs ${role.relation === "goal" ? "text-brand" : "text-ink-faint"}`}>
          {RELATION[role.relation]}
          {role.postings ? ` · in ${role.postings} campus posting${role.postings === 1 ? "" : "s"}` : ""}
        </p>
      </div>
      <div
        role="img"
        aria-label={`${role.name}: ${role.demonstrated}% shown, ${role.in_progress}% on its way, ${role.claimed}% only claimed`}
        className="flex h-3 w-full overflow-hidden rounded-sm border border-line"
      >
        {parts.map(([key, texture]) => {
          const w = Number(role[key]) || 0;
          return w > 0 ? <span key={key} style={{ ...textureStyle(texture), width: `${w}%` }} /> : null;
        })}
      </div>
      <p className="text-right font-semibold tabular-nums text-ink">{role.readiness}%</p>
    </div>
  );
}

/** A habit over time (M17), within one counter version: the last value labelled, no axes. */
export function Spark({ values, label }: { values: number[]; label: string }) {
  if (values.length < 2) return null;
  const w = 140;
  const h = 32;
  const lo = Math.min(...values);
  const hi = Math.max(...values);
  const span = hi - lo || 1;
  const pts = values.map((v, i) => [(w * i) / (values.length - 1), h - 4 - ((h - 8) * (v - lo)) / span]);
  const last = values[values.length - 1];
  return (
    <figure className="min-w-0">
      <figcaption className="text-xs text-ink-faint">{label}</figcaption>
      <svg viewBox={`0 0 ${w + 40} ${h}`} className="mt-1 h-8 w-48" role="img" aria-label={`${label}: ${values.join(", ")}`}>
        <polyline points={pts.map((p) => p.join(",")).join(" ")} fill="none" stroke="var(--color-brand)" strokeWidth={1.6} />
        <circle cx={pts[pts.length - 1][0]} cy={pts[pts.length - 1][1]} r={2.4} fill="var(--color-brand)" />
        <text x={pts[pts.length - 1][0] + 6} y={pts[pts.length - 1][1] + 4} fontSize={11} fill="var(--color-ink)">
          {Number.isInteger(last) ? last : last.toFixed(1)}
        </text>
      </svg>
    </figure>
  );
}

/** The report's palette (render_pdf.py): forest for the colour fields, gold for what was earned. */
export const FOREST = "#0E3B2E";
export const FOREST_2 = "#1B5A46";
export const GOLD = "#E0A526";
export const MINT = "#A8E0C6";

/** One number in a ring (WHOOP's device): arcs clockwise from twelve o'clock, each part a percent. */
export function Ring({
  parts,
  size = 120,
  stroke = 10,
  track = "var(--color-line)",
  label,
  children,
}: {
  parts: { pct: number; color: string }[];
  size?: number;
  stroke?: number;
  track?: string;
  label: string;
  children?: React.ReactNode;
}) {
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;
  let offset = 0;
  return (
    <div className="relative shrink-0" style={{ width: size, height: size }} role="img" aria-label={label}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={track} strokeWidth={stroke} />
        {parts.map((p, i) => {
          const len = (c * Math.max(0, Math.min(100, p.pct))) / 100;
          const el = (
            <circle
              key={i}
              cx={size / 2}
              cy={size / 2}
              r={r}
              fill="none"
              stroke={p.color}
              strokeWidth={stroke}
              strokeLinecap="round"
              strokeDasharray={`${len} ${c}`}
              strokeDashoffset={-offset}
            />
          );
          offset += len;
          return len > 0.5 ? el : null;
        })}
      </svg>
      <div className="absolute inset-0 flex items-center justify-center">{children}</div>
    </div>
  );
}

/** A numbered section strip, as in the PDF. */
export function Strip({ n, title, tone = "brand", right }: { n: string; title: string; tone?: "brand" | "gold"; right?: React.ReactNode }) {
  return (
    <div className="flex items-center gap-3">
      <span
        className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-bold text-white"
        style={{ background: tone === "gold" ? GOLD : "var(--color-brand)" }}
      >
        {n}
      </span>
      <span className="text-xs font-semibold uppercase tracking-wide text-ink">{title}</span>
      <span className="h-px flex-1 bg-line" />
      {right}
    </div>
  );
}

export function Eyebrow({ children, tone = "faint" }: { children: React.ReactNode; tone?: "faint" | "brand" | "warn" }) {
  const color = tone === "brand" ? "text-brand" : tone === "warn" ? "text-[var(--color-mastery-weak)]" : "text-ink-faint";
  return <p className={`text-xs font-semibold uppercase tracking-wide ${color}`}>{children}</p>;
}

export function shortDay(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleDateString("en-IN", { day: "numeric", month: "short" });
}
