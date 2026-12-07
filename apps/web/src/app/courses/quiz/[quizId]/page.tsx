'use client';

import { WorkspacePage, WorkspacePanel, WorkspaceToolbar } from '@/features/workspace-design';

import { useState, useEffect, useCallback, useRef } from 'react';
import { useParams, useRouter, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import { Button, Badge } from '@/components/ui';
import { useAuthStore } from '@/store/authStore';
import { useT } from '@/i18n/useT';
import { isSingleAnswerQuestionType } from '@/lib/quizChoice';
import { toast } from '@/components/ui/Toast';
import { CheckCircle2, Download, Loader2, XCircle } from 'lucide-react';
import { getRoleHome } from '@/lib/rolePolicy';
import { isPdfPreview } from '@/lib/pdfPreview';
import { useLanguageStore } from '@/store/languageStore';
import { isCourseLanguage } from '@/features/course-authoring/courseLanguages';
import { MATCHING_PAIRS, MatchingAnswer, type MatchingChoice, hasQuizAnswer, matchingCopy, matchingSelection } from '@/features/quiz/MatchingPairs';
import { OrderingAnswer, orderingCopy } from '@/features/quiz/OrderingAnswer';
import { attemptChoiceOrder } from '@/lib/attemptChoiceOrder';
import { getLearnerWorkspaceCopy } from '@/features/learner-workspace/copy';
import { LearnerEvidenceConfirmation } from '@/features/learner-workspace/LearnerEvidenceConfirmation';
import { ProctoringCheck } from '@/features/proctoring/ProctoringCheck';
import { useQuizProctoring } from '@/features/proctoring/useQuizProctoring';

interface QuizChoice extends MatchingChoice {
  id: string;
  text: string;
  order_index: number;
}

interface Question {
  id: string;
  text: string;
  type: string;
  points: number;
  explanation: string | null;
  order_index: number;
  choices: QuizChoice[];
}

interface Quiz {
  id: string;
  attempt_enrollment_id?: string | null;
  variant_enabled?: boolean;
  variant_attempt_id?: string | null;
  variant_started_at?: string | null;
  lesson_id: string;
  title: string;
  pass_score: number;
  time_limit: number | null;
  attempt_limit: number;
  questions: Question[];
}

interface QuizResult {
  attempt: {
    id: string;
    quiz_id: string;
    user_id: string;
    score_percent: number;
    total_points: number;
    earned_points: number;
    passed: boolean;
    started_at: string;
    completed_at: string | null;
    time_spent_seconds: number | null;
  };
  passed: boolean;
  message: string;
  training_evidence_event_id?: string;
  review_pending?: boolean;
}

interface QuizAttempt {
  id: string;
  score_percent: number;
  passed: boolean;
  review_pending?: boolean;
  proctoring_status?: 'pending' | 'confirmed' | 'rejected' | 'technical_failure';
  started_at: string;
  completed_at: string | null;
}

interface CourseLesson {
  id: string;
  title: string;
  order_index: number;
}

interface CourseModule {
  lessons: CourseLesson[];
}

interface AssignmentAccessWindow {
  server_now: string;
  access_policy: {
    enrollment_id?: string;
    completion_window_expires_at: string | null;
    due_at: string | null;
  };
}

export default function QuizPlayerPage() {
  const params = useParams();
  const searchParams = useSearchParams();
  const token = useAuthStore((state) => state.accessToken);
  const user = useAuthStore((state) => state.user);
  const sessionEpoch = useAuthStore((state) => state.sessionEpoch);
  // A refreshed credential is not a new attempt. Reset only on a session,
  // actor/tenant/role or learning-context transition, never token rotation.
  const scope = `${params?.quizId}:${searchParams.get('courseId')}:${searchParams.get('lessonId')}:${Boolean(token)}:${sessionEpoch}:${user?.user_id}:${user?.tenant_id}:${user?.role}:${user?.impersonated_by}:${user?.impersonated_role}`;
  return <ScopedQuizPlayer key={scope} />;
}

function ScopedQuizPlayer() {
  const params = useParams();
  const quizId = params?.quizId as string;
  const searchParams = useSearchParams();
  const router = useRouter();
  const parentCourseId = searchParams.get('courseId');
  const requestedLanguage = searchParams.get('language');
  const [courseLanguage] = useState(() => isCourseLanguage(requestedLanguage) ? requestedLanguage : undefined);
  const { t } = useT();
  const lang = useLanguageStore((state) => state.lang);
  const copy = getLearnerWorkspaceCopy(lang);
  const token = useAuthStore((s) => s.accessToken);
  const tokenRef = useRef(token);
  tokenRef.current = token;
  const user = useAuthStore((s) => s.user);
  const API_URL = process.env.NEXT_PUBLIC_API_URL;

  const [quiz, setQuiz] = useState<Quiz | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string[]>>({});
  const [submitting, setSubmitting] = useState(false);
  const [startingVariant, setStartingVariant] = useState(false);
  const [result, setResult] = useState<QuizResult | null>(null);
  const [timeLeft, setTimeLeft] = useState<number | null>(null);
  const [attempts, setAttempts] = useState<QuizAttempt[]>([]);
  const [attemptsLoaded, setAttemptsLoaded] = useState(false);
  const [courseModules, setCourseModules] = useState<CourseModule[]>([]);
  const [assignmentDeadlineMs, setAssignmentDeadlineMs] = useState<number | null>(null);
  const [assignmentRemainingSeconds, setAssignmentRemainingSeconds] = useState<number | null>(null);
  const [downloadingAttemptId, setDownloadingAttemptId] = useState<string | null>(null);
  const [downloadError, setDownloadError] = useState<string | null>(null);
  const proctoring = useQuizProctoring({
    quizId,
    enrollmentId: quiz?.attempt_enrollment_id ?? null,
    apiBase: `${API_URL}/v1`,
    token: token ?? null,
    durationMinutes: quiz?.time_limit ?? 60,
  });
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const handleSubmitRef = useRef<() => void>(() => undefined);
  const attemptStartedAtRef = useRef(Date.now());
  const mountedRef = useRef(true);
  const loadGenerationRef = useRef(0);
  const submitPendingRef = useRef(false);
  const assignmentIdentityRef = useRef<string | null | undefined>(undefined);
  const actionGenerationRef = useRef(0);
  useEffect(() => {
    mountedRef.current = true;
    return () => { mountedRef.current = false; loadGenerationRef.current += 1; };
  }, []);
  const attemptsUsed = attempts.filter((attempt) => attempt.proctoring_status !== 'technical_failure').length;
  const canAttempt = user?.role === 'student' && quiz !== null && attemptsLoaded && attemptsUsed < quiz.attempt_limit;

  const getChoiceLabel = (choice: QuizChoice) => choice.text;

  const downloadAttempt = useCallback(async (attemptId: string) => {
    if (!token || downloadingAttemptId) return;
    setDownloadingAttemptId(attemptId);
    setDownloadError(null);
    const actionGeneration = actionGenerationRef.current;
    const isCurrentAction = () => mountedRef.current && actionGeneration === actionGenerationRef.current;
    try {
      const response = await fetch(`${API_URL}/v1/training-evidence/quiz-attempts/mine/${encodeURIComponent(attemptId)}/export`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!isCurrentAction()) return;
      if (response.status === 409) {
        setDownloadError(copy.legacyDownload);
        return;
      }
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const blob = await response.blob();
      if (!await isPdfPreview(blob)) throw new Error('Invalid PDF');
      if (!isCurrentAction()) return;
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `quiz-result-${attemptId}.pdf`;
      link.hidden = true;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    } catch {
      if (isCurrentAction()) setDownloadError(copy.downloadFailed);
    } finally {
      if (isCurrentAction()) setDownloadingAttemptId(null);
    }
  }, [API_URL, downloadingAttemptId, token, copy]);

  const fetchQuiz = useCallback(async () => {
    const requestToken = tokenRef.current;
    if (!quizId || !requestToken) return;
    const generation = ++loadGenerationRef.current;
    const isCurrent = () => mountedRef.current && generation === loadGenerationRef.current;
    setLoading(true);
    setLoadError(false);
    setAttemptsLoaded(false);
    try {
      const [quizRes, attemptsRes, structureRes, accessWindowRes] = await Promise.all([
        fetch(`${API_URL}/v1/quizzes/${quizId}${courseLanguage ? `?language=${courseLanguage}` : ''}`, { headers: { Authorization: `Bearer ${requestToken}` } }),
        fetch(`${API_URL}/v1/quizzes/${quizId}/attempts`, { headers: { Authorization: `Bearer ${requestToken}` } }),
        parentCourseId
          ? fetch(`${API_URL}/v1/courses/${parentCourseId}/structure`, { headers: { Authorization: `Bearer ${requestToken}` } })
          : Promise.resolve(null),
        parentCourseId
          ? fetch(`${API_URL}/v1/courses/${parentCourseId}/access-window`, { headers: { Authorization: `Bearer ${requestToken}` } })
          : Promise.resolve(null),
      ]);
      if (!isCurrent()) return;
      const accessWindow: AssignmentAccessWindow | null = accessWindowRes?.ok ? await accessWindowRes.json() : null;
      if (!isCurrent()) return;
      if (!parentCourseId || accessWindowRes?.ok) {
        const assignmentIdentity = accessWindow?.access_policy.enrollment_id ?? null;
        if (assignmentIdentityRef.current !== undefined && assignmentIdentityRef.current !== assignmentIdentity) {
          actionGenerationRef.current += 1;
          submitPendingRef.current = false;
          setAnswers({});
          setResult(null);
          setCurrentIdx(0);
          setTimeLeft(null);
          setAttempts([]);
          setCourseModules([]);
          setAssignmentDeadlineMs(null);
          setAssignmentRemainingSeconds(null);
          setDownloadError(null);
          setDownloadingAttemptId(null);
          setSubmitting(false);
          attemptStartedAtRef.current = Date.now();
        }
        assignmentIdentityRef.current = assignmentIdentity;
      }
      if (!quizRes.ok) throw new Error('quiz_unavailable');
      if (quizRes.ok) {
        const data = await quizRes.json();
        if (!isCurrent()) return;
        if (!data || data.id !== quizId || !Array.isArray(data.questions)) throw new Error('invalid_quiz');
        setQuiz(data);
        if (data.variant_attempt_id && data.variant_started_at) {
          const serverStartedAt = Date.parse(data.variant_started_at);
          attemptStartedAtRef.current = Number.isFinite(serverStartedAt) ? serverStartedAt : Date.now();
        }
        if (!parentCourseId && data.time_limit) {
          setTimeLeft((current) => current ?? data.time_limit * 60);
        }
      }
      if (attemptsRes?.ok) {
        const history = await attemptsRes.json();
        if (!isCurrent()) return;
        if (Array.isArray(history)) {
          setAttempts(history);
          setAttemptsLoaded(true);
        }
      }
      if (structureRes?.ok) {
        const structure = await structureRes.json();
        if (!isCurrent()) return;
        setCourseModules(structure.modules || []);
      }
      if (accessWindowRes?.ok) {
        if (accessWindow) {
          const serverNowMs = Date.parse(accessWindow.server_now);
          const deadlines = [
            accessWindow.access_policy.completion_window_expires_at,
            accessWindow.access_policy.due_at,
          ]
            .filter((value): value is string => Boolean(value))
            .map((value) => Date.parse(value))
            .filter((value) => Number.isFinite(value));
          if (deadlines.length > 0 && Number.isFinite(serverNowMs)) {
            setAssignmentDeadlineMs(Date.now() + Math.max(0, Math.min(...deadlines) - serverNowMs));
          }
        }
      }
    } catch {
      // Unconfirmed attempt history must never grant permission to submit.
      if (isCurrent()) { setAttemptsLoaded(false); setLoadError(true); }
    } finally {
      if (isCurrent()) setLoading(false);
    }
  }, [quizId, API_URL, parentCourseId, courseLanguage]);

  useEffect(() => {
    fetchQuiz();
  }, [fetchQuiz]);

  // Timer
  const timerActive = timeLeft !== null && timeLeft > 0 && !result && canAttempt;
  useEffect(() => {
    if (!timerActive) return;
    timerRef.current = setInterval(() => {
      setTimeLeft((prev) => {
        if (prev !== null && prev <= 1) {
          handleSubmitRef.current();
          return 0;
        }
        return prev !== null ? prev - 1 : null;
      });
    }, 1000);
    return () => { if (timerRef.current) clearInterval(timerRef.current); };
  }, [timerActive]);

  useEffect(() => {
    if (assignmentDeadlineMs === null) {
      setAssignmentRemainingSeconds(null);
      return;
    }
    const update = () => {
      setAssignmentRemainingSeconds(Math.max(0, Math.ceil((assignmentDeadlineMs - Date.now()) / 1000)));
    };
    update();
    const assignmentTimer = window.setInterval(update, 1000);
    return () => window.clearInterval(assignmentTimer);
  }, [assignmentDeadlineMs]);

  const assignmentBlocked = assignmentRemainingSeconds === 0;
  const attemptBlocked = !canAttempt || assignmentBlocked;
  const draftEnrollmentId = quiz?.attempt_enrollment_id ?? assignmentIdentityRef.current;
  const structuredDraftKey = canAttempt && user && quiz && draftEnrollmentId
    && quiz.questions.some((question) => question.type === 'ordering' || question.type === MATCHING_PAIRS)
    ? 'kamilya:quiz-order:' + JSON.stringify([
        user.tenant_id, user.user_id, user.impersonated_by, quiz.id, draftEnrollmentId,
        attempts.map((attempt) => attempt.id).sort(),
      ])
    : null;

  useEffect(() => {
    if (!structuredDraftKey || !quiz) return;
    try {
      const draft = JSON.parse(sessionStorage.getItem(structuredDraftKey) || '{}');
      if (!draft || typeof draft !== 'object') return;
      const restored: Record<string, string[]> = {};
      for (const question of quiz.questions) {
        const ids = draft[question.id];
        if (!Array.isArray(ids)) continue;
        if (question.type === MATCHING_PAIRS) {
          const pairs = matchingSelection(question.choices, ids);
          if (pairs.size > 0 && pairs.size * 2 === ids.length) restored[question.id] = ids;
          continue;
        }
        if (question.type !== 'ordering' || ids.length !== question.choices.length) continue;
        const choices = new Set(question.choices.map((choice) => choice.id));
        if (new Set(ids).size === choices.size && ids.every((id) => choices.has(id))) {
          restored[question.id] = ids;
        }
      }
      setAnswers((current) => ({ ...current, ...restored }));
    } catch {
      // Browser storage may be disabled. The attempt can still be completed.
    }
  }, [structuredDraftKey, quiz]);

  const handleStructuredAnswer = (questionId: string, order: string[]) => {
    if (attemptBlocked) return;
    const next = { ...answers, [questionId]: order };
    setAnswers(next);
    if (!structuredDraftKey || !quiz) return;
    const structuredAnswers = Object.fromEntries(quiz.questions
      .filter((question) => (question.type === 'ordering' || question.type === MATCHING_PAIRS) && next[question.id])
      .map((question) => [question.id, next[question.id]]));
    try {
      sessionStorage.setItem(structuredDraftKey, JSON.stringify(structuredAnswers));
    } catch {
      // Keep the current answer in memory even when storage is unavailable.
    }
  };

  const handleSelect = (questionId: string, choiceId: string, type: string) => {
    if (attemptBlocked) return;
    setAnswers((prev) => {
      if (isSingleAnswerQuestionType(type)) {
        return { ...prev, [questionId]: [choiceId] };
      }
      // Multi-select for non-structured questions
      const current = prev[questionId] || [];
      const next = current.includes(choiceId) ? current.filter((id) => id !== choiceId) : [...current, choiceId];
      return { ...prev, [questionId]: next };
    });
  };

  const handleSubmit = async (timerExpired = false) => {
    if (!quizId || !token || submitPendingRef.current || submitting || result || attemptBlocked) return;
    // Only timer expiry may consume an incomplete attempt. Manual submission
    // must match the visible progress count, including deselected multi-selects.
    if (!timerExpired && (!quiz?.questions.length || quiz.questions.some((q) => !hasQuizAnswer(q, answers[q.id])))) return;
    setSubmitting(true);
    submitPendingRef.current = true;
    const actionGeneration = actionGenerationRef.current;
    const isCurrentAction = () => mountedRef.current && actionGeneration === actionGenerationRef.current;
    try {
      const submission = {
        ...(quiz?.variant_attempt_id ? { variant_attempt_id: quiz.variant_attempt_id } : {}),
        answers: quiz?.questions.map((q) => ({
          question_id: q.id,
          selected_choice_ids: hasQuizAnswer(q, answers[q.id]) ? answers[q.id] : [],
        })) || [],
        time_spent_seconds: quiz?.time_limit && !parentCourseId
          ? (quiz.time_limit * 60 - (timeLeft || 0))
          : Math.max(0, Math.round((Date.now() - attemptStartedAtRef.current) / 1000)),
      };
      const finishingRecording = proctoring.finish();
      if (finishingRecording) await finishingRecording;
      if (!isCurrentAction()) return;
      const res = await fetch(`${API_URL}/v1/quizzes/${quizId}/submit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${tokenRef.current}` },
        body: JSON.stringify(submission),
      });
      if (!isCurrentAction()) return;
      if (res.ok) {
        const data = await res.json();
        if (!isCurrentAction()) return;
        setResult(data);
        if (structuredDraftKey) {
          try { sessionStorage.removeItem(structuredDraftKey); } catch { /* Completed on the server. */ }
        }
        if (timerRef.current) clearInterval(timerRef.current);
        setAttemptsLoaded(false);
        try {
          const attemptsRes = await fetch(`${API_URL}/v1/quizzes/${quizId}/attempts`, { headers: { Authorization: `Bearer ${tokenRef.current}` } });
          if (!isCurrentAction()) return;
          if (attemptsRes.ok) {
            const history = await attemptsRes.json();
            if (!isCurrentAction()) return;
            if (Array.isArray(history)) {
              setAttempts(history);
              setAttemptsLoaded(true);
            }
          }
        } catch {
          // Keep the confirmed result, but do not retry with stale attempt data.
        }
        if (!isCurrentAction()) return;
        toast.dismiss();
        const scorePercent = data.attempt.score_percent;
        if (data.review_pending) {
          toast.success(t('quiz.proctoringPending'));
        } else {
          toast.success(`${data.passed ? t('quiz.passed') : t('quiz.failed')} ${t('quiz.result', { score: scorePercent })}`);
        }
      } else {
        const err = await res.json();
        if (!isCurrentAction()) return;
        toast.error(t('common.saveFailed'), { description: err.detail || t('quiz.submissionFailedDescription') });
      }
    } catch {
      if (isCurrentAction()) toast.error(t('common.saveFailed'), { description: t('quiz.submissionFailedDescription') });
    } finally {
      if (isCurrentAction()) { submitPendingRef.current = false; setSubmitting(false); }
    }
  };

  handleSubmitRef.current = () => { void handleSubmit(true); };

  const startVariant = async () => {
    if (!quiz || !quiz.variant_enabled || quiz.variant_attempt_id || !token || startingVariant) return;
    setStartingVariant(true);
    const actionGeneration = actionGenerationRef.current;
    const isCurrentAction = () => mountedRef.current && actionGeneration === actionGenerationRef.current;
    const language = courseLanguage ?? (isCourseLanguage(lang) ? lang : 'ru');
    try {
      const response = await fetch(`${API_URL}/v1/quizzes/${quizId}/variant-attempts/start?language=${encodeURIComponent(language)}`, {
        method: 'POST', headers: { Authorization: `Bearer ${token}` },
      });
      if (!isCurrentAction()) return;
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const started = await response.json();
      if (!isCurrentAction() || !started || started.id !== quizId || !started.variant_attempt_id || !Array.isArray(started.questions)) throw new Error('invalid_variant_attempt');
      const serverStartedAt = Date.parse(started.variant_started_at);
      attemptStartedAtRef.current = Number.isFinite(serverStartedAt) ? serverStartedAt : Date.now();
      setQuiz(started);
      setAnswers({});
      setCurrentIdx(0);
      setTimeLeft(null);
    } catch {
      if (isCurrentAction()) toast.error(lang === 'kk' ? 'Нұсқаны бастау мүмкін болмады.' : lang === 'en' ? 'Unable to start the variant.' : 'Не удалось начать вариант.');
    } finally {
      if (isCurrentAction()) setStartingVariant(false);
    }
  };

  const handleRetry = () => {
    if (attemptBlocked) return;
    setQuiz(null);
    setResult(null);
    setAnswers({});
    setCurrentIdx(0);
    setTimeLeft(null);
    setLoading(true);
    attemptStartedAtRef.current = Date.now();
    fetchQuiz();
  };

  const formatTime = (seconds: number) => {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}:${s.toString().padStart(2, '0')}`;
  };

  if (loading && !result) return <WorkspacePage id="quiz-player"><WorkspacePanel aria-busy="true"><p role="status">{t('common.loading')}</p></WorkspacePanel></WorkspacePage>;
  if (!quiz || (loadError && !result)) return <WorkspacePage id="quiz-player"><WorkspacePanel bodyClassName="space-y-3" role="alert"><p>{t('common.loadFailed')}</p><Button onClick={() => void fetchQuiz()}>{t('common.retry')}</Button></WorkspacePanel></WorkspacePage>;

  if (quiz.variant_enabled && !quiz.variant_attempt_id && quiz.questions.length === 0 && !result) {
    const startLabel = lang === 'kk' ? 'Нұсқаны бастау' : lang === 'en' ? 'Start variant' : 'Начать вариант';
    const startDescription = lang === 'kk' ? 'Сұрақтар басталғаннан кейін бекітіледі.' : lang === 'en' ? 'Your questions will be pinned when you start.' : 'Вопросы будут закреплены после начала.';
    return <WorkspacePage id="quiz-player" className="mx-auto max-w-4xl"><WorkspacePanel bodyClassName="space-y-4"><h1 className="text-2xl font-semibold">{quiz.title}</h1><p className="text-muted-foreground">{startDescription}</p><Button onClick={() => void startVariant()} disabled={startingVariant || !canAttempt || assignmentBlocked}>{startingVariant ? t('quiz.submitting') : startLabel}</Button></WorkspacePanel></WorkspacePage>;
  }

  const currentQ = quiz.questions[currentIdx];
  const totalQuestions = quiz.questions.length;
  const answeredCount = quiz.questions.filter((q) => hasQuizAnswer(q, answers[q.id])).length;
  const resultScore = result?.attempt.score_percent ?? 0;
  const lessonId = quiz.lesson_id;
  const orderedLessons = courseModules.flatMap((module) => module.lessons || []);
  const currentLessonIndex = orderedLessons.findIndex((lesson) => lesson.id === lessonId);
  const nextLesson = currentLessonIndex >= 0 ? orderedLessons[currentLessonIndex + 1] : undefined;
  const courseHref = parentCourseId
    ? `/courses/${parentCourseId}?lessonId=${encodeURIComponent(lessonId)}`
    : null;
  const nextLessonHref = parentCourseId && nextLesson
    ? `/courses/${parentCourseId}?lessonId=${encodeURIComponent(nextLesson.id)}`
    : null;
  const finishCourseHref = result?.passed && courseHref && currentLessonIndex >= 0 && !nextLesson && !assignmentBlocked
    ? `${courseHref}#finish-course`
    : null;
  const displayedChoices = currentQ
    ? quiz.variant_attempt_id ? currentQ.choices : attemptChoiceOrder(currentQ.choices, JSON.stringify([user?.tenant_id, user?.user_id, quizId]), currentQ.id, attempts.length)
    : [];
  const visibleRemainingSeconds = assignmentRemainingSeconds ?? timeLeft;

  return (
    <WorkspacePage id="quiz-player" className="mx-auto max-w-4xl">
        {/* Header */}
        <header className="flex min-w-0 flex-wrap items-start justify-between gap-5 rounded-2xl border border-border bg-card p-5 shadow-sm sm:p-6">
          <div className="min-w-0 flex-1"><p className="mb-2 text-xs font-semibold leading-5 text-primary">{result ? copy.result : t('quiz.passScore') + ': ' + quiz.pass_score + '%'}</p><h1 className="break-words text-2xl font-semibold leading-tight tracking-tight sm:text-3xl">{quiz.title}</h1></div>
          <div className="flex items-center gap-4">
            {visibleRemainingSeconds !== null && !result && (
              <div
                role="timer"
                aria-live={visibleRemainingSeconds < 60 ? 'assertive' : 'polite'}
                aria-atomic="true"
                aria-label={assignmentRemainingSeconds !== null ? t('quiz.assignmentTimeLeft') : t('quiz.timeLeft')}
                className={
                  'text-lg px-3 py-1 rounded-md font-mono ' +
                  (visibleRemainingSeconds < 60
                    ? 'bg-destructive/15 text-destructive'
                    : 'bg-muted text-foreground')
                }
              >
                {formatTime(visibleRemainingSeconds)}
              </div>
            )}
            {result && (
              <Badge variant={result.passed ? 'default' : 'destructive'} className="text-lg px-3 py-1">
                {resultScore}%
              </Badge>
            )}
          </div>
        </header>

        {assignmentBlocked && !result && (
          <div role="alert" className="rounded-lg border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
            {t('quiz.assignmentExpiredDescription')}
          </div>
        )}

        {!canAttempt && !result && (
          <div role="alert" className="rounded-lg border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive space-y-3">
            <p>{user?.role !== 'student' ? t('courses.backToCourse') : t(attemptsLoaded ? 'quiz.attemptLimit' : 'quiz.attemptHistoryUnavailable')}</p>
            {!attemptsLoaded && <Button variant="outline" onClick={() => void fetchQuiz()}>{t('common.retry')}</Button>}
            {courseHref ? (
              <Link href={courseHref} className="underline">{t('courses.backToCourse')}</Link>
            ) : (
              <Button variant="outline" onClick={() => router.back()}>{t('common.back')}</Button>
            )}
          </div>
        )}

        {/* Results Summary */}
        {result && (
          <WorkspacePanel className={result.review_pending ? 'border-border' : result.passed ? 'border-success/40' : 'border-destructive/40'} bodyClassName="space-y-4 text-center sm:p-8">
              <div className={result.review_pending ? 'text-muted-foreground' : result.passed ? 'text-success' : 'text-destructive'}>
                {result.review_pending ? (
                  <Loader2 className="w-12 h-12 mx-auto animate-spin" />
                ) : result.passed ? (
                  <CheckCircle2 className="w-12 h-12 mx-auto" />
                ) : (
                  <XCircle className="w-12 h-12 mx-auto" />
                )}
              </div>
              <p className="text-lg font-semibold" role="status">
                {result.review_pending ? t('quiz.proctoringPending') : result.message}
              </p>
              {result.review_pending ? (
                <p className="text-sm text-muted-foreground">{t('quiz.proctoringPendingHint')}</p>
              ) : (
                <>
                  <p className="text-sm text-muted-foreground">{result.passed ? copy.passHint : copy.failHint}</p>
                  <p className="text-sm text-muted-foreground">
                    {resultScore}% · {t('quiz.passScore')}: {quiz.pass_score}%
                  </p>
                </>
              )}
              {!result.review_pending && !result.passed && <div className="space-y-2"><p className="text-sm" role="status">{!attemptsLoaded ? t('quiz.attemptHistoryUnavailable') : attemptsUsed >= quiz.attempt_limit ? copy.exhausted : `${copy.attemptsRemaining}: ${Math.max(0, quiz.attempt_limit - attemptsUsed)}`}</p>{!attemptsLoaded && <Button variant="outline" onClick={() => void fetchQuiz()}>{t('common.retry')}</Button>}</div>}
              <Button
                variant="outline"
                onClick={() => void downloadAttempt(result.attempt.id)}
                disabled={downloadingAttemptId !== null}
              >
                {downloadingAttemptId === result.attempt.id ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Download className="mr-2 h-4 w-4" />}
                {downloadingAttemptId === result.attempt.id ? copy.preparing : copy.download}
              </Button>
              {downloadError && <p role="alert" className="text-sm text-destructive">{downloadError}</p>}
              {finishCourseHref && <p className="mt-4 text-sm text-muted-foreground">{t('completionUx.finishHint')}</p>}
              <div className="mt-6 flex flex-wrap justify-center gap-3 border-t border-border pt-5">
                {canAttempt && !assignmentBlocked && !result.passed && (
                  <Button onClick={handleRetry}>{t('quiz.tryAgain')}</Button>
                )}
                {finishCourseHref ? (
                  <Button onClick={() => router.push(finishCourseHref)}>{t('completionUx.goToCompletion')}</Button>
                ) : courseHref ? (
                  <Link href={courseHref}>
                    <Button variant="outline">{t('courses.backToCourse')}</Button>
                  </Link>
                ) : (
                  <Button variant="outline" onClick={() => router.back()}>
                    {t('common.back')}
                  </Button>
                )}
                {result.passed && nextLessonHref && (
                  <Link href={nextLessonHref}>
                    <Button>{t('courses.nextLesson')}</Button>
                  </Link>
                )}
                {!courseHref && (
                  <Link href={getRoleHome(user?.role)}>
                    <Button variant="outline">{t('nav.dashboard')}</Button>
                  </Link>
                )}
              </div>
          </WorkspacePanel>
        )}

        {result?.training_evidence_event_id && user?.role === 'student' && (
          <LearnerEvidenceConfirmation
            eventId={result.training_evidence_event_id}
            activityTitle={quiz.title}
            activityKind="quiz"
          />
        )}

        {/* Proctoring check and recording state */}
        {!result ? <ProctoringCheck controller={proctoring} /> : null}

        {/* Question Navigation */}
        {!result && (
          <WorkspaceToolbar role="navigation" aria-label={t('quiz.questionNumber', { current: currentIdx + 1, total: totalQuestions })} className="gap-2">
            {quiz.questions.map((q, i) => {
              const selected = answers[q.id]?.length > 0;
              return (
                <button
                  key={q.id}
                  aria-current={i === currentIdx ? 'step' : undefined}
                  onClick={() => setCurrentIdx(i)}
                  disabled={attemptBlocked}
                  className={`h-11 min-w-11 rounded-xl px-3 text-sm font-medium border transition-colors ${
                    i === currentIdx
                      ? 'bg-primary text-primary-foreground border-primary'
                      : selected
                      ? 'bg-primary/15 text-primary border-primary/40'
                      : 'bg-card text-foreground border-border hover:border-primary/70'
                  }`}
                >
                  {i + 1}
                </button>
              );
            })}
          </WorkspaceToolbar>
        )}

        {/* Question Display */}
        {currentQ && !result && (
          <WorkspacePanel bodyClassName="space-y-6 sm:p-8">
              <div className="flex min-w-0 items-start gap-3 border-b border-border pb-5">
                <span className="text-sm text-muted-foreground shrink-0">
                  {currentIdx + 1}/{totalQuestions}
                </span>
                <h2 className="min-w-0 break-words text-lg font-semibold leading-7">{currentQ.text}</h2>
              </div>
              <p className="text-xs text-muted-foreground">
                {t('quiz.points')}: {currentQ.points} · {currentQ.type === MATCHING_PAIRS
                  ? matchingCopy(lang).type : currentQ.type === 'ordering'
                    ? orderingCopy(lang).type : currentQ.type === 'MCQ' || currentQ.type === 'single_choice'
                      ? t('authenticatedUi.quizUi.mcq') : currentQ.type}
              </p>
              {currentQ.type === MATCHING_PAIRS ? (
                <MatchingAnswer choices={currentQ.choices} selected={answers[currentQ.id]} questionId={currentQ.id}
                  scope={JSON.stringify([user?.tenant_id, user?.user_id, quizId])} attempt={attempts.length}
                  language={lang} disabled={attemptBlocked} onChange={(ids) => handleStructuredAnswer(currentQ.id, ids)} />
              ) : currentQ.type === 'ordering' ? (
                <OrderingAnswer steps={displayedChoices.map((choice) => ({ ...choice, text: getChoiceLabel(choice) }))}
                  selected={answers[currentQ.id]} language={lang} disabled={attemptBlocked}
                  onChange={(order) => handleStructuredAnswer(currentQ.id, order)} />
              ) : <div className="space-y-2">
                {displayedChoices.map((choice) => {
                  const isSelected = (answers[currentQ.id] || []).includes(choice.id);
                  return (
                    <label
                      key={choice.id}
                        className={`flex min-h-12 items-start gap-3 p-4 rounded-xl border cursor-pointer transition-colors ${
                        isSelected ? 'border-primary bg-primary/10' : 'border-border hover:bg-muted'
                      }`}
                    >
                      <input
                        type={isSingleAnswerQuestionType(currentQ.type) ? 'radio' : 'checkbox'}
                        name={`q-${currentQ.id}`}
                        checked={isSelected}
                        onChange={() => handleSelect(currentQ.id, choice.id, currentQ.type)}
                        disabled={attemptBlocked}
                        className="mt-1 shrink-0"
                      />
                      <span className="min-w-0 break-words text-sm leading-6">{getChoiceLabel(choice)}</span>
                    </label>
                  );
                })}
              </div>}
          </WorkspacePanel>
        )}


        {/* Submit / Navigation */}
        {!result && (
          <WorkspaceToolbar className="items-center justify-between [&_button]:min-h-11 [&_button]:whitespace-normal">
            <Button
              variant="outline"
              onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
              disabled={currentIdx === 0 || attemptBlocked}
            >
              {t('quiz.previous')}
            </Button>
            <span className="text-sm text-muted-foreground">
              {answeredCount}/{totalQuestions}
            </span>
            {currentIdx < totalQuestions - 1 ? (
              <Button disabled={attemptBlocked} onClick={() => setCurrentIdx((i) => Math.min(totalQuestions - 1, i + 1))}>
                {t('quiz.next')}
              </Button>
            ) : (
              <Button
                onClick={() => { void handleSubmit(); }}
                disabled={submitting || answeredCount < totalQuestions || totalQuestions === 0 || attemptBlocked}
              >
                {submitting ? t('quiz.submitting') : t('quiz.finish')}
              </Button>
            )}
          </WorkspaceToolbar>
        )}
        {!result && currentIdx === totalQuestions - 1 && answeredCount < totalQuestions && !attemptBlocked && (
          <p className="text-sm text-muted-foreground" role="status">{t('quiz.answerAllBeforeFinish')}</p>
        )}

        {/* Previous Attempts */}
        {!result && attempts.length > 0 && (
          <WorkspacePanel title={<>{t('quiz.attempts')} ({attemptsUsed}/{quiz.attempt_limit})</>}>
              <div className="divide-y divide-border">
                {attempts.map((a) => (
                  <div key={a.id} className="flex flex-wrap items-center gap-3 py-3 text-sm first:pt-0 last:pb-0">
                    <Badge variant={a.passed ? 'default' : 'outline'}>
                      {a.review_pending ? t('quiz.proctoringPending') : a.proctoring_status === 'technical_failure'
                        ? t('quiz.proctoringTechnicalRetake') : a.proctoring_status === 'rejected'
                          ? t('quiz.proctoringRejected') : `${a.score_percent}%`}
                    </Badge>
                    <span className={`flex items-center gap-1 ${a.passed ? 'text-success' : 'text-destructive'}`}>
                      {a.passed ? <CheckCircle2 className="w-4 h-4" /> : <XCircle className="w-4 h-4" />}
                    </span>
                    <span className="text-muted-foreground">
                      {new Date(a.started_at).toLocaleDateString(lang)}
                    </span>
                    <Button
                      type="button"
                      variant="ghost"
                      className="h-8 px-2"
                      onClick={() => void downloadAttempt(a.id)}
                      disabled={downloadingAttemptId !== null}
                    >
                      {downloadingAttemptId === a.id ? <Loader2 className="mr-1 h-4 w-4 animate-spin" /> : <Download className="mr-1 h-4 w-4" />}
                      {downloadingAttemptId === a.id ? copy.preparing : copy.downloadPdf}
                    </Button>
                  </div>
                ))}
              </div>
              {downloadError && <p role="alert" className="mt-3 text-sm text-destructive">{downloadError}</p>}
          </WorkspacePanel>
        )}
    </WorkspacePage>
  );
}
