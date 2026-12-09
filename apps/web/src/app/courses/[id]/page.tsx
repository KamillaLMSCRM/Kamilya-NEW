'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import { useParams } from 'next/navigation';
import { Button } from '@/components/ui';
import { WorkspaceEmpty, WorkspacePage, WorkspacePanel } from '@/features/workspace-design';
import Link from 'next/link';
import { useAuthStore } from '@/store/authStore';
import { useT } from '@/i18n/useT';
import { toast } from '@/components/ui/Toast';
import { useRouter, useSearchParams } from 'next/navigation';
import { workspaceReturnHref } from '@/lib/workspaceReturn';
import { CheckCircle2, ChevronRight, ChevronLeft, Clock, AlertTriangle } from 'lucide-react';
import { clearAuth } from '@/lib/auth';
import { useIdleTimeout } from '@/lib/useIdleTimeout';
import { LearnerEvidenceConfirmation } from '@/features/learner-workspace/LearnerEvidenceConfirmation';
import { getLearnerWorkspaceCopy } from '@/features/learner-workspace/copy';
import { useLanguageStore } from '@/store/languageStore';
import { contentLanguages, isCourseLanguage } from '@/features/course-authoring/courseLanguages';
import { useCourseLanguage } from '@/features/course-authoring/useCourseLanguage';
import { studentDailyLearningCopy } from '@/features/student-daily-learning/nextAssignment';
import { isTrustedScormBridgeMessage, type ScormBridgeStatus } from '@/features/scorm/bridge';
import { DecisionPracticePlayer, type PracticeEdition } from '@/features/course-authoring/DecisionPractice';
import { LessonContent } from '@/features/course-authoring/LessonContent';

interface Lesson {
  id: string;
  title: string;
  content_type: string;
  content: string | null;
  order_index: number;
  quiz_id?: string | null;
  decision_practice?: PracticeEdition;
}

interface Module {
  id: string;
  title: string;
  description: string;
  order_index: number;
  lessons: Lesson[];
}

interface Course {
  id: string;
  title: string;
  description: string;
  status: string;
  delivery_type?: 'native' | 'scorm';
}

interface QuizInfo {
  id: string;
  title: string;
  pass_score: number;
  time_limit: number | null;
  attempt_limit: number;
  deferral_days: number;
}

interface QuizAttempt {
  score_percent: number;
  passed: boolean;
  completed_at: string;
}

interface QuizLoadState {
  scope: string;
  lessonId: string;
  status: 'loading' | 'ready' | 'none' | 'error';
  quiz: QuizInfo | null;
  attempts: QuizAttempt[];
  passed: boolean;
}

interface AssistantMessage {
  id?: string;
  role: 'user' | 'assistant';
  content: string;
}

interface AssignmentAccessPolicy {
  enrollment_id: string;
  delivery_mode: 'personal_link';
  completion_window_started_at: string | null;
  completion_window_expires_at: string | null;
  due_at: string | null;
  state: 'available' | 'expired' | 'revoked';
}

interface AssignmentAccessWindow {
  server_now: string;
  access_policy: AssignmentAccessPolicy;
}

interface ScormLaunchSession {
  url: string;
  origin: string;
  channel: string;
}

export default function CoursePlayerPage() {
  const params = useParams();
  const courseId = params?.id as string;
  const { t, tp } = useT();
  const lang = useLanguageStore((state) => state.lang);
  const workspaceCopy = getLearnerWorkspaceCopy(lang);
  const [outlineOpen, setOutlineOpen] = useState(false);
  const [assistantOpen, setAssistantOpen] = useState(false);
  const lessonHeadingRef = useRef<HTMLHeadingElement>(null);
  const router = useRouter();
  const searchParams = useSearchParams();
  const requestedLessonId = searchParams.get('lessonId');
  const [course, setCourse] = useState<Course | null>(null);
  const [modules, setModules] = useState<Module[]>([]);
  const [selectedLesson, setSelectedLesson] = useState<Lesson | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);
  const [occurrenceUnavailable, setOccurrenceUnavailable] = useState(false);
  const [completedLessons, setCompletedLessons] = useState<Set<string>>(new Set());
  const [enrolled, setEnrolled] = useState<boolean | null>(null);
  const [courseCompleted, setCourseCompleted] = useState(false);
  const [completionEvidenceEventId, setCompletionEvidenceEventId] = useState<string | null>(null);
  const [completionEvidenceUnavailable, setCompletionEvidenceUnavailable] = useState(false);
  const [enrolling, setEnrolling] = useState(false);
  const [quizLoadState, setQuizLoadState] = useState<QuizLoadState | null>(null);
  const [scormLaunchSession, setScormLaunchSession] = useState<ScormLaunchSession | null>(null);
  const [scormRuntimeStatus, setScormRuntimeStatus] = useState<ScormBridgeStatus | null>(null);
  const [scormLaunchError, setScormLaunchError] = useState('');
  const [scormLaunchLoading, setScormLaunchLoading] = useState(false);
  const scormFrameRef = useRef<HTMLIFrameElement>(null);
  const previewProgressScopeRef = useRef<{ key: string; preview: boolean } | null>(null);
  const dataLoadGenerationRef = useRef(0);
  const quizLoadGenerationRef = useRef(0);
  const mountedRef = useRef(true);
  const assistantScopeRef = useRef('');
  const [assistantMessages, setAssistantMessages] = useState<AssistantMessage[]>([]);
  const [assistantInput, setAssistantInput] = useState('');
  const [assistantLoading, setAssistantLoading] = useState(false);
  const [kioskSession, setKioskSession] = useState(false);
  const [kioskWarningSeconds, setKioskWarningSeconds] = useState<number | null>(null);
  const [assignmentAccessPolicy, setAssignmentAccessPolicy] = useState<AssignmentAccessPolicy | null>(null);
  const [assignmentDeadlineMs, setAssignmentDeadlineMs] = useState<number | null>(null);
  const [assignmentRemainingSeconds, setAssignmentRemainingSeconds] = useState<number | null>(null);
  const token = useAuthStore((s) => s.accessToken);
  const user = useAuthStore((s) => s.user);
  const courseListHref = user?.role === 'student' ? '/my-courses' : workspaceReturnHref(searchParams.get('return_to'), '/courses');
  const isPrivilegedPreview = user?.role === 'admin'
    || user?.role === 'superadmin'
    || user?.role === 'methodologist';
  const requestedLanguage = searchParams.get('language');
  const localeIdentity = user?.role === 'student' ? `${user.tenant_id}:${user.user_id}`
    : isPrivilegedPreview && user ? `preview:${user.tenant_id}:${user.user_id}:${user.role}` : undefined;
  const courseLocale = useCourseLanguage(
    courseId, localeIdentity, isPrivilegedPreview && isCourseLanguage(requestedLanguage) ? requestedLanguage : lang,
  );
  const canPreviewQuiz = user?.role === 'superadmin' || user?.role === 'methodologist';
  const API_URL = process.env.NEXT_PUBLIC_API_URL;
  const selectedLessonId = selectedLesson?.id;
  const previewProgressScope = `${courseId}:${user?.user_id || ''}:${user?.role || ''}:${token || ''}`;
  const assistantScope = `${previewProgressScope}:${selectedLessonId || ''}`;
  const isCurrentScope = (scope: string) => mountedRef.current && previewProgressScopeRef.current?.key === scope;

  useEffect(() => {
    mountedRef.current = true;
    return () => { mountedRef.current = false; };
  }, []);

  useEffect(() => {
    const previous = previewProgressScopeRef.current;
    if (previous && (previous.key !== previewProgressScope || previous.preview !== isPrivilegedPreview)) {
      setLoading(true);
      setCourse(null);
      setModules([]);
      setSelectedLesson(null);
      setCompletedLessons(new Set());
      setEnrolled(null);
      setLoadError(false);
      setOccurrenceUnavailable(false);
      setCourseCompleted(false);
      setCompletionEvidenceEventId(null);
      setCompletionEvidenceUnavailable(false);
      setEnrolling(false);
      setQuizLoadState(null);
      setScormLaunchSession(null);
      setScormRuntimeStatus(null);
      setScormLaunchError('');
      setScormLaunchLoading(false);
      setAssistantMessages([]);
      setAssistantInput('');
      setAssistantLoading(false);
      setAssistantOpen(false);
      setOutlineOpen(false);
      setAssignmentAccessPolicy(null);
      setAssignmentDeadlineMs(null);
      setAssignmentRemainingSeconds(null);
      dataLoadGenerationRef.current += 1;
      quizLoadGenerationRef.current += 1;
    }
    previewProgressScopeRef.current = { key: previewProgressScope, preview: isPrivilegedPreview };
  }, [isPrivilegedPreview, previewProgressScope]);

  useEffect(() => {
    assistantScopeRef.current = assistantScope;
    setAssistantMessages([]);
    setAssistantInput('');
    setAssistantLoading(false);
  }, [assistantScope]);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      setKioskSession(sessionStorage.getItem('kamilya_kiosk_session') === '1');
    }
  }, []);

  const exitKioskCourse = useCallback(() => {
    const returnPath = typeof window !== 'undefined'
      ? sessionStorage.getItem('kamilya_kiosk_return') || '/login'
      : '/login';
    if (typeof window !== 'undefined') {
      sessionStorage.removeItem('kamilya_kiosk_session');
      sessionStorage.removeItem('kamilya_kiosk_return');
    }
    clearAuth();
    router.push(returnPath);
  }, [router]);

  const { warningSeconds } = useIdleTimeout({
    enabled: kioskSession,
    onTimeout: exitKioskCourse,
  });

  useEffect(() => {
    setKioskWarningSeconds(warningSeconds);
  }, [warningSeconds]);

  useEffect(() => {
    if (assignmentDeadlineMs === null) {
      setAssignmentRemainingSeconds(null);
      return;
    }
    const update = () => {
      setAssignmentRemainingSeconds(Math.max(0, Math.ceil((assignmentDeadlineMs - Date.now()) / 1000)));
    };
    update();
    const timer = window.setInterval(update, 1000);
    return () => window.clearInterval(timer);
  }, [assignmentDeadlineMs]);

  const fetchQuizForLesson = useCallback(async (lessonId: string) => {
    if (!token) return;
    const generation = ++quizLoadGenerationRef.current;
    const scope = previewProgressScope;
    const isCurrentRequest = () => quizLoadGenerationRef.current === generation
      && previewProgressScopeRef.current?.key === scope;
    const commit = (state: Omit<QuizLoadState, 'scope' | 'lessonId'>) => {
      if (isCurrentRequest()) setQuizLoadState({ scope, lessonId, ...state });
    };
    setQuizLoadState({
      scope,
      lessonId,
      status: 'loading',
      quiz: null,
      attempts: [],
      passed: false,
    });

    let res: Response;
    try {
      res = await fetch(`${API_URL}/v1/quizzes/by-lesson/${lessonId}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
    } catch {
      commit({ status: 'error', quiz: null, attempts: [], passed: false });
      return;
    }
    if (!isCurrentRequest()) return;
    if (res.status === 404) {
      commit({ status: 'none', quiz: null, attempts: [], passed: false });
      return;
    }
    if (!res.ok) {
      commit({ status: 'error', quiz: null, attempts: [], passed: false });
      return;
    }

    let quiz: QuizInfo;
    try {
      quiz = await res.json();
      if (!quiz || typeof quiz.id !== 'string') throw new Error('Invalid quiz response');
    } catch {
      commit({ status: 'error', quiz: null, attempts: [], passed: false });
      return;
    }
    if (!isCurrentRequest()) return;

    let attempts: QuizAttempt[] = [];
    try {
      const attemptsRes = await fetch(`${API_URL}/v1/quizzes/${quiz.id}/attempts`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!isCurrentRequest()) return;
      if (attemptsRes.ok) {
        const attemptsData: unknown = await attemptsRes.json();
        attempts = Array.isArray(attemptsData) ? attemptsData as QuizAttempt[] : [];
      }
    } catch {
      attempts = [];
    }
    if (!isCurrentRequest()) return;
    commit({
      status: 'ready',
      quiz,
      attempts,
      passed: attempts.some((attempt) => attempt.passed),
    });
  }, [token, API_URL, previewProgressScope]);

  useEffect(() => {
    if (selectedLesson) {
      fetchQuizForLesson(selectedLesson.id);
    }
  }, [selectedLesson, fetchQuizForLesson]);

  useEffect(() => {
    if (!assistantOpen || !token || !courseId || !selectedLessonId || course?.delivery_type === 'scorm') return;
    let cancelled = false;
    const loadMessages = async () => {
      try {
        const res = await fetch(`${API_URL}/v1/learner/assistant/messages?course_id=${courseId}&lesson_id=${selectedLessonId}`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (!res.ok) return;
        const data = await res.json();
        if (!cancelled) {
          setAssistantMessages((Array.isArray(data) ? data : []).map((m: any) => ({
            id: m.id,
            role: m.role,
            content: m.content,
          })));
        }
      } catch {}
    };
    loadMessages();
    return () => {
      cancelled = true;
    };
  }, [assistantOpen, token, courseId, selectedLessonId, course?.delivery_type, API_URL]);

  useEffect(() => {
    if (course?.delivery_type !== 'scorm' || !token || !courseId) return;
    let cancelled = false;
    const loadLaunch = async () => {
      setScormLaunchLoading(true);
      setScormLaunchError('');
      try {
        const res = await fetch(`${API_URL}/v1/scorm/courses/${courseId}/launch`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (!res.ok) {
          const detail = await res.json().catch(() => null);
          throw new Error(typeof detail?.detail === 'string' ? detail.detail : `HTTP ${res.status}`);
        }
        const data = await res.json();
        const launchUrl = typeof data?.launch_url === 'string' ? data.launch_url : '';
        const launchOrigin = typeof data?.launch_origin === 'string' ? data.launch_origin : '';
        const bridgeChannel = typeof data?.bridge_channel === 'string' ? data.bridge_channel : '';
        let parsedLaunch: URL;
        try {
          parsedLaunch = new URL(launchUrl);
        } catch {
          throw new Error(t('authenticatedUi.player.invalidScormUrl'));
        }
        if (
          !launchOrigin
          || !bridgeChannel
          || parsedLaunch.origin !== launchOrigin
          || (typeof window !== 'undefined' && parsedLaunch.origin === window.location.origin)
        ) {
          throw new Error(t('authenticatedUi.player.scormIsolation'));
        }
        if (!cancelled) {
          setScormRuntimeStatus(null);
          setScormLaunchSession({ url: launchUrl, origin: launchOrigin, channel: bridgeChannel });
        }
      } catch (e) {
        if (!cancelled) setScormLaunchError(e instanceof Error ? e.message : t('authenticatedUi.player.openScormFailed'));
      } finally {
        if (!cancelled) setScormLaunchLoading(false);
      }
    };
    loadLaunch();
    return () => {
      cancelled = true;
    };
  }, [course?.delivery_type, token, courseId, API_URL, t]);

  useEffect(() => {
    if (!scormLaunchSession) return;
    const receiveScormStatus = (event: MessageEvent) => {
      if (!isTrustedScormBridgeMessage(event, {
        origin: scormLaunchSession.origin,
        channel: scormLaunchSession.channel,
        source: scormFrameRef.current?.contentWindow || null,
      })) return;
      setScormRuntimeStatus(event.data.status);
    };
    window.addEventListener('message', receiveScormStatus);
    return () => window.removeEventListener('message', receiveScormStatus);
  }, [scormLaunchSession]);

  const fetchData = useCallback(async () => {
    setLoadError(false);
    const requestGeneration = ++dataLoadGenerationRef.current;
    const requestScope = previewProgressScope;
    const requestPreview = isPrivilegedPreview;
    const isCurrentRequest = () => (
      dataLoadGenerationRef.current === requestGeneration
      && previewProgressScopeRef.current?.key === requestScope
      && previewProgressScopeRef.current?.preview === requestPreview
    );
    try {
      const headers: Record<string, string> = {};
      if (token) headers.Authorization = `Bearer ${token}`;

      const [courseRes, structRes, progressRes, accessWindowRes] = await Promise.all([
        fetch(`${API_URL}/v1/courses/${courseId}`, { headers }),
        fetch(`${API_URL}/v1/courses/${courseId}/structure`, { headers }),
        fetch(`${API_URL}/v1/progress/courses/${courseId}/completed-ids`, { headers }),
        fetch(`${API_URL}/v1/courses/${courseId}/access-window`, { headers }),
      ]);
      if (!isCurrentRequest()) return;

      let accessDenied = false;
      if (accessWindowRes.ok) {
        const accessWindow: AssignmentAccessWindow | null = await accessWindowRes.json();
        if (!isCurrentRequest()) return;
        if (accessWindow) {
          const policy = accessWindow.access_policy;
          setAssignmentAccessPolicy(policy);
          accessDenied = policy.state === 'expired' || policy.state === 'revoked';
          const serverNowMs = Date.parse(accessWindow.server_now);
          const deadlines = [policy.completion_window_expires_at, policy.due_at]
            .filter((value): value is string => Boolean(value))
            .map((value) => Date.parse(value))
            .filter((value) => Number.isFinite(value));
          if (deadlines.length > 0 && Number.isFinite(serverNowMs)) {
            const remainingMs = Math.min(...deadlines) - serverNowMs;
            setAssignmentDeadlineMs(Date.now() + Math.max(0, remainingMs));
            accessDenied ||= remainingMs <= 0;
          } else {
            setAssignmentDeadlineMs(null);
          }
        } else {
          setAssignmentAccessPolicy(null);
          setAssignmentDeadlineMs(null);
        }
      }

      // Protected reads intentionally return409 for an expired assignment.
      // Interpret the authoritative access window before treating that as an
      // unavailable course; never offer enrollment, progress or quiz actions.
      if (courseRes.status === 409 && accessDenied) {
        setCourse(null);
        setModules([]);
        setSelectedLesson(null);
        setEnrolled(null);
        setCourseCompleted(false);
        setCompletionEvidenceEventId(null);
        setQuizLoadState(null);
        setAssignmentRemainingSeconds(0);
        return;
      }
      if (!courseRes.ok && courseRes.status !== 404) throw new Error('course_unavailable');

      if (courseRes.ok) {
        const courseData = await courseRes.json();
        if (!isCurrentRequest()) return;
        if (courseData.delivery_type !== 'scorm' && !structRes.ok) throw new Error('structure_unavailable');
        setCourse(courseData);
      }

      const userRole = user?.role;
      const bypass = userRole === 'admin' || userRole === 'superadmin' || userRole === 'methodologist';
      if (bypass) {
        setEnrolled(true);
      } else if (userRole === 'student') {
        const dashboardRes = await fetch(`${API_URL}/v1/student/dashboard`, { headers });
        if (!isCurrentRequest()) return;
        if (dashboardRes.ok) {
          const dashboard = await dashboardRes.json();
          if (!isCurrentRequest()) return;
          // The default course route resolves the server-selected occurrence.
          // Never let an older same-course completion hide the current work.
          const occurrences = (dashboard.enrolled_courses || []).filter(
            (item: { course_id: string }) => item.course_id === courseId,
          );
          const enrolledCourse = occurrences.find((item: { can_resume?: boolean }) => item.can_resume === true)
            ?? occurrences.find((item: { can_resume?: boolean }) => item.can_resume === undefined);
          setOccurrenceUnavailable(occurrences.length > 0 && !enrolledCourse);
          setEnrolled(Boolean(enrolledCourse));
          const isCompleted = enrolledCourse?.enrollment_status === 'completed';
          setCourseCompleted(isCompleted);
          setCompletionEvidenceEventId(null);
          setCompletionEvidenceUnavailable(false);
          if (isCompleted && enrolledCourse?.enrollment_id) {
            const evidenceParams = new URLSearchParams({
              enrollment_id: enrolledCourse.enrollment_id,
              procedure_type: 'training',
              limit: '1',
            });
            try {
              const evidenceRes = await fetch(
                `${API_URL}/v1/training-evidence/events/mine?${evidenceParams.toString()}`,
                { headers },
              );
              if (!evidenceRes.ok) throw new Error('completion_evidence_unavailable');
              const evidenceEvents: Array<{ id: string }> = await evidenceRes.json();
              if (!isCurrentRequest()) return;
              setCompletionEvidenceEventId(evidenceEvents[0]?.id || null);
            } catch {
              if (!isCurrentRequest()) return;
              setCompletionEvidenceUnavailable(true);
            }
          }
        } else {
          throw new Error('assignment_unavailable');
        }
      } else {
        setEnrolled(false);
      }

      let allLessons: Lesson[] = [];
      if (structRes.ok) {
        const data = await structRes.json();
        if (!isCurrentRequest()) return;
        setModules(data.modules || []);
        allLessons = (data.modules || []).flatMap((m: Module) => m.lessons || []);
      }

      let completedIds: Set<string> = new Set();
      if (progressRes.ok) {
        const d = await progressRes.json();
        if (!isCurrentRequest()) return;
        completedIds = new Set(d.completed_lesson_ids || []);
        if (!isPrivilegedPreview) setCompletedLessons(completedIds);
      }

      if (allLessons.length > 0) {
        if (!isCurrentRequest()) return;
        const requestedLesson = requestedLessonId
          ? allLessons.find((lesson) => lesson.id === requestedLessonId)
          : undefined;
        const first = allLessons.find((l) => !completedIds.has(l.id));
        setSelectedLesson(requestedLesson || first || allLessons[0]);
      }
    } catch (e) {
      if (isCurrentRequest()) setLoadError(true);
      console.error(e);
    } finally {
      if (isCurrentRequest()) setLoading(false);
    }
  }, [API_URL, courseId, isPrivilegedPreview, previewProgressScope, requestedLessonId, token, user]);

  useEffect(() => {
    if (courseId) fetchData();
  }, [courseId, fetchData]);

  const handleEnroll = async () => {
    if (!token || !courseId) return;
    const scope = previewProgressScope;
    setEnrolling(true);
    try {
      const res = await fetch(`${API_URL}/v1/courses/${courseId}/enroll`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      });
      if (!isCurrentScope(scope)) return;
      if (res.ok) {
        setEnrolled(true);
        toast.success(t('toast.enrollSuccess'));
      } else {
        const err = await res.json();
        if (!isCurrentScope(scope)) return;
        toast.error(t('toast.enrollError'), { description: err.detail });
      }
    } catch {
      if (isCurrentScope(scope)) toast.error(t('toast.enrollError'));
    } finally {
      if (isCurrentScope(scope)) setEnrolling(false);
    }
  };

  const persistLessonProgress = async (lessonId: string): Promise<boolean> => {
    const scope = previewProgressScope;
    if (assignmentAccessBlocked) return false;
    if (isPrivilegedPreview) {
      setCompletedLessons((previous) => new Set(previous).add(lessonId));
      return true;
    }
    if (!token) return false;
    try {
      const res = await fetch(`${API_URL}/v1/progress/lessons/${lessonId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ completed: true }),
      });
      if (!isCurrentScope(scope)) return false;
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setCompletedLessons((previous) => new Set(previous).add(lessonId));
      return true;
    } catch (e) {
      if (!isCurrentScope(scope)) return false;
      console.error('Failed to persist progress', e);
      toast.error(t('common.saveFailed'), { description: e instanceof Error ? e.message : undefined });
      return false;
    }
  };

  const findNextLesson = (currentId: string): Lesson | null => {
    let found = false;
    for (const mod of modules) {
      for (const lesson of mod.lessons) {
        if (found) return lesson;
        if (lesson.id === currentId) found = true;
      }
    }
    return null;
  };

  const handleNextLesson = async () => {
    const scope = previewProgressScope;
    if (assignmentAccessBlocked) return;
    if (!selectedLesson) return;
    if (!await persistLessonProgress(selectedLesson.id)) return;
    if (!isCurrentScope(scope)) return;
    const next = findNextLesson(selectedLesson.id);
    if (next) {
      if (requestedLessonId === next.id) {
        setSelectedLesson(next);
      } else {
        const nextParams = new URLSearchParams(searchParams.toString());
        nextParams.set('lessonId', next.id);
        router.push(`/courses/${courseId}?${nextParams}`);
      }
    } else {
      const total = modules.reduce((acc, m) => acc + m.lessons.length, 0);
      const completedCountAfterSave = new Set(completedLessons).add(selectedLesson.id).size;
      if (completedCountAfterSave >= total && total > 0 && token && courseId) {
        await finalizeCourseCompletion();
      } else {
        router.push(courseListHref);
      }
    }
  };

  // Finalizes course: calls /complete, auto-issue cert happens server-side.
  // Shows a toast with a "View certificate" action if a cert was issued.
  const finalizeCourseCompletion = async () => {
    const scope = previewProgressScope;
    if (isPrivilegedPreview) {
      toast.success(t('toast.coursePreviewCompleted'));
      router.push(courseListHref);
      return;
    }
    if (!token || !courseId) {
      router.push(courseListHref);
      return;
    }
    try {
      const res = await fetch(`${API_URL}/v1/courses/${courseId}/complete`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!isCurrentScope(scope)) return;
      if (!res.ok) {
        const payload = await res.json().catch(() => null);
        if (!isCurrentScope(scope)) return;
        // The API normalizes structured FastAPI errors to
        // { error, message, details }. Keep accepting the legacy `detail`
        // shape as well so this flow remains compatible during rollouts.
        const details = payload?.details ?? payload?.detail;
        const reason = typeof details === 'object' && details !== null
          ? details.reason
          : undefined;
        if (reason === 'lessons_incomplete') {
          toast.error(t('common.saveFailed'), {
            description: `${details.completed_lessons}/${details.total_lessons}`,
          });
          return;
        }
        if (reason === 'quizzes_incomplete') {
          toast.error(t('common.saveFailed'), {
            description: `${details.passed_quizzes}/${details.total_quizzes}`,
          });
          return;
        }
        const message = typeof payload?.message === 'string'
          ? payload.message
          : typeof payload?.detail === 'string'
            ? payload.detail
            : `HTTP ${res.status}`;
        throw new Error(message);
      }
      const data: { certificate_id?: string; status?: string; training_evidence_event_id?: string } = await res.json().catch(() => ({}));
      if (!isCurrentScope(scope)) return;
      toast.success(t('toast.courseCompleted'));
      if (data.certificate_id) {
        toast.success(t('toast.certificateIssued'), {
          description: data.certificate_id,
          action: {
            label: t('toast.viewCertificate'),
            onClick: () => { if (isCurrentScope(scope)) router.push('/certificates'); },
          },
        });
      }
      if (data.status === 'completed' || data.training_evidence_event_id || data.certificate_id) {
        setCompletionEvidenceEventId(data.training_evidence_event_id ?? null);
        setCompletionEvidenceUnavailable(false);
        setCourseCompleted(true);
      } else {
        router.push(courseListHref);
      }
    } catch (e) {
      if (!isCurrentScope(scope)) return;
      console.error('Course completion failed', e);
      toast.error(t('common.saveFailed'), {
        description: e instanceof Error ? e.message : undefined,
      });
    }
  };

  const handleAssistantSend = async () => {
    const message = assistantInput.trim();
    if (!message || !token || !selectedLesson || assignmentAccessBlocked || assistantLoading) return;
    const scope = previewProgressScope;
    const context = assistantScope;
    const isCurrentAction = () => isCurrentScope(scope) && assistantScopeRef.current === context;
    setAssistantInput('');
    setAssistantMessages((prev) => [...prev, { role: 'user', content: message }]);
    setAssistantLoading(true);
    try {
      const res = await fetch(`${API_URL}/v1/learner/assistant/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ course_id: courseId, lesson_id: selectedLesson.id, message }),
      });
      if (!isCurrentAction()) return;
      if (!res.ok) {
        const detail = await res.json().catch(() => null);
        if (!isCurrentAction()) return;
        throw new Error(typeof detail?.message === 'string' ? detail.message
          : typeof detail?.detail === 'string' ? detail.detail : `HTTP ${res.status}`);
      }
      const data = await res.json();
      if (!isCurrentAction()) return;
      setAssistantMessages((prev) => [...prev, { role: 'assistant', content: data.reply || '' }]);
    } catch (e) {
      if (!isCurrentAction()) return;
      setAssistantMessages((prev) => [...prev, {
        role: 'assistant',
        content: e instanceof Error ? `${t('authenticatedUi.player.assistantReplyFailed')}: ${e.message}` : t('authenticatedUi.player.assistantReplyFailed'),
      }]);
    } finally {
      if (isCurrentAction()) setAssistantLoading(false);
    }
  };

  const totalLessons = modules.reduce((acc, m) => acc + m.lessons.length, 0);
  const completedCount = completedLessons.size;
  const progressPercent = totalLessons > 0 ? Math.round((completedCount / totalLessons) * 100) : 0;
  const assignmentAccessBlocked = assignmentAccessPolicy?.state === 'expired'
    || assignmentAccessPolicy?.state === 'revoked'
    || assignmentRemainingSeconds === 0;

  useEffect(() => {
    if (window.location.hash !== '#finish-course') return;
    const button = document.getElementById('finish-course');
    if (button instanceof HTMLButtonElement && !button.disabled) button.focus();
  }, [loading, quizLoadState, completedLessons, assignmentAccessBlocked]);

  if (loading) return <WorkspacePage id="course-reader" title={t('courses.title')}><WorkspacePanel aria-busy="true"><p role="status">{t('common.loading')}</p></WorkspacePanel></WorkspacePage>;
  if (loadError) return <WorkspacePage id="course-reader" title={t('courses.title')}><WorkspacePanel role="alert" bodyClassName="space-y-3"><p>{t('common.loadFailed')}</p><Button onClick={() => void fetchData()}>{t('common.retry')}</Button></WorkspacePanel></WorkspacePage>;
  if (!course && assignmentAccessBlocked) return <AssignmentAccessExpired />;
  if (!course) return <WorkspacePage id="course-reader" title={t('courses.title')}><WorkspaceEmpty title={t('errors.notFound')} /></WorkspacePage>;

  const kioskSessionNotice = kioskSession && kioskWarningSeconds !== null ? (
    <div className="fixed inset-x-0 top-0 z-50 mx-auto max-w-2xl px-4 pt-4" role="status">
      <div className="rounded-lg border border-warning/30 bg-warning px-4 py-3 text-sm text-warning-foreground shadow-lg">
        {t('authenticatedUi.player.kioskWarning', { seconds: kioskWarningSeconds })}
      </div>
    </div>
  ) : null;

  if (enrolled === false) {
    return (
      <WorkspacePage id="course-reader" className="mx-auto max-w-2xl py-6" title={course.title}>
        {kioskSessionNotice}
        <WorkspacePanel bodyClassName="text-center">
          <p className="text-muted-foreground mb-6">{occurrenceUnavailable ? studentDailyLearningCopy[lang].assignmentAccessRequired : t('courses.enrollRequired')}</p>
          {!occurrenceUnavailable && <button onClick={handleEnroll} disabled={enrolling} className="bg-primary text-primary-foreground px-6 py-2 rounded hover:bg-primary disabled:opacity-50">
            {enrolling ? t('common.saving' as any) : t('courses.enrollButton')}
          </button>}
          <Link href={courseListHref} className="mt-4 flex min-h-11 items-center gap-1 text-sm text-primary hover:underline justify-center">
            <ChevronLeft className="w-4 h-4" /> {t('courses.backToCourses')}
          </Link>
        </WorkspacePanel>
      </WorkspacePage>
    );
  }

  if (courseCompleted) {
    return (
      <WorkspacePage id="course-reader" className="mx-auto max-w-3xl py-6" title={course.title}>
        <WorkspacePanel title={t('completionUx.training')} bodyClassName="space-y-4">
          <p className="flex items-center gap-2 text-success">
            <CheckCircle2 className="h-6 w-6 shrink-0" aria-hidden="true" />
            {t('courses.courseComplete')}
          </p>
          <div className="flex flex-wrap items-center gap-3">
            {user?.role === 'student' && <Link href="/certificates" className="inline-flex min-h-11 items-center rounded-xl bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90">
              {t('courses.viewCertificate')}
            </Link>}
            <Link href={courseListHref} className="inline-flex min-h-11 items-center rounded-xl border border-border px-4 py-2 text-sm font-medium hover:bg-muted">
              {t('courses.backToCourses')}
            </Link>
          </div>
        </WorkspacePanel>
        {completionEvidenceEventId && <LearnerEvidenceConfirmation
          eventId={completionEvidenceEventId}
          activityTitle={course.title}
          activityKind="course"
        />}
        {completionEvidenceUnavailable && <WorkspacePanel title={t('completionUx.documentary')} bodyClassName="space-y-3">
          <p role="alert">{t('evidenceConfirmation.errors.load')}</p>
          <Button variant="outline" onClick={() => void fetchData()}>{t('common.retry')}</Button>
        </WorkspacePanel>}
      </WorkspacePage>
    );
  }

  if (course.delivery_type === 'scorm') {
    return (
      <WorkspacePage id="course-reader" className="flex min-h-screen flex-col gap-4 !space-y-0">
        <header className="flex min-w-0 flex-wrap items-center justify-between gap-3 rounded-2xl border border-border bg-card p-5">
          <div className="min-w-0">
            <Link href={courseListHref} className="flex items-center gap-1 text-sm text-primary hover:underline">
              <ChevronLeft className="w-4 h-4" /> {t('courses.title')}
            </Link>
            <h1 className="mt-2 break-words text-xl font-semibold">{course.title}</h1>
          </div>
          <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-semibold text-primary">SCORM 1.2</span>
        </header>
        {scormLaunchLoading ? (
          <div className="flex flex-1 items-center justify-center text-muted-foreground">{t('common.loading')}</div>
        ) : scormLaunchError ? (
          <div className="flex flex-1 items-center justify-center p-6">
            <div className="max-w-lg rounded-xl border border-destructive/30 bg-card p-6 text-sm shadow-sm">
              <div className="flex items-start gap-3">
                <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-destructive" aria-hidden="true" />
                <div>
                  <p className="font-semibold text-foreground">{t('authenticatedUi.player.openScormCourseFailed')}</p>
                  <p className="mt-1 text-muted-foreground">{scormLaunchError}</p>
                </div>
              </div>
            </div>
          </div>
        ) : scormLaunchSession ? (
          <div className="flex min-h-[70dvh] flex-1 flex-col overflow-hidden rounded-2xl border border-border bg-card">
            <p className="sr-only" aria-live="polite">
              {scormRuntimeStatus ? `SCORM: ${scormRuntimeStatus}` : t('authenticatedUi.player.scormLoading')}
            </p>
            <iframe
              ref={scormFrameRef}
              title={course.title}
              src={scormLaunchSession.url}
              className="block min-h-0 flex-1 border-0 bg-white"
              sandbox="allow-forms allow-same-origin allow-scripts"
              allow="fullscreen"
              referrerPolicy="no-referrer"
            />
          </div>
        ) : null}
      </WorkspacePage>
    );
  }

  const lessonCompleted = selectedLesson ? completedLessons.has(selectedLesson.id) : false;
  const currentQuizState = selectedLessonId
    && quizLoadState?.scope === previewProgressScope
    && quizLoadState.lessonId === selectedLessonId
    ? quizLoadState
    : null;
  const quizStatus = currentQuizState?.status || 'loading';
  const lessonQuiz = currentQuizState?.status === 'ready' ? currentQuizState.quiz : null;
  const quizAttempts = currentQuizState?.status === 'ready' ? currentQuizState.attempts : [];
  const quizPassed = currentQuizState?.status === 'ready' ? currentQuizState.passed : false;
  const hasQuiz = lessonQuiz !== null;

  return (
    <WorkspacePage id="course-reader" className="mx-auto flex min-h-screen max-w-[1600px] flex-col gap-5 !space-y-0 xl:flex-row">
      {kioskSessionNotice}
      {/* Left sidebar — TOC */}
      <div className="flex w-full min-w-0 flex-col self-start overflow-hidden rounded-2xl border border-border bg-card shadow-sm xl:sticky xl:top-6 xl:max-h-[calc(100dvh-3rem)] xl:w-80 xl:shrink-0">
        <div className="border-b border-border p-5">
          <Link href={courseListHref} className="flex items-center gap-1 text-sm text-primary hover:underline">
            <ChevronLeft className="w-4 h-4" /> {t('courses.title')}
          </Link>
          <h2 className="mt-3 break-words font-semibold leading-6">{courseLocale.text('course', courseId, 'title', course.title)}</h2>
          {courseLocale.available.length > 1 && <label className="mt-3 flex flex-wrap items-center gap-2 text-sm">
            {lang === 'kk' ? 'Курс тілі' : lang === 'en' ? 'Course language' : 'Язык курса'}
            <select className="rounded-lg border border-border bg-background p-2"
              value={courseLocale.language} onChange={event => {
                const language = event.target.value;
                if (!isCourseLanguage(language)) return;
                if (!isPrivilegedPreview) {
                  courseLocale.choose(language);
                  return;
                }
                const nextParams = new URLSearchParams(searchParams.toString());
                nextParams.set('language', language);
                router.replace(`/courses/${courseId}?${nextParams}`, { scroll: false });
              }}>
              {courseLocale.available.map(language => <option key={language} value={language}>{contentLanguages[language]}</option>)}
            </select>
          </label>}
          <div className="mt-2 h-2 bg-muted rounded">
            <div className="h-2 bg-primary rounded transition-all" style={{ width: `${progressPercent}%` }} />
          </div>
          <p className="text-xs text-muted-foreground mt-1">
            {t('courses.lessonsCount', {
              done: completedCount,
              totalText: tp('common.counts.lessonTotal', totalLessons),
            })} ({progressPercent}%)
          </p>
          <Button type="button" variant="outline" className="mt-3 w-full xl:hidden" aria-expanded={outlineOpen} aria-controls="learner-course-outline" onClick={() => setOutlineOpen((value) => !value)}>{workspaceCopy.outline}</Button>
        </div>
        <nav id="learner-course-outline" aria-label={workspaceCopy.outline} className={`${outlineOpen ? 'block' : 'hidden'} max-h-[50dvh] xl:max-h-none xl:block flex-1 overflow-y-auto p-4 space-y-3`}>
          {modules.map((mod) => (
            <div key={mod.id}>
              <p className="text-xs font-semibold text-muted-foreground uppercase mb-1">{courseLocale.text('module', mod.id, 'title', mod.title)}</p>
              {mod.lessons.map((lesson) => (
                <button
                  type="button"
                  key={lesson.id}
                  aria-label={`${workspaceCopy.lesson}: ${courseLocale.text('lesson', lesson.id, 'title', lesson.title)}`}
                  aria-current={selectedLesson?.id === lesson.id ? 'step' : undefined}
                  disabled={assignmentAccessBlocked}
                  className={`w-full text-left text-sm p-3 rounded flex items-center gap-2 focus-visible:outline focus-visible:outline-2 focus-visible:outline-primary disabled:opacity-50 ${selectedLesson?.id === lesson.id ? 'bg-primary/10 text-primary font-medium' : 'hover:bg-muted text-foreground'}`}
                  onClick={() => {
                    if (!assignmentAccessBlocked) {
                      setSelectedLesson(lesson);
                      if (requestedLessonId !== lesson.id) {
                        const nextParams = new URLSearchParams(searchParams.toString());
                        nextParams.set('lessonId', lesson.id);
                        router.push(`/courses/${courseId}?${nextParams.toString()}`);
                      }
                      setOutlineOpen(false);
                      lessonHeadingRef.current?.focus();
                    }
                  }}
                >
                  <span className={`w-4 h-4 rounded-full border flex-shrink-0 flex items-center justify-center text-xs ${completedLessons.has(lesson.id) ? 'bg-success text-success-foreground border-success' : 'border-border'}`}>
                    {completedLessons.has(lesson.id) && <CheckCircle2 className="w-3 h-3" />}
                  </span>
                  {courseLocale.text('lesson', lesson.id, 'title', lesson.title)}
                </button>
              ))}
            </div>
          ))}
        </nav>
      </div>

      {/* Center — lesson content + quiz */}
      <div className="min-w-0 flex-1">
        {assignmentAccessPolicy && (
          <AssignmentAccessTimer remainingSeconds={assignmentRemainingSeconds} blocked={assignmentAccessBlocked} />
        )}
        {selectedLesson ? (
          <div className={`mx-auto grid gap-6 ${assistantOpen ? 'max-w-6xl xl:grid-cols-[minmax(0,1fr)_340px]' : 'max-w-3xl'}`}>
            <WorkspacePanel bodyClassName="p-5 sm:p-8" padded={false}>
            <header className="mb-7 flex flex-wrap items-start justify-between gap-4 border-b border-border pb-6">
              <div className="min-w-0 flex-1">
                <h1 ref={lessonHeadingRef} tabIndex={-1} className="break-words text-2xl font-semibold leading-tight tracking-tight focus:outline-none sm:text-3xl">{courseLocale.text('lesson', selectedLesson.id, 'title', selectedLesson.title)}</h1>
                <p className="mt-2 text-sm text-muted-foreground">{workspaceCopy.learningHint}</p>
                {lessonCompleted && <p className="mt-2 text-xs font-medium text-success">{workspaceCopy.materialDone}</p>}
              </div>
              <Button type="button" variant="outline" aria-expanded={assistantOpen} aria-controls="learner-lesson-help" onClick={() => setAssistantOpen((value) => !value)}>{workspaceCopy.help}</Button>
            </header>

            <article className="prose min-w-0 max-w-none break-words text-base leading-8 [&_table]:block [&_table]:overflow-x-auto">
              {selectedLesson.content ? (
                <LessonContent
                  text={courseLocale.text('lesson', selectedLesson.id, 'content', selectedLesson.content)}
                  omitFirstHeading={courseLocale.text('lesson', selectedLesson.id, 'title', selectedLesson.title)}
                  practiceScope={user?.role === 'student'
                    ? { courseId, lessonId: selectedLesson.id, language: courseLocale.language ?? lang } : undefined}
                  className="space-y-4 [&_blockquote]:border-l-4 [&_blockquote]:border-primary/40 [&_blockquote]:pl-4 [&_blockquote]:text-muted-foreground [&_code]:rounded [&_code]:bg-muted [&_code]:px-1.5 [&_h1]:text-3xl [&_h1]:font-bold [&_h2]:mt-8 [&_h2]:text-2xl [&_h2]:font-semibold [&_h3]:mt-6 [&_h3]:text-xl [&_h3]:font-semibold [&_li]:ml-5 [&_ol]:list-decimal [&_table]:w-full [&_table]:border-collapse [&_td]:border [&_td]:border-border [&_td]:p-2 [&_th]:border [&_th]:border-border [&_th]:bg-muted [&_th]:p-2 [&_th]:text-left [&_ul]:list-disc"
                />
              ) : (
                <p className="text-muted-foreground italic">{t('common.noData')}</p>
              )}
            </article>

            {selectedLesson.decision_practice && user?.role === 'student' && (() => {
              const { practice, revision } = selectedLesson.decision_practice;
              const key = JSON.stringify(['decision-practice', user.tenant_id, user.user_id, courseId, selectedLesson.id, revision]);
              return <div className="mt-6">
                <DecisionPracticePlayer key={key} storageKey={key} practice={practice} language={courseLocale.language ?? lang} />
              </div>;
            })()}
            <footer className="mt-8 space-y-4 border-t border-border pt-6 [&_button]:whitespace-normal [&_button]:text-left">
              {quizStatus === 'error' && (
                <div role="alert" className="rounded-lg border border-destructive/40 bg-destructive/5 p-4">
                  <p className="text-sm text-destructive">{t('common.loadFailed')}</p>
                  <Button
                    type="button"
                    variant="outline"
                    className="mt-3"
                    onClick={() => void fetchQuizForLesson(selectedLesson.id)}
                  >
                    {t('common.retry')}
                  </Button>
                </div>
              )}

              {quizStatus === 'ready' && hasQuiz && (
                <div className="border rounded-lg p-6 bg-card shadow-sm">
                  <div className="flex items-center gap-3 mb-4">
                    <div className="w-10 h-10 rounded-full bg-primary/15 flex items-center justify-center">
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" className="text-primary" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>
                      </svg>
                    </div>
                    <div>
                      <h3 className="font-semibold text-foreground">{courseLocale.text('quiz', lessonQuiz.id, 'title', lessonQuiz.title)}</h3>
                      <p className="text-sm text-muted-foreground">
                        {t('quiz.passScore')}: {lessonQuiz.pass_score}%
                        {` · ${t('quiz.attempts')}: ${lessonQuiz.attempt_limit}`}
                      </p>
                    </div>
                  </div>

                  {quizPassed ? (
                    <div className="flex items-center gap-2 text-success">
                      <CheckCircle2 className="w-5 h-5" aria-hidden="true" />
                      <span className="font-medium">
                        {t('quiz.passed')} ({quizAttempts.find(a => a.passed)?.score_percent}%)
                      </span>
                    </div>
                  ) : (
                    <>
                      <div className="flex items-center gap-2 text-sm text-warning bg-warning/10 rounded px-3 py-2 mb-4">
                        <Clock className="w-4 h-4" aria-hidden="true" />
                        <span>
                          {t('quiz.deferralDays')}: {lessonQuiz.deferral_days}
                        </span>
                      </div>

                      {quizAttempts.length > 0 && (
                        <div className="text-sm text-muted-foreground mb-3">
                          {t('quiz.attempts')}: {quizAttempts.length}/{lessonQuiz.attempt_limit}
                          {quizAttempts.length > 0 && (
                            <span className="ml-2">
                              · {t('quiz.bestScore')}: {Math.max(...quizAttempts.map(a => a.score_percent))}%
                            </span>
                          )}
                        </div>
                      )}

                      <div className="flex gap-2">
                        {assignmentAccessBlocked ? (
                          <Button disabled>{t('quiz.startQuiz')} <ChevronRight className="w-4 h-4 ml-1" /></Button>
                        ) : (
                          <Link href={`/courses/quiz/${lessonQuiz.id}${canPreviewQuiz ? '/preview' : ''}?courseId=${encodeURIComponent(courseId)}&lessonId=${encodeURIComponent(selectedLesson.id)}${courseLocale.language ? `&language=${courseLocale.language}` : ''}`}>
                            <Button>{t('quiz.startQuiz')} <ChevronRight className="w-4 h-4 ml-1" /></Button>
                          </Link>
                        )}
                        {isPrivilegedPreview && (
                          <Button variant="outline" onClick={handleNextLesson}>
                            {t('courses.nextLesson')}
                          </Button>
                        )}
                      </div>
                    </>
                  )}
                </div>
              )}

              {quizStatus === 'none' ? (
                <div className="flex items-center gap-3">
                  <Button
                    id={findNextLesson(selectedLesson.id) ? undefined : 'finish-course'}
                    className="scroll-mt-28"
                    onClick={() => void handleNextLesson()}
                    disabled={assignmentAccessBlocked}
                  >
                    {findNextLesson(selectedLesson.id) ? t('courses.nextLesson') : t('courses.finishCourse')}
                    {findNextLesson(selectedLesson.id)
                      ? <ChevronRight className="w-4 h-4 ml-1" />
                      : <CheckCircle2 className="w-4 h-4 ml-1" />}
                  </Button>
                </div>
              ) : quizStatus === 'ready' && lessonCompleted && quizPassed ? (
                <div className="flex items-center gap-3">
                  <span className="flex items-center gap-2 text-success font-medium">
                    <CheckCircle2 className="w-5 h-5" aria-hidden="true" /> {t('quiz.passed')}
                  </span>
                  <Button
                    id={findNextLesson(selectedLesson.id) ? undefined : 'finish-course'}
                    className="scroll-mt-28"
                    variant="outline"
                    onClick={findNextLesson(selectedLesson.id) ? handleNextLesson : () => void finalizeCourseCompletion()}
                    disabled={assignmentAccessBlocked}
                  >
                    {findNextLesson(selectedLesson.id) ? t('courses.nextLesson') : t('courses.finishCourse')}
                    {findNextLesson(selectedLesson.id)
                      ? <ChevronRight className="w-4 h-4 ml-1" />
                      : <CheckCircle2 className="w-4 h-4 ml-1" />}
                  </Button>
                </div>
              ) : null}
            </footer>
            </WorkspacePanel>
            {assistantOpen && <aside id="learner-lesson-help" aria-label={workspaceCopy.help} className="h-fit rounded-xl border border-border bg-card p-4 shadow-sm">
              <div className="mb-3">
                <h2 className="text-sm font-semibold text-foreground">{t('authenticatedUi.player.assistantTitle')}</h2>
                <p className="mt-1 text-xs text-muted-foreground">
                  {t('authenticatedUi.player.assistantHint')}
                </p>
              </div>
              <div className="max-h-[420px] space-y-3 overflow-y-auto rounded-lg bg-muted/40 p-3">
                {assistantMessages.length === 0 ? (
                  <p className="text-xs text-muted-foreground">{t('authenticatedUi.player.noMessages')}</p>
                ) : (
                  assistantMessages.map((m, idx) => (
                    <div key={m.id || idx} className={m.role === 'user' ? 'text-right' : 'text-left'}>
                      <div className={`inline-block max-w-[95%] rounded-lg px-3 py-2 text-sm ${
                        m.role === 'user'
                          ? 'bg-primary text-primary-foreground'
                          : 'bg-card text-foreground border border-border'
                      }`}>
                        {m.content}
                      </div>
                    </div>
                  ))
                )}
                {assistantLoading && <p className="text-xs text-muted-foreground">{t('authenticatedUi.player.assistantThinking')}</p>}
              </div>
              <div className="mt-3 space-y-2">
                <textarea
                  aria-label={t('authenticatedUi.player.assistantPlaceholder')}
                  value={assistantInput}
                  disabled={assignmentAccessBlocked}
                  onChange={(e) => setAssistantInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleAssistantSend();
                    }
                  }}
                  placeholder={t('authenticatedUi.player.assistantPlaceholder')}
                  className="min-h-[84px] w-full resize-none rounded-lg border border-border bg-background px-3 py-2 text-sm outline-none focus:border-primary"
                />
                <Button onClick={handleAssistantSend} disabled={assignmentAccessBlocked || assistantLoading || !assistantInput.trim()} className="w-full">
                {t('authenticatedUi.player.ask')}
                </Button>
              </div>
            </aside>}
          </div>
        ) : (
          <WorkspaceEmpty title={t('common.search')} />
        )}
      </div>
    </WorkspacePage>
  );
}

function AssignmentAccessTimer({
  remainingSeconds,
  blocked,
}: {
  remainingSeconds: number | null;
  blocked: boolean;
}) {
  const { t } = useT();
  if (blocked) {
    return (
      <div className="mx-auto mb-5 max-w-6xl rounded-xl border border-destructive/30 bg-destructive/10 p-4" role="alert">
        <p className="font-semibold text-destructive">{t('authenticatedUi.player.timeExpiredTitle')}</p>
        <p className="mt-1 text-sm text-muted-foreground">{t('authenticatedUi.player.timeExpiredDescription')}</p>
      </div>
    );
  }
  if (remainingSeconds === null) return null;
  return (
    <div className="mx-auto mb-5 flex max-w-6xl items-center justify-between gap-4 rounded-xl border border-warning/30 bg-warning/10 p-4" role="timer" aria-live="polite">
      <div>
        <p className="font-semibold text-foreground">{t('authenticatedUi.player.timeRemaining')}</p>
        <p className="text-sm text-muted-foreground">{t('authenticatedUi.player.timerHint')}</p>
      </div>
      <span className="font-mono text-xl font-bold tabular-nums text-warning-foreground">{formatRemainingTime(remainingSeconds)}</span>
    </div>
  );
}

function AssignmentAccessExpired() {
  const { t } = useT();
  return (
    <WorkspacePage id="course-reader" className="mx-auto max-w-2xl py-6">
      <WorkspacePanel className="border-destructive/30" bodyClassName="text-center" role="alert">
        <AlertTriangle className="mx-auto h-12 w-12 text-destructive" aria-hidden="true" />
        <h1 className="mt-4 text-xl font-bold">{t('authenticatedUi.player.sessionExpiredTitle')}</h1>
        <p className="mt-2 text-muted-foreground">{t('authenticatedUi.player.sessionExpiredDescription')}</p>
      </WorkspacePanel>
    </WorkspacePage>
  );
}

function formatRemainingTime(seconds: number): string {
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const remainder = seconds % 60;
  return [hours, minutes, remainder].map((part) => String(part).padStart(2, '0')).join(':');
}
