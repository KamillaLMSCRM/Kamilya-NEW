export const ACTION_FOCUS_VALUES = ['training', 'weak_questions', 'open', 'overdue'] as const;
export type ActionFocus = (typeof ACTION_FOCUS_VALUES)[number];

export const ACTION_ISSUE_TYPES = [
  'not_started',
  'stalled',
  'overdue',
  'failed_required_quiz',
] as const;
export type ActionIssueType = (typeof ACTION_ISSUE_TYPES)[number];

export function buildActionAssignmentHref(courseId: string, enrollmentId: string, journalReturnTo?: '/dashboard' | null): string {
  const params = new URLSearchParams({ course_id: courseId, enrollment_id: enrollmentId });
  if (journalReturnTo === '/dashboard') params.set('return_to', journalReturnTo);
  return '/assignments?' + params;
}

export function parseActionFocus(value: string | null): ActionFocus | undefined {
  return value && (ACTION_FOCUS_VALUES as readonly string[]).includes(value)
    ? value as ActionFocus
    : undefined;
}

export function parseActionIssueType(value: string | null): ActionIssueType | undefined {
  return value && (ACTION_ISSUE_TYPES as readonly string[]).includes(value)
    ? value as ActionIssueType
    : undefined;
}
