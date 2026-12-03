/** M24 — API client. One hook per backend route, and no hook without one. Noun: `analysis`. */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@ai/core";

import type { AccessRow, IssueSummary, IssueWithDoc, ScheduleView } from "./types";

const A = "/v1/analysis";

export const m24Keys = {
  reports: (cid: string) => ["m24", "reports", cid] as const,
  report: (id: string) => ["m24", "report", id] as const,
  schedule: (cid: string) => ["m24", "schedule", cid] as const,
  access: (cid: string) => ["m24", "access", cid] as const,
};

export function useReports(cid: string | null) {
  return useQuery({
    queryKey: m24Keys.reports(cid ?? ""),
    queryFn: () => api.get<IssueSummary[]>(`${A}/candidates/${cid}/reports`),
    enabled: !!cid,
  });
}

export function useReport(id: string | undefined) {
  return useQuery({
    queryKey: m24Keys.report(id ?? ""),
    queryFn: () => api.get<IssueWithDoc>(`${A}/reports/${encodeURIComponent(id ?? "")}`),
    enabled: !!id,
    retry: false,
  });
}

export function useCompose(cid: string | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post<IssueSummary>(`${A}/candidates/${cid}/compose`),
    onSuccess: () => qc.invalidateQueries({ queryKey: m24Keys.reports(cid ?? "") }),
  });
}

export function useSchedule(cid: string | null) {
  return useQuery({
    queryKey: m24Keys.schedule(cid ?? ""),
    queryFn: () => api.get<ScheduleView>(`${A}/candidates/${cid}/schedule`),
    enabled: !!cid,
  });
}

export interface ScheduleBody {
  rule: string;
  start?: string;
  at: string;
  tz: string;
  monthly: boolean;
}

export function usePutSchedule(cid: string | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: ScheduleBody) => api.put<ScheduleView>(`${A}/candidates/${cid}/schedule`, body),
    onSuccess: (data) => qc.setQueryData(m24Keys.schedule(cid ?? ""), data),
  });
}

export function useCommit(issueId: string) {
  return useMutation({
    mutationFn: (keys: string[]) =>
      api.post<{ committed: string[] }>(`${A}/reports/${issueId}/commitments`, { action_keys: keys }),
  });
}

export function useFeedback(issueId: string) {
  return useMutation({
    mutationFn: (body: { honest?: number; motivating?: number }) =>
      api.post<{ honest: number | null; motivating: number | null }>(`${A}/reports/${issueId}/feedback`, body),
  });
}

export function useAccess(cid: string | null) {
  return useQuery({
    queryKey: m24Keys.access(cid ?? ""),
    queryFn: () => api.get<AccessRow[]>(`${A}/candidates/${cid}/access`),
    enabled: !!cid,
  });
}

export function useShare(cid: string | null) {
  return useMutation({
    mutationFn: (grantee: string) => api.post(`${A}/candidates/${cid}/shares`, { grantee, scope: "always" }),
  });
}

export function useUnshare(cid: string | null) {
  return useMutation({
    mutationFn: (grantee: string) => api.del(`${A}/candidates/${cid}/shares/${encodeURIComponent(grantee)}`),
  });
}

/** The PDF needs the student's identity headers, so it is fetched, not linked. */
export async function openPdf(issueId: string): Promise<void> {
  const blob = await api.getBlob(`${A}/reports/${issueId}.pdf`);
  const url = URL.createObjectURL(blob);
  window.open(url, "_blank", "noopener");
  window.setTimeout(() => URL.revokeObjectURL(url), 60_000);
}
