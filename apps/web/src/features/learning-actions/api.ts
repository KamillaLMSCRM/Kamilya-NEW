import { api } from '@/lib/api';
import type {
  CompletedEnrollmentActionsPage,
  CreateLearningAction,
  EnrollmentIssueType,
  EnrollmentLearningPlan,
  LearningActionDraft,
  LearningAction,
  LearningActionCenterPayload,
  LearningActionResolution,
  OpenEnrollmentAction,
} from './types';

const BASE = '/v1/admin/learning-actions';

export async function getOpenEnrollmentActions(enrollmentId: string, signal: AbortSignal) {
  const response = await api.get<OpenEnrollmentAction[]>(
    `${BASE}/enrollments/${encodeURIComponent(enrollmentId)}/open`, { signal },
  );
  return response.data;
}

export async function getEnrollmentLearningPlan(enrollmentId: string, signal: AbortSignal) {
  const response = await api.get<EnrollmentLearningPlan>(
    BASE + '/enrollments/' + encodeURIComponent(enrollmentId) + '/plan', { signal },
  );
  return response.data;
}

export async function createEnrollmentLearningPlan(
  enrollmentId: string, expectedIssue: EnrollmentIssueType, draft: LearningActionDraft,
) {
  await api.post(BASE + '/enrollments/' + encodeURIComponent(enrollmentId) + '/plan', {
    ...draft, expected_issue_type: expectedIssue,
  });
}

export async function closeEnrollmentAction(
  enrollmentId: string, id: string, resolution: LearningActionResolution, note: string | null,
) {
  await api.post(`${BASE}/enrollments/${encodeURIComponent(enrollmentId)}/${encodeURIComponent(id)}/close`, { resolution, note });
}

export async function getCompletedEnrollmentActions(enrollmentId: string, cursor: string | null, signal: AbortSignal) {
  const response = await api.get<CompletedEnrollmentActionsPage>(
    `${BASE}/enrollments/${encodeURIComponent(enrollmentId)}/completed`,
    { params: { include_cancelled: true, cursor: cursor ?? undefined }, signal },
  );
  return response.data;
}

export async function getLearningActionCenter(
  courseId?: string, signal?: AbortSignal, scope?: { userId?: string; enrollmentId?: string },
): Promise<LearningActionCenterPayload> {
  const params = new URLSearchParams();
  if (courseId) params.set('course_id', courseId);
  if (scope?.userId) params.set('user_id', scope.userId);
  if (scope?.enrollmentId) params.set('enrollment_id', scope.enrollmentId);
  const url = `${BASE}${params.size ? `?${params}` : ''}`;
  const response = signal
    ? await api.get<LearningActionCenterPayload>(url, { signal })
    : await api.get<LearningActionCenterPayload>(url);
  const data = response.data as Partial<LearningActionCenterPayload>;
  const trainingLog = data.summary?.training_log;
  return {
    summary: {
      training_log: trainingLog && typeof trainingLog.total === 'number' ? trainingLog : null,
      training_issue_count: data.summary?.training_issue_count ?? 0,
      training_issue_counts: data.summary?.training_issue_counts ?? {},
      training_items_truncated: data.summary?.training_items_truncated ?? false,
      weak_question_count: data.summary?.weak_question_count ?? 0,
      action_count: data.summary?.action_count ?? 0,
      actions_truncated: data.summary?.actions_truncated ?? false,
      open_action_count: data.summary?.open_action_count ?? 0,
      overdue_action_count: data.summary?.overdue_action_count ?? 0,
    },
    training_items: Array.isArray(data.training_items)
      ? data.training_items.map((item) => ({
        ...item,
        active_action_types: Array.isArray(item.active_action_types) ? item.active_action_types : [],
      }))
      : [],
    weak_questions: Array.isArray(data.weak_questions)
      ? data.weak_questions.map((item) => ({
        ...item,
        active_action_types: Array.isArray(item.active_action_types) ? item.active_action_types : [],
      }))
      : [],
    actions: Array.isArray(data.actions) ? data.actions : [],
  };
}

export async function createLearningAction(payload: CreateLearningAction): Promise<LearningAction> {
  const response = await api.post<LearningAction>(BASE, payload);
  return response.data;
}

export async function closeLearningAction(
  id: string,
  resolution: LearningActionResolution,
  note: string | null,
): Promise<LearningAction> {
  const response = await api.post<LearningAction>(`${BASE}/${id}/close`, {
    resolution,
    note,
  });
  return response.data;
}

export interface QuestionCorrectionDraft {
  course_id: string;
  quiz_id: string;
  question_id: string;
}

export async function createQuestionCorrectionDraft(
  courseId: string,
  identity: { quiz_id: string; question_id: string; content_release_id: string },
): Promise<QuestionCorrectionDraft> {
  const response = await api.post<QuestionCorrectionDraft>(
    `/v1/courses/${encodeURIComponent(courseId)}/question-correction-drafts`,
    identity,
  );
  return response.data;
}
