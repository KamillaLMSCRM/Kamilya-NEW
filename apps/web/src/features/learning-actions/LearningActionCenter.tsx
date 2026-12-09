'use client';

import { useCallback, useEffect, useRef, useState, type MouseEventHandler } from 'react';
import { CheckCircle2, ClipboardList, RotateCcw } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { useAuthStore } from '@/store/authStore';
import { useLanguageStore } from '@/store/languageStore';
import { CloseLearningActionForm } from './CloseLearningActionForm';
import { LearningActionPlanForm } from './LearningActionPlanForm';
import { LEARNING_ACTION_TYPES } from './types';
import { formatDueDate, getLearningActionCopy, type MessageLanguage } from './copy';
import { closeEnrollmentAction, closeLearningAction, createEnrollmentLearningPlan, createLearningAction, createQuestionCorrectionDraft, getLearningActionCenter } from './api';
import { buildActionAssignmentHref, type ActionFocus, type ActionIssueType } from './focus';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import type {
  LearningActionDraft,
  LearningActionCenterPayload,
  TrainingAttentionItem,
  WeakQuestionItem,
} from './types';

type Target =
  | { kind: 'enrollment'; item: TrainingAttentionItem }
  | { kind: 'question'; item: WeakQuestionItem };

export function LearningActionCenter({
  journalReturnTo,
  courseId,
  userId,
  enrollmentId,
  focus: requestedFocus,
  issueType,
  onClearFocus,
  courseCatalog = [],
  courseCatalogLoading = false,
  courseCatalogError = null,
  courseCatalogTruncated = false,
  onSelectCourse,
  employeeCardHref,
  onEmployeeCardOpen,
  actionRevision = 0,
}: {
  courseId?: string;
  userId?: string;
  enrollmentId?: string;
  focus?: ActionFocus;
  issueType?: ActionIssueType;
  onClearFocus?: () => void;
  courseCatalog?: Array<{ id: string; title: string }>;
  courseCatalogLoading?: boolean;
  courseCatalogError?: string | null;
  courseCatalogTruncated?: boolean;
  onSelectCourse?: (courseId: string) => void;
  employeeCardHref?: (userId: string, enrollmentId: string) => string;
  onEmployeeCardOpen?: MouseEventHandler<HTMLAnchorElement>;
  actionRevision?: number;
  journalReturnTo?: '/dashboard' | null;
}) {
  const user = useAuthStore((state) => state.user);
  const router = useRouter();
  const lang = useLanguageStore((state) => state.lang);
  const m = getLearningActionCopy(lang);
  const scoped = Boolean(userId || enrollmentId);
  const focus = scoped && requestedFocus === 'weak_questions' ? undefined : requestedFocus;
  const [data, setData] = useState<LearningActionCenterPayload | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const [target, setTarget] = useState<Target | null>(null);
  const [closingActionId, setClosingActionId] = useState<string | null>(null);
  const [draftingQuestionKey, setDraftingQuestionKey] = useState<string | null>(null);
  const [draftError, setDraftError] = useState<string | null>(null);
  const generation = useRef(0);
  const draftScopeRef = useRef<string | null>(null);
  const allowed = Boolean(user?.tenant_id && user.role === 'methodologist');
  const format = (text: string, values: Record<string, string | number>) => (
    text.replace(/\{(\w+)\}/g, (_, key) => String(values[key] ?? `{${key}}`))
  );
  useEffect(() => {
    const scope = `${user?.tenant_id ?? ''}:${user?.user_id ?? ''}:${courseId ?? ''}:${requestedFocus ?? ''}`;
    draftScopeRef.current = scope;
    setDraftingQuestionKey(null);
    setDraftError(null);
    return () => {
      if (draftScopeRef.current === scope) draftScopeRef.current = null;
    };
  }, [user?.tenant_id, user?.user_id, courseId, requestedFocus]);

  const load = useCallback(async () => {
    if (!allowed) return;
    const request = ++generation.current;
    setLoading(true);
    setError(false);
    try {
      const result = await getLearningActionCenter(courseId, undefined, { userId, enrollmentId });
      if (request === generation.current) setData(result);
    } catch {
      if (request === generation.current) setError(true);
    } finally {
      if (request === generation.current) setLoading(false);
    }
  }, [allowed, courseId, userId, enrollmentId]);

  useEffect(() => {
    setData(null);
    setTarget(null);
    setClosingActionId(null);
    void load();
    return () => { generation.current += 1; };
  }, [actionRevision, load, user?.tenant_id, user?.user_id]);

  if (!allowed) return null;
  if (loading && !data) return <Card><CardContent className="p-5 text-sm text-muted-foreground">{m.loading}</CardContent></Card>;
  if (error) return (
    <Card><CardContent className="flex items-center gap-3 p-5 text-sm text-destructive">
      <span>{m.error}</span><Button size="sm" variant="outline" onClick={() => void load()}><RotateCcw className="mr-2 h-4 w-4" />{m.retry}</Button>
    </CardContent></Card>
  );
  if (!data) return null;

  const startAction = (next: Target) => {
    if (LEARNING_ACTION_TYPES.every((type) => next.item.active_action_types.includes(type))) return;
    if (next.kind === 'question' && !courseId) return;
    setClosingActionId(null);
    setTarget(next);
  };
  const save = (next: Target, draft: LearningActionDraft) => {
    if (scoped && next.kind === 'enrollment') {
      return createEnrollmentLearningPlan(next.item.enrollment_id, next.item.issue_type, draft);
    }
    return createLearningAction(next.kind === 'enrollment' ? {
      ...draft,
      target_type: 'enrollment',
      enrollment_id: next.item.enrollment_id,
      issue_type: next.item.issue_type,
    } : {
      ...draft,
      target_type: 'question',
      course_id: courseId,
      quiz_id: next.item.quiz_id,
      content_release_id: next.item.content_release_id,
      question_id: next.item.question_id,
      question_key: next.item.question_key,
      issue_type: 'weak_question',
    });
  };
  const startClosing = (id: string) => {
    setTarget(null);
    setClosingActionId(id);
  };
  const actionToClose = data.actions.find((action) => action.id === closingActionId);
  const canDraftQuestion = (item: WeakQuestionItem): item is WeakQuestionItem & { content_release_id: string } => Boolean(
    courseId && item.quiz_id && item.question_id && item.content_release_id,
  );
  const openCorrectionDraft = async (item: WeakQuestionItem) => {
    if (!courseId || !canDraftQuestion(item) || draftingQuestionKey) return;
    const requestScope = draftScopeRef.current;
    setDraftError(null);
    setDraftingQuestionKey(item.question_key);
    try {
      const draft = await createQuestionCorrectionDraft(courseId, {
        quiz_id: item.quiz_id,
        question_id: item.question_id,
        content_release_id: item.content_release_id,
      });
      if (draftScopeRef.current !== requestScope) return;
      if (!draft.course_id || !draft.quiz_id || !draft.question_id) throw new Error('invalid correction draft identity');
      const params = new URLSearchParams({ courseId: draft.course_id, quizId: draft.quiz_id, questionId: draft.question_id });
      router.push(`/quizzes?${params.toString()}`);
    } catch {
      if (draftScopeRef.current === requestScope) setDraftError(m.questionDraftError);
    } finally {
      if (draftScopeRef.current === requestScope) setDraftingQuestionKey(null);
    }
  };
  const visibleTraining = data.training_items.filter((item) =>
    (!focus || focus === 'training') && (!issueType || item.issue_type === issueType),
  );
  const visibleQuestions = data.weak_questions.filter((item) =>
    (!focus || focus === 'weak_questions') && !issueType,
  );
  const now = Date.now();
  const visibleActions = data.actions.filter((action) => {
    if (focus === 'open' && action.status !== 'open') return false;
    if (focus === 'overdue' && !(action.status === 'open' && action.due_at && new Date(action.due_at).getTime() < now)) return false;
    if (focus === 'training' || focus === 'weak_questions') return false;
    return !issueType || action.issue_type === issueType;
  });
  const hasVisibleSignals = visibleTraining.length > 0 || visibleQuestions.length > 0 || visibleActions.length > 0;
  const truncated = data.summary.training_items_truncated || data.summary.actions_truncated;

  return (
    <Card data-testid="learning-action-center">
      <CardHeader className="space-y-2">
        <CardTitle className="flex items-center gap-2"><ClipboardList className="h-5 w-5" />{m.title}</CardTitle>
        <p className="text-sm text-muted-foreground">{m.subtitle}</p>
        {(focus || issueType) && onClearFocus && <Button size="sm" variant="outline" onClick={onClearFocus}>{m.clearFocus}</Button>}
        <div className="flex flex-wrap gap-2 text-xs">
          <span className="rounded bg-muted px-2 py-1">{m.open}: {data.summary.open_action_count}</span>
          <span className="rounded bg-muted px-2 py-1">{m.overdueCount}: {data.summary.overdue_action_count}</span>
        </div>
        {truncated && <p role="status" className="text-sm text-amber-700 dark:text-amber-300">{m.partial}</p>}
      </CardHeader>
      <CardContent className="space-y-6">
        {focus === 'weak_questions' && !courseId ? <section className="space-y-3 rounded-lg border border-border bg-muted/20 p-4" aria-labelledby="weak-course-title">
          <h3 id="weak-course-title" className="font-medium">{m.weakCourseLabel}</h3>
          <label className="grid gap-1 text-sm">
            <span className="sr-only">{m.weakCourseLabel}</span>
            <select
              aria-label={m.weakCourseLabel}
              className="min-h-10 rounded-md border bg-background px-3"
              value=""
              disabled={courseCatalogLoading || !onSelectCourse || courseCatalog.length === 0}
              onChange={(event) => {
                const nextCourseId = event.target.value;
                if (nextCourseId) onSelectCourse?.(nextCourseId);
              }}
            >
              <option value="">
                {courseCatalogLoading
                  ? m.courseLoading
                  : courseCatalog.length === 0 && !courseCatalogError
                    ? m.courseEmpty
                    : m.coursePlaceholder}
              </option>
              {courseCatalog.map((course) => <option key={course.id} value={course.id}>{course.title}</option>)}
            </select>
          </label>
          {courseCatalogError && <p role="alert" className="text-sm text-destructive">{m.courseLoadFailed}</p>}
          {courseCatalogTruncated && <p className="text-xs leading-5 text-muted-foreground">{m.courseTruncated}</p>}
          {!courseCatalogError && <p className="text-sm text-muted-foreground">
            {courseCatalogLoading ? m.courseLoading : courseCatalog.length === 0 ? m.courseEmpty : m.chooseWeakCourse}
          </p>}
        </section>
          : !hasVisibleSignals && <p className="text-sm text-muted-foreground">{m.empty}</p>}
        {visibleTraining.length > 0 && <section className="space-y-2">
          <h3 className="font-medium">{m.training}</h3>
          {visibleTraining.map((item) => <article key={item.enrollment_id} className="rounded-lg border p-3">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div><p className="font-medium">{item.full_name}</p><p className="text-sm text-muted-foreground">{item.course_title} · {m[item.issue_type]}</p>
                <p className="text-xs text-muted-foreground">
                  {format(m.progress, { value: item.progress_percent })} · {format(m.attempts, { value: item.quiz_attempts_count })}
                  {item.assignment_due_at && ` · ${m.dueAt}: ${formatDueDate(item.assignment_due_at, lang as MessageLanguage)}`}
                </p>
              </div>
              {item.active_action_types.length < 4 && <Button size="sm" variant="outline" onClick={() => startAction({ kind: 'enrollment', item })}>{m.create}</Button>}
            </div>
            <div className="mt-2 flex flex-wrap gap-x-4 text-sm">
              <Link className="inline-flex min-h-11 items-center font-semibold text-primary hover:underline" scroll={!employeeCardHref}
                onClick={employeeCardHref ? onEmployeeCardOpen : undefined}
                href={employeeCardHref?.(item.user_id, item.enrollment_id) ?? `/training-log?enrollment_id=${encodeURIComponent(item.enrollment_id)}&course_id=${encodeURIComponent(item.course_id)}`}>
                {employeeCardHref ? m.employeeCard : m.journal}
              </Link>
              <Link className="inline-flex min-h-11 items-center text-primary hover:underline"
                href={buildActionAssignmentHref(item.course_id, item.enrollment_id, journalReturnTo)}>
                {m.assignmentOperations}
              </Link>
            </div>
          </article>)}
        </section>}
        {visibleQuestions.length > 0 && <section className="space-y-2">
          <h3 className="font-medium">{m.questions}</h3>
          {visibleQuestions.map((item) => <article key={item.question_key} className="rounded-lg border p-3">
            <div className="flex flex-wrap items-start justify-between gap-3"><div><p className="font-medium">{item.text}</p><p className="text-xs text-muted-foreground">{item.quiz_title} · {format(m.incorrect, { percent: item.incorrect_percent, count: item.respondents })}</p>
              <p className="mt-1 text-xs text-muted-foreground">{m.publishedRevision}: {item.release_version ? `v${item.release_version}` : m.revisionUnavailable}{item.lesson_title ? ` · ${m.lesson}: ${item.lesson_title}` : ''}</p>
              {item.answer_distribution_status === 'available' ? <div className="mt-2 text-sm"><span className="font-medium">{m.answerDistribution}:</span>{' '}{(item.answer_distribution ?? []).map((choice) => `${choice.text} (${choice.count})`).join(', ') || m.distributionUnavailable}</div> : <p className="mt-2 text-sm text-muted-foreground">{item.answer_distribution_status === 'legacy_unavailable' ? m.distributionLegacyUnavailable : m.distributionUnsupported}</p>}
              {item.source_quote ? <blockquote className="mt-2 border-l-2 border-muted-foreground/40 pl-3 text-sm text-muted-foreground"><span className="font-medium">{m.sourceExcerpt}: </span>{item.source_quote}</blockquote> : <p className="mt-2 text-sm text-muted-foreground">{m.sourceUnavailable}</p>}
            </div>
              <div className="flex flex-wrap gap-2">{item.active_action_types.length < 4 && <Button size="sm" variant="outline" onClick={() => startAction({ kind: 'question', item })}>{m.create}</Button>}
                <Button size="sm" variant="outline" disabled={!canDraftQuestion(item) || draftingQuestionKey !== null} onClick={() => void openCorrectionDraft(item)}>{draftingQuestionKey === item.question_key ? m.creatingDraft : m.editDraft}</Button>
              </div>
            </div>
          </article>)}
          {draftError && <p role="alert" className="text-sm text-destructive">{draftError}</p>}
        </section>}
        {visibleActions.length > 0 && <section className="space-y-2">
          <h3 className="font-medium">{m.actions}</h3>
          {visibleActions.map((action) => <article key={action.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border p-3">
            <div>
              <p className="font-medium">{m[action.action_type]}</p>
              <p className="text-sm text-muted-foreground">{m[action.issue_type]}</p>
              {action.comment && <p className="text-sm">{action.comment}</p>}
              {action.target_type === 'enrollment' && action.enrollment_id && (action.action_type === 'reminder' || action.action_type === 'reassignment') && <Link className="mt-2 inline-flex text-xs text-primary hover:underline" href={buildActionAssignmentHref(action.course_id, action.enrollment_id, journalReturnTo)}>{m.assignmentOperations}</Link>}
              {(action.due_at || action.owner_id === user?.user_id || (action.target_type === 'enrollment' && (action.action_type === 'reminder' || action.action_type === 'reassignment'))) && <div className="mt-1 flex flex-wrap gap-x-3 text-xs text-muted-foreground">
                {action.due_at && <span>{m.dueAt}: {formatDueDate(action.due_at, lang as MessageLanguage)}</span>}
                {action.owner_id === user?.user_id && <span>{m.ownerSelf}</span>}
                {action.target_type === 'enrollment' && (action.action_type === 'reminder' || action.action_type === 'reassignment') && <span>{m.planOnly}</span>}
              </div>}
            </div>
            {action.status === 'open' && <Button size="sm" onClick={() => startClosing(action.id)}><CheckCircle2 className="mr-2 h-4 w-4" />{m.close}</Button>}
          </article>)}
        </section>}
        {actionToClose && <CloseLearningActionForm
          key={actionToClose.id}
          submit={(resolution, note) => scoped && actionToClose.enrollment_id
            ? closeEnrollmentAction(actionToClose.enrollment_id, actionToClose.id, resolution, note)
            : closeLearningAction(actionToClose.id, resolution, note)}
          onCancel={() => setClosingActionId(null)}
          onClosed={() => { setClosingActionId(null); void load(); }}
        />}
        {target && <LearningActionPlanForm
          key={target.kind === 'enrollment' ? target.item.enrollment_id : target.item.question_key}
          issueType={target.kind === 'enrollment' ? target.item.issue_type : 'weak_question'}
          activeTypes={target.item.active_action_types}
          submit={(draft) => save(target, draft)}
          onCancel={() => setTarget(null)}
          onSaved={() => { setTarget(null); void load(); }}
        />}
      </CardContent>
    </Card>
  );
}
