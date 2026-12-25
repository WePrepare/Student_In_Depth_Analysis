/** M24 — the report document, as the backend sends it (`analysis.analyse` + `phrasing.phrase`). */

export interface Evidence {
  module: string;
  kind: string;
  id: string;
  link: string;
  at: string | null;
  quote: string | null;
}

export interface Fact {
  value: number | string | null;
  unit: string | null;
  evidence: Evidence[];
  confidence: string;
}

export interface Segment {
  label: string;
  state: string;
  n: number;
  texture: string;
}

export interface Attribute {
  id: string;
  name: string;
  not_measured: boolean;
  segments: Segment[];
  measured: number;
  solid: number;
  delta_solid: number | null;
  delta_text?: string;
  note: string;
  pace_share?: number | null;
}

export interface Win {
  kind: string;
  text: string;
  short?: string;
  fact: string;
}

export interface Strength {
  concept_id: string;
  name: string;
  label: string | null;
  observations: number;
  trend: string;
  quote: Evidence | null;
  fact: string;
}

export interface BreakPoint {
  concept_id: string | null;
  name: string;
  label: string | null;
  detail?: string | null;
  blocks: number;
  weight: number;
  at?: string | null;
  session?: string;
  quote: Evidence | null;
  fact: string;
}

export interface Marked {
  concept_id: string;
  name: string;
  label: string | null;
  state: string;
  texture: string;
  answers: number;
  last: string | null;
}

export interface DropPanel {
  axis: string;
  title: string;
  buckets: { label: string; rate: number; n: number }[];
  cliff: string;
}

export interface Role {
  role_id: string;
  name: string;
  relation: "goal" | "within_reach" | "stretch" | "other";
  readiness: number;
  demonstrated: number;
  in_progress: number;
  claimed: number;
  unassessed: number;
  postings: number | null;
  link: string;
}

export interface Action {
  key: string;
  kind: string;
  title: string;
  detail: string;
  minutes: number;
  link: string;
  primary: boolean;
}

export interface Monthly {
  numbers: { value: number; unit: string }[];
  wins: string[];
  best_day: string | null;
  readiness_series: { issue_no: number; readiness: number | null }[];
  biggest_move: { name: string; text: string } | null;
  stuck: { name: string; text: string } | null;
  days: number;
}

export interface ReportText {
  headline: string;
  reality: string | null;
  closing: string | null;
  signature: string;
  window: string;
  window_note: string | null;
  light_note: string | null;
  quiet_note: string | null;
  first_note: string | null;
  goal_line: string | null;
  no_strength: string | null;
  no_break: string | null;
  visibility: string;
  method: string;
  sounded: string | null;
}

export interface ReportDoc {
  issue_id: string;
  name: string | null;
  issue_no: number;
  kind: "fortnight" | "monthly";
  edition: "full" | "light" | "quiet";
  first: boolean;
  window: { start: string; end: string; days: number; weeks: number; catches_up: boolean };
  goal: { goal_id: string | null; role: string | null; deadline: string | null } | null;
  activity: { sessions: number; interviews: number; minutes: number; days: number; answers: number; evidence: number; new_concepts: string[]; dates?: string[]; strip?: string[] };
  attributes: Attribute[];
  strengths: Strength[];
  marked: Marked[];
  breaks: BreakPoint[];
  drops: DropPanel[];
  one_line: (Evidence & { question: string }) | null;
  wins: Win[];
  reality: { kind: string } | null;
  roles: Role[];
  actions: Action[];
  commitments_last: { action_key: string; title: string; outcome: string }[];
  coming_up: { label: string; date: string; days: number }[];
  sounded: { series: Record<string, { label: string; values: number[] }>; available: boolean };
  monthly?: Monthly;
  facts: Record<string, Fact>;
  text: ReportText;
}

export interface IssueSummary {
  id: string;
  candidate_id: string;
  issue_no: number;
  kind: "fortnight" | "monthly";
  edition: "full" | "light" | "quiet";
  status: string;
  pages: number | null;
  due_at: string;
  window: ReportDoc["window"] | null;
  headline: string | null;
  on_demand: boolean;
  published_at: string | null;
}

export interface IssueWithDoc extends IssueSummary {
  doc: ReportDoc;
}

export interface ScheduleView {
  rule: string;
  start: string;
  at: string;
  tz: string;
  monthly: boolean;
  source: "institution" | "student";
  says: string;
  next: { due: string; local?: string; days?: number; kind?: string; note?: string | null; skipped?: boolean; why?: string }[];
}

export interface AccessRow {
  issue_id: string | null;
  reader: string;
  role: string;
  reason: string;
  at: string;
}
