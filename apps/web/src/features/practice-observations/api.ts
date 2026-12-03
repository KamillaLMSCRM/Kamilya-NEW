import { api } from '@/lib/api';

export type ChecklistItem = { key: string; label: string };
export type ChecklistResult = { key: string; status: 'met' | 'needs_repeat' };
export type Observation = { id: string; enrollment_id: string; learner_id: string; observer_id: string; observer_name?: string | null; learner_name?: string | null; title: string; checklist: ChecklistItem[]; results?: ChecklistResult[] | null; note?: string | null; created_at: string; submitted_at?: string | null };
export type ObserverOption = { id: string; full_name: string };

export const practiceObservationsApi = {
  forEnrollment: (enrollmentId: string) => api.get<{ observers: ObserverOption[]; suggestions: ChecklistItem[]; items: Observation[] }>(`/v1/practice-observations/enrollments/${enrollmentId}`),
  create: (enrollmentId: string, body: { observer_id: string; title: string; checklist: ChecklistItem[] }) => api.post<Observation>(`/v1/practice-observations/enrollments/${enrollmentId}`, body),
  mine: () => api.get<Observation[]>('/v1/practice-observations/mine'),
  submit: (id: string, body: { results: ChecklistResult[]; note?: string }) => api.post<Observation>(`/v1/practice-observations/${id}/submit`, body),
};
