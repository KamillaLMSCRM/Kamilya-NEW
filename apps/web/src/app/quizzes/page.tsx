'use client';
import { courseEditorHref } from '@/lib/courseJourneyLinks';

import { useState, useEffect, useLayoutEffect, useCallback, useMemo, useRef } from 'react';
import Link from 'next/link';
import { buttonVariants } from '@/components/ui/button';
import axios from 'axios';
import { Card, CardContent, Button, Badge, Input, Modal } from '@/components/ui';
import { useAuthStore } from '@/store/authStore';
import { hasCapability } from '@/lib/routeRegistry';
import { api } from '@/lib/api';
import { useT, type TranslationKey } from '@/i18n/useT';
import { useConfirm } from '@/components/ui/ConfirmDialog';
import { toast } from '@/components/ui/Toast';
import { MATCHING_PAIRS, MatchingPairEditor, matchingCopy, validMatchingChoices } from '@/features/quiz/MatchingPairs';
import { OrderingButtons, moveOrderingStep, orderingCopy } from '@/features/quiz/OrderingAnswer';
import { QuestionAssistantPreview } from '@/components/quizzes/QuestionAssistantPreview';
import { authorWorkspaceCopy } from '@/features/course-authoring/authorWorkspaceCopy';
import { WorkspacePage, WorkspacePanel, WorkspaceToolbar } from '@/features/workspace-design';
import { bindQuestionDraftScope, clearQuestionDraft, readQuestionDraft, retainQuestionDraft, sameQuestionDraftScope, sameSavedQuestion, type QuestionEditorSnapshot } from '@/features/quiz-authoring/questionDraft';
import { currentAuthorSession, sameAuthorSession } from '@/features/course-authoring/authorSession';
import {
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Circle,
  Lightbulb,
  LoaderCircle,
  Pencil,
  Plus,
  Trash2,
  X,
} from 'lucide-react';

interface QuizChoice {
  id: string;
  text: string;
  is_correct: boolean;
  order_index: number;
}

interface Question {
  id: string;
  text: string;
  type: string;
  points: number;
  explanation: string | null;
  order_index: number;
  pool_group?: string | null;
  choices: QuizChoice[];
}

interface Quiz {
  id: string;
  lesson_id: string;
  title: string;
  pass_score: number;
  time_limit: number | null;
  attempt_limit: number;
  deferral_days: number;
  review_status: 'approved' | 'needs_review';
  variant_config?: { question_count: number; topic_quotas: Record<string, number>; mandatory_question_ids: string[] } | null;
  questions: Question[];
}

// Response shape of GET /v1/quizzes/grouped. The backend returns the full
// course → module → lesson tree with each lesson carrying its quiz (if any),
// plus a flat orphans list for quizzes whose lesson was deleted or nulled.
interface GroupedLesson {
  id: string;
  title: string;
  order_index: number;
  quiz: Quiz | null;
}

interface GroupedModule {
  id: string;
  title: string;
  order_index: number;
  lessons: GroupedLesson[];
}

interface GroupedCourse {
  id: string;
  title: string;
  status: string;
  modules: GroupedModule[];
}

interface OrphanQuiz {
  quiz: Quiz;
  lesson_id: string | null;
}

interface QuizGroupedResponse {
  courses: GroupedCourse[];
  orphans: OrphanQuiz[];
}

const EMPTY_QUESTION = { text: '', type: 'MCQ', points: 1, explanation: '', pool_group: '' };
const EMPTY_CHOICES = () => [
  { text: '', is_correct: true },
  { text: '', is_correct: false },
  { text: '', is_correct: false },
  { text: '', is_correct: false },
];

function questionEditorSnapshot(
  question: Pick<Question, 'text' | 'type' | 'points' | 'explanation' | 'choices' | 'order_index'>,
): QuestionEditorSnapshot {
  return {
    text: question.text,
    type: question.type,
    points: question.points,
    explanation: question.explanation || '',
    order_index: question.order_index,
    choices: [...question.choices]
      .sort((left, right) => left.order_index - right.order_index)
      .map((choice) => ({ id: choice.id, text: choice.text, is_correct: choice.is_correct, order_index: choice.order_index })),
  };
}

function questionEditorIsDirty(
  snapshot: QuestionEditorSnapshot | null,
  question: typeof EMPTY_QUESTION,
  choices: Array<{ id?: string; text: string; is_correct: boolean }>,
): boolean {
  if (!snapshot) return false;
  return snapshot.text !== question.text || snapshot.type !== question.type || snapshot.points !== question.points ||
    snapshot.explanation !== question.explanation || snapshot.choices.length !== choices.length ||
    snapshot.choices.some((choice, index) => choice.id !== choices[index]?.id || choice.text !== choices[index]?.text || choice.is_correct !== choices[index]?.is_correct);
}

function questionTypeLabel(type: string): TranslationKey | null {
  if (type === 'MCQ' || type === 'single_choice') return 'authenticatedUi.quizUi.mcq';
  if (type === 'multiple_choice') return 'authenticatedUi.quizUi.multiple';
  if (type === 'true_false') return 'authenticatedUi.quizUi.trueFalse';
  if (type === 'matching') return 'authenticatedUi.quizUi.matching';
  return null;
}

function apiErrorMessage(error: unknown) {
  if (axios.isAxiosError(error)) {
    const payload = error.response?.data as { message?: string; detail?: string } | undefined;
    if (payload?.message || payload?.detail) return payload.message || payload.detail;
    if (error.response?.status) return `HTTP ${error.response.status}`;
    return error.message;
  }
  return (error as Error).message;
}

function findGroupedQuiz(grouped: QuizGroupedResponse | null, id: string) {
  return grouped?.courses.flatMap((course) => course.modules.flatMap((courseModule) => courseModule.lessons.flatMap((lesson) => lesson.quiz ? [lesson.quiz] : [])))
    .concat(grouped.orphans.map((orphan) => orphan.quiz)).find((quiz) => quiz.id === id) ?? null;
}

export default function QuizzesAdminPage() {
  const { t, tp, lang } = useT();
  const orderCopy = orderingCopy(lang);
  const copy = authorWorkspaceCopy(lang);
  const token = useAuthStore((s) => s.accessToken);
  const actor = useAuthStore((s) => s.user);
  const sessionEpoch = useAuthStore((s) => s.sessionEpoch);
  const latestTokenRef = useRef(token);
  latestTokenRef.current = token;
  const authRef = useRef({ accessToken: token, user: actor, sessionEpoch });
  authRef.current = { accessToken: token, user: actor, sessionEpoch };
  const draftScope = currentAuthorSession(authRef.current);
  const scopeRef = useRef({ identity: draftScope, generation: 0, mounted: true });
  if (scopeRef.current.identity !== draftScope) scopeRef.current = { identity: draftScope, generation: scopeRef.current.generation + 1, mounted: true };
  const requestGenerationRef = useRef({ read: 0, mutation: 0, question: 0 });
  const editorGenerationRef = useRef(0);
  const groupedScopeRef = useRef<typeof draftScope | null>(null);
  const editorOwnerRef = useRef(draftScope);
  const recoveredDraftRef = useRef(readQuestionDraft(draftScope));
  const [draftRestored, setDraftRestored] = useState(false);
  const [draftRecoveryUnavailable, setDraftRecoveryUnavailable] = useState(false);
  const [questionConflict, setQuestionConflict] = useState(false);
    const { confirm, dialog } = useConfirm();
  const [grouped, setGrouped] = useState<QuizGroupedResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);
  const [reviewQuery, setReviewQuery] = useState({ courseId: '', programGenerationJob: '', generationJob: '' });
  const requestedCourseId = reviewQuery.courseId;
  const initialLessonRef = useRef<string | null>(null);
  const openedCorrectionRef = useRef(false);
  const [correctionUnavailable, setCorrectionUnavailable] = useState(false);
  const [selectedQuiz, setSelectedQuiz] = useState<Quiz | null>(null);
  const selectedQuizRef = useRef(selectedQuiz);
  selectedQuizRef.current = selectedQuiz;
  const beginRequest = useCallback((channel: 'read' | 'mutation' | 'question', quizId?: string) => {
    const captured = { ...scopeRef.current };
    if (!captured.mounted || captured.identity !== draftScope || !sameAuthorSession(captured.identity, currentAuthorSession(authRef.current))) return () => false;
    const generation = ++requestGenerationRef.current[channel];
    return () => scopeRef.current.mounted && captured.identity === draftScope && captured.identity === scopeRef.current.identity
      && captured.generation === scopeRef.current.generation && generation === requestGenerationRef.current[channel]
      && sameAuthorSession(captured.identity, currentAuthorSession(authRef.current))
      && (quizId === undefined || selectedQuizRef.current?.id === quizId);
  }, [draftScope]);
  const [editing, setEditing] = useState(false);
  // Cascade selector state — Course → Module → Lesson. Replaces the old
  // free-form "Lesson ID (UUID)" input that forced methodologists to
  // look up UUIDs in the database, which was a usability dead end.
  // Source of truth for the selector is `grouped` (server-provided tree),
  // so no separate state for courses/previews is needed.
  const [openCourses, setOpenCourses] = useState<Record<string, boolean>>({});
  const [newQuiz, setNewQuiz] = useState({
    course_id: '',
    module_id: '',
    lesson_id: '',
    title: '',
    pass_score: 80,
    time_limit: '',
    attempt_limit: 3,
  });
  const [newQuestion, setNewQuestion] = useState(EMPTY_QUESTION);
  const [newChoices, setNewChoices] = useState<Array<{ id?: string; text: string; is_correct: boolean }>>(
    EMPTY_CHOICES
  );
  const [savedQuestionSnapshot, setSavedQuestionSnapshot] = useState<QuestionEditorSnapshot | null>(null);
  const [showCreateQuiz, setShowCreateQuiz] = useState(false);
  const [questionEditorMode, setQuestionEditorMode] = useState<'create' | 'edit' | null>(null);
  const [editingQuestionId, setEditingQuestionId] = useState<string | null>(null);
  const [savingQuestion, setSavingQuestion] = useState(false);
  const [discardQuestionPrompt, setDiscardQuestionPrompt] = useState(false);
  // Inline edit form for pass_score / attempt_limit / time_limit.
  // Previously these were visible-only ("readonly" labels) — adding
  // the edit form is the change requested in the 2026-06-26 review.
  const [editingSettings, setEditingSettings] = useState(false);
  const [settingsDraft, setSettingsDraft] = useState<{
    pass_score: number;
    time_limit: string; // empty string == unlimited, kept as string for the input
    attempt_limit: number;
    variant_enabled: boolean;
    question_count: number;
    topic_quotas: Record<string, number>;
    mandatory_question_ids: string[];
  }>({ pass_score: 80, time_limit: '', attempt_limit: 3, variant_enabled: false, question_count: 1, topic_quotas: {}, mandatory_question_ids: [] });
  const [savingSettings, setSavingSettings] = useState(false);
  // AI draft state. When the methodologist clicks "Generate with AI",
  // we POST /v1/quizzes/generate and stash the draft here so they can
  // review/edit questions before saving. The draft is NEVER persisted
  // to the DB until the methodologist explicitly clicks Save — this
  // is the whole point of having a review step.
  const [aiDraft, setAiDraft] = useState<{
    lesson_id: string;
    suggested_title: string;
    suggested_pass_score: number;
    questions: Array<{
      text: string;
      type: string;
      points: number;
      explanation: string | null;
      order_index: number;
      choices: Array<{ text: string; is_correct: boolean }>;
    }>;
    latency_ms?: number;
  } | null>(null);
  const [aiGenerating, setAiGenerating] = useState(false);
  const [aiDifficulty, setAiDifficulty] = useState<'easy' | 'medium' | 'hard'>('medium');
  const [aiGuidance, setAiGuidance] = useState('');
  useLayoutEffect(() => {
    scopeRef.current.mounted = true;
    bindQuestionDraftScope(draftScope);
    if (editorOwnerRef.current !== draftScope) {
      editorOwnerRef.current = draftScope; groupedScopeRef.current = null;
      recoveredDraftRef.current = readQuestionDraft(draftScope);
      editorGenerationRef.current += 1; initialLessonRef.current = null;
      openedCorrectionRef.current = false;
      setCorrectionUnavailable(false);
      setGrouped(null); setSelectedQuiz(null); setOpenCourses({});
      setNewQuestion(EMPTY_QUESTION); setNewChoices(EMPTY_CHOICES());
      setQuestionEditorMode(null); setEditingQuestionId(null); setSavedQuestionSnapshot(null);
      setSavingQuestion(false); setDiscardQuestionPrompt(false); setQuestionConflict(false);
      setDraftRestored(false); setDraftRecoveryUnavailable(false);
      setShowCreateQuiz(false); setNewQuiz({ course_id: '', module_id: '', lesson_id: '', title: '', pass_score: 80, time_limit: '', attempt_limit: 3 });
      setEditingSettings(false); setSavingSettings(false); setSettingsDraft({ pass_score: 80, time_limit: '', attempt_limit: 3, variant_enabled: false, question_count: 1, topic_quotas: {}, mandatory_question_ids: [] });
      setAiDraft(null); setAiGenerating(false); setAiGuidance(''); setAiDifficulty('medium');
      setLoading(true); setLoadError(false);
    }
    return () => { scopeRef.current.mounted = false; scopeRef.current.generation += 1; };
  }, [draftScope]);
  // Initialize the auth store from localStorage on mount. Without this,
  // if the user refreshes the page (or navigates directly to /quizzes
  // without going through the Layout's useEffect), token is null until
  // Layout re-runs initialize(). This is a no-op if already initialized.
  const initialize = useAuthStore((s) => s.initialize);
  useEffect(() => {
    initialize();
    const params = new URLSearchParams(window.location.search);
    setReviewQuery({
      courseId: params.get('courseId') ?? '',
      programGenerationJob: params.get('programGenerationJob') ?? '',
      generationJob: params.get('generationJob') ?? '',
    });
  }, [initialize]);
  // Single request fetches the entire cascade tree (course → module →
  // lesson → quiz) plus orphans. Replaces the previous two-request flow
  // (`/v1/courses` + lazy `/v1/courses/{id}/preview`) which left quizzes
  // in a misleading "orphan" bucket until previews loaded.
  const fetchGrouped = useCallback(async () => {
    const isCurrent = beginRequest('read');
    if (!latestTokenRef.current || !isCurrent()) return;
    setLoading(true);
    try {
      const res = await api.get<QuizGroupedResponse>('/v1/quizzes/grouped');
      const data = await res.data;
      if (!isCurrent()) return;
      groupedScopeRef.current = draftScope;
      setGrouped(data);
      setLoadError(false);
    } catch {
      if (isCurrent()) setLoadError(true);
    } finally {
      if (isCurrent()) setLoading(false);
    }
  }, [draftScope, beginRequest]);

  useEffect(() => { fetchGrouped(); }, [fetchGrouped]);

  useEffect(() => {
    if (!grouped || groupedScopeRef.current !== draftScope) return;
    if (recoveredDraftRef.current) return;
    const params = new URLSearchParams(window.location.search);
    if (params.has('questionId') || params.has('quizId')) return;
    const lessonId = params.get('lessonId');
    if (!lessonId || initialLessonRef.current === lessonId) return;
    initialLessonRef.current = lessonId;
    for (const course of grouped.courses) {
      for (const courseModule of course.modules) {
        const lesson = courseModule.lessons.find((item) => item.id === lessonId);
        if (lesson) {
          if (lesson.quiz) setSelectedQuiz(lesson.quiz);
          else {
            setNewQuiz((current) => ({ ...current, course_id: course.id, module_id: courseModule.id, lesson_id: lesson.id }));
            setShowCreateQuiz(true);
          }
          setOpenCourses((current) => ({ ...current, [course.id]: true }));
          return;
        }
      }
    }
  }, [grouped, draftScope]);

  useEffect(() => {
    const draft = recoveredDraftRef.current;
    if (!draft || !grouped || groupedScopeRef.current !== draftScope) return;
    const quiz = findGroupedQuiz(grouped, draft.quizId);
    const question = quiz?.questions.find((item) => item.id === draft.questionId);
    if (!quiz || (draft.mode === 'edit' && !question)) {
      setDraftRecoveryUnavailable(true);
      setQuestionConflict(false);
      return; // Keep the draft, but never turn missing saved context into a write target.
    }
    if (draft.mode === 'edit' && question && !sameSavedQuestion(draft.savedSnapshot, questionEditorSnapshot(question))) {
      setQuestionConflict(true); setDraftRecoveryUnavailable(false);
      return;
    }
    recoveredDraftRef.current = null;
    editorGenerationRef.current += 1;
    setSelectedQuiz(quiz); setNewQuestion({ ...draft.question, pool_group: question?.pool_group || '' }); setNewChoices(draft.choices);
    setSavedQuestionSnapshot(draft.savedSnapshot); setEditingQuestionId(draft.questionId); setQuestionEditorMode(draft.mode);
    setDraftRestored(true); setDraftRecoveryUnavailable(false); setQuestionConflict(false);
  }, [grouped, draftScope]);

  useEffect(() => {
    if (questionEditorMode !== 'edit' || !selectedQuiz || !savedQuestionSnapshot || groupedScopeRef.current !== draftScope) return;
    const saved = findGroupedQuiz(grouped, selectedQuiz.id)?.questions.find((question) => question.id === editingQuestionId);
    setQuestionConflict(!saved || !sameSavedQuestion(savedQuestionSnapshot, questionEditorSnapshot(saved)));
  }, [grouped, selectedQuiz, editingQuestionId, questionEditorMode, savedQuestionSnapshot, draftScope]);

  const selectedContext = useMemo(() => {
    if (!selectedQuiz || !grouped) return null;
    for (const course of grouped.courses) {
      for (const courseModule of course.modules) {
        const lesson = courseModule.lessons.find((item) => item.quiz?.id === selectedQuiz.id);
        if (lesson) return { course, module: courseModule, lesson };
      }
    }
    return null;
  }, [grouped, selectedQuiz]);

  // Resolve the course currently selected in the create-quiz cascade
  // from the server-provided tree. Replaces the old `previews[course_id]`
  // lookup, since with the grouped endpoint we already have all modules
  // and lessons in memory — no per-course fetch needed.
  const selectedCourseInForm = useMemo(
    () => grouped?.courses.find((c) => c.id === newQuiz.course_id) ?? null,
    [grouped, newQuiz.course_id]
  );

  const handleCreateQuiz = async () => {
    const title = newQuiz.title.trim();
    const isCurrent = beginRequest('mutation');
    if (!latestTokenRef.current || !newQuiz.lesson_id || !title || !isCurrent()) return;
    try {
      const res = await api.post<Quiz>('/v1/quizzes', {
        lesson_id: newQuiz.lesson_id,
        title,
        pass_score: newQuiz.pass_score,
        time_limit: newQuiz.time_limit ? parseInt(newQuiz.time_limit) : null,
        attempt_limit: newQuiz.attempt_limit,
      });
      const quiz = await res.data;
      if (!isCurrent()) return;
      setSelectedQuiz(quiz);
      setShowCreateQuiz(false);
      setNewQuiz({
        course_id: '',
        module_id: '',
        lesson_id: '',
        title: '',
        pass_score: 80,
        time_limit: '',
        attempt_limit: 3,
      });
      // Refresh the tree so the new quiz appears under the chosen lesson.
      await fetchGrouped();
    } catch (error) {
      if (isCurrent()) toast.error(`${t('authenticatedUi.quizUi.createFailed')}: ${apiErrorMessage(error)}`);
    }
  };

  // Call POST /v1/quizzes/generate — backend calls the LLM (Qwen on DGX,
  // falls back to DeepSeek) and returns a draft. We do NOT save yet;
  // the methodologist reviews in the preview modal first.
  const handleGenerateWithAI = async () => {
    const isCurrent = beginRequest('mutation');
    if (!latestTokenRef.current || !newQuiz.lesson_id || !isCurrent()) return;
    setAiGenerating(true);
    try {
      const res = await api.post('/v1/quizzes/generate', {
          lesson_id: newQuiz.lesson_id,
          num_questions: 8,
          difficulty: aiDifficulty,
          language: 'ru',
          guidance: aiGuidance.trim() || null,
      });
      const draft = await res.data;
      if (!isCurrent()) return;
      setAiDraft(draft);
      // Pre-fill the create form with the AI's suggested values so the
      // methodologist can tweak before saving.
      setNewQuiz((p) => ({
        ...p,
        title: draft.suggested_title,
        pass_score: draft.suggested_pass_score,
      }));
    } catch (e) {
      if (isCurrent()) toast.error(`${t('authenticatedUi.quizUi.aiFailed')}: ${apiErrorMessage(e)}`);
    } finally {
      if (isCurrent()) setAiGenerating(false);
    }
  };

  // Persist the AI draft as a real Quiz + Questions. We do this in two
  // calls because the existing POST /v1/quizzes schema doesn't accept
  // questions inline. POST returns the empty quiz; we then POST each
  // question one at a time. (Acceptable trade-off — methodologist is
  // already reviewing the draft at this point, the latency is fine.)
  const handleSaveAiDraft = async () => {
    const isCurrent = beginRequest('mutation');
    if (!aiDraft || !latestTokenRef.current || !isCurrent()) return;
    if (!newQuiz.lesson_id) {
      toast.error(t('authenticatedUi.quizUi.selectLesson'));
      return;
    }
    setAiGenerating(true);
    try {
      // 1. Create the empty quiz shell.
      const createRes = await api.post<Quiz>('/v1/quizzes', {
          lesson_id: newQuiz.lesson_id,
          title: newQuiz.title || aiDraft.suggested_title,
          pass_score: newQuiz.pass_score,
          time_limit: newQuiz.time_limit ? parseInt(newQuiz.time_limit) : null,
          attempt_limit: newQuiz.attempt_limit,
      });
      const quiz = await createRes.data;
      if (!isCurrent()) return;

      // 2. Add each question. Failures here leave a partial quiz — the
      // methodologist can edit/clean it up via the regular UI.
      let added = 0;
      for (const q of aiDraft.questions) {
        if (!isCurrent()) return;
        try {
          await api.post(`/v1/quizzes/${quiz.id}/questions`, {
            text: q.text,
            type: q.type,
            points: q.points,
            explanation: q.explanation,
            order_index: q.order_index,
            choices: q.choices.map((c, i) => ({
              text: c.text,
              is_correct: c.is_correct,
              order_index: i,
            })),
          });
          if (!isCurrent()) return;
          added++;
        } catch (error) {
          // fetch() used to continue after an HTTP error but abort after a
          // transport failure. Axios rejects for both, so distinguish them.
          if (!axios.isAxiosError(error) || !error.response) throw error;
        }
      }

      // 3. Refresh everything.
      if (!isCurrent()) return;
      setAiDraft(null);
      setShowCreateQuiz(false);
      setAiGuidance('');
      await fetchGrouped();
      if (!isCurrent()) return;
      toast.success(
        t('authenticatedUi.quizUi.created', { added, total: tp('common.counts.question', aiDraft.questions.length) })
      );
    } catch (e) {
      if (isCurrent()) toast.error(`${t('authenticatedUi.quizUi.saveFailed')}: ${apiErrorMessage(e)}`);
    } finally {
      if (isCurrent()) setAiGenerating(false);
    }
  };

  const applyUpdatedQuiz = useCallback((updated: Quiz, isCurrent: () => boolean) => {
    if (!isCurrent()) return;
    setSelectedQuiz((current) => isCurrent() ? updated : current);
    setGrouped((current) => {
      if (!current || !isCurrent()) return current;
      return {
        ...current,
        courses: current.courses.map((course) => ({
          ...course,
          modules: course.modules.map((module) => ({
            ...module,
            lessons: module.lessons.map((lesson) =>
              lesson.quiz?.id === updated.id ? { ...lesson, quiz: updated } : lesson
            ),
          })),
        })),
        orphans: current.orphans.map((orphan) =>
          orphan.quiz.id === updated.id ? { ...orphan, quiz: updated } : orphan
        ),
      };
    });
  }, []);

  const resetQuestionEditor = () => {
    if (savingQuestion) return;
    clearQuestionDraft(draftScope);
    editorGenerationRef.current += 1; setQuestionConflict(false);
    setDraftRestored(false);
    setQuestionEditorMode(null);
    setEditingQuestionId(null);
    setSavedQuestionSnapshot(null);
    setDiscardQuestionPrompt(false);
  };

  const closeQuestionEditor = () => {
    if (savingQuestion) return;
    if (isQuestionEditorDirty) { setDiscardQuestionPrompt(true); return; }
    resetQuestionEditor();
  };

  const openCreateQuestionEditor = () => {
    if (recoveredDraftRef.current) return;
    editorGenerationRef.current += 1; setQuestionConflict(false);
    setDraftRestored(false);
    setNewQuestion(EMPTY_QUESTION);
    const choices = EMPTY_CHOICES();
    setNewChoices(choices);
    setEditingQuestionId(null);
    setSavedQuestionSnapshot({ ...EMPTY_QUESTION, choices });
    setDiscardQuestionPrompt(false);
    setQuestionEditorMode('create');
  };

  const openEditQuestionEditor = useCallback((question: Question) => {
    if (recoveredDraftRef.current) return;
    editorGenerationRef.current += 1; setQuestionConflict(false);
    setDraftRestored(false);
    setDiscardQuestionPrompt(false);
    setNewQuestion({
      text: question.text,
      type: question.type,
      points: question.points,
      explanation: question.explanation || '',
      pool_group: question.pool_group || '',
    });
    setNewChoices(
      question.choices.length > 0
        ? [...question.choices]
            .sort((left, right) => left.order_index - right.order_index)
            .map((choice) => ({
              id: choice.id,
              text: choice.text,
              is_correct: choice.is_correct,
            }))
        : EMPTY_CHOICES()
    );
    setEditingQuestionId(question.id);
    setSavedQuestionSnapshot(questionEditorSnapshot(question));
    setQuestionEditorMode('edit');
  }, []);

  useEffect(() => {
    if (!grouped || groupedScopeRef.current !== draftScope || openedCorrectionRef.current || recoveredDraftRef.current || questionEditorMode) return;
    const params = new URLSearchParams(window.location.search);
    if (!params.has('questionId') && !params.has('quizId')) return;
    openedCorrectionRef.current = true;
    const course = grouped.courses.find((item) => item.id === params.get('courseId') && item.status === 'draft');
    const quiz = course?.modules.flatMap((module) => module.lessons)
      .find((lesson) => lesson.quiz?.id === params.get('quizId'))?.quiz;
    const question = quiz?.questions.find((item) => item.id === params.get('questionId'));
    if (!course || !quiz || !question) {
      setCorrectionUnavailable(true);
      return;
    }
    setOpenCourses((current) => ({ ...current, [course.id]: true }));
    setSelectedQuiz(quiz);
    openEditQuestionEditor(question);
  }, [grouped, draftScope, questionEditorMode, openEditQuestionEditor]);

  const isQuestionEditorDirty = useMemo(
    () => questionEditorIsDirty(savedQuestionSnapshot, newQuestion, newChoices),
    [newChoices, newQuestion, savedQuestionSnapshot],
  );

  useLayoutEffect(() => {
    if (editorOwnerRef.current !== draftScope || !questionEditorMode || !selectedQuiz || !savedQuestionSnapshot) return;
    if (!sameQuestionDraftScope(draftScope, currentAuthorSession(authRef.current))) return;
    if (!isQuestionEditorDirty) { clearQuestionDraft(draftScope); return; }
    retainQuestionDraft(draftScope, { quizId: selectedQuiz.id, questionId: editingQuestionId, mode: questionEditorMode, question: newQuestion, choices: newChoices, savedSnapshot: savedQuestionSnapshot });
  }, [draftScope, questionEditorMode, selectedQuiz, savedQuestionSnapshot, isQuestionEditorDirty, editingQuestionId, newQuestion, newChoices]);

  useEffect(() => {
    if (!questionEditorMode || (!isQuestionEditorDirty && !savingQuestion)) return;
    const guardUnload = (event: BeforeUnloadEvent) => { event.preventDefault(); event.returnValue = ''; };
    window.addEventListener('beforeunload', guardUnload);
    return () => window.removeEventListener('beforeunload', guardUnload);
  }, [questionEditorMode, isQuestionEditorDirty, savingQuestion]);

  const handleSaveQuestion = async () => {
    if (!latestTokenRef.current || !selectedQuiz || !questionEditorMode || !newQuestion.text.trim() || questionConflict) return;
    const currentRequest = beginRequest('question', selectedQuiz.id);
    const editorGeneration = editorGenerationRef.current;
    const isCurrent = () => currentRequest() && editorGeneration === editorGenerationRef.current;
    if (!isCurrent()) return;
    if (questionEditorMode === 'edit') {
      const saved = findGroupedQuiz(grouped, selectedQuiz.id)?.questions.find((question) => question.id === editingQuestionId);
      if (!saved || !savedQuestionSnapshot || !sameSavedQuestion(savedQuestionSnapshot, questionEditorSnapshot(saved))) { setQuestionConflict(true); return; }
    }
    const matching = newQuestion.type === MATCHING_PAIRS;
    if (matching && !validMatchingChoices(newChoices)) {
      toast.error(matchingCopy(lang).invalid);
      return;
    }
    const choices = newChoices
      .filter((choice) => choice.text.trim())
      .map((choice, index) => ({
        ...(choice.id ? { id: choice.id } : {}),
        text: choice.text.trim(),
        is_correct: !matching && newQuestion.type !== 'ordering' && choice.is_correct,
        order_index: index,
      }));
    if (choices.length < 2) {
      toast.error(t('authenticatedUi.quizUi.minChoices'));
      return;
    }
    if (!matching && newQuestion.type !== 'ordering' && !choices.some((choice) => choice.is_correct)) {
      toast.error(t('authenticatedUi.quizUi.correctChoice'));
      return;
    }

    setSavingQuestion(true);
    const submittedDraft = readQuestionDraft(draftScope);
    try {
      const isEditing = questionEditorMode === 'edit' && editingQuestionId;
      const payload = {
          text: newQuestion.text.trim(),
          type: newQuestion.type,
          points: Math.max(1, newQuestion.points),
          explanation: newQuestion.explanation.trim() || null,
          pool_group: newQuestion.pool_group.trim() || null,
          order_index: isEditing
            ? selectedQuiz.questions.find((question) => question.id === editingQuestionId)
                ?.order_index ?? 0
            : selectedQuiz.questions.length,
          choices,
      };
      const res = isEditing
        ? await api.put<Quiz>(`/v1/quizzes/${selectedQuiz.id}/questions/${editingQuestionId}`, payload)
        : await api.post<Quiz>(`/v1/quizzes/${selectedQuiz.id}/questions`, payload);
      const updated = await res.data;
      if (!isCurrent()) return;
      if (updated.id !== selectedQuiz.id) throw new Error('Quiz identity mismatch');
      applyUpdatedQuiz(updated, isCurrent);
      clearQuestionDraft(draftScope, submittedDraft);
      setDraftRestored(false);
      setQuestionEditorMode(null);
      setEditingQuestionId(null);
      setSavedQuestionSnapshot(null);
      setDiscardQuestionPrompt(false);
      toast.success(isEditing ? t('authenticatedUi.quizUi.questionUpdated') : t('authenticatedUi.quizUi.questionAdded'));
    } catch (error) {
      if (isCurrent()) toast.error(t('authenticatedUi.quizUi.saveQuestionFailed'), { description: apiErrorMessage(error) });
    } finally {
      if (isCurrent()) setSavingQuestion(false);
    }
  };

  const handleDeleteQuestion = async (questionId: string) => {
    if (!latestTokenRef.current || !selectedQuiz) return;
    const isCurrent = beginRequest('mutation', selectedQuiz.id);
    if (!isCurrent()) return;
    const ok = await confirm({
      title: t('dialogs.confirmDeleteQuestion'),
      variant: 'danger',
      confirmLabel: t('dialogs.delete'),
    });
    if (!ok || !isCurrent()) return;
    try {
      const res = await api.delete<Quiz>(`/v1/quizzes/${selectedQuiz.id}/questions/${questionId}`);
      const quiz = await res.data;
      if (!isCurrent()) return;
      if (quiz.id !== selectedQuiz.id) throw new Error('Quiz identity mismatch');
      applyUpdatedQuiz(quiz, isCurrent);
      return;
    } catch (error) {
      if (isCurrent()) toast.error(t('authenticatedUi.quizUi.deleteQuestionFailed'), { description: apiErrorMessage(error) });
    }
  };

  const handleDeleteQuiz = async (quizId: string) => {
    const isCurrent = beginRequest('mutation', quizId);
    if (!latestTokenRef.current || !isCurrent()) return;
    const ok = await confirm({
      title: t('dialogs.confirmDeleteQuiz'),
      variant: 'danger',
      confirmLabel: t('dialogs.delete'),
    });
    if (!ok || !isCurrent()) return;
    try {
      await api.delete(`/v1/quizzes/${quizId}`);
      if (!isCurrent()) return;
      setSelectedQuiz(null);
      await fetchGrouped();
      return;
    } catch (error) {
      if (isCurrent()) toast.error(t('authenticatedUi.quizUi.deleteQuizFailed'), { description: apiErrorMessage(error) });
    }
  };

  // Start editing pass_score / time_limit / attempt_limit for the
  // currently selected quiz. Pre-fills from the live quiz object so
  // the user sees current values in the inputs.
  const startEditSettings = (quiz: Quiz) => {
    const variant = quiz.variant_config;
    setSettingsDraft({
      pass_score: quiz.pass_score,
      time_limit: quiz.time_limit != null ? String(quiz.time_limit) : '',
      attempt_limit: quiz.attempt_limit,
      variant_enabled: Boolean(variant),
      question_count: variant?.question_count ?? quiz.questions.length,
      topic_quotas: variant?.topic_quotas ?? {},
      mandatory_question_ids: variant?.mandatory_question_ids ?? [],
    });
    setEditingSettings(true);
  };

  // Persist the edited settings via PUT /v1/quizzes/{id}. Backend
  // already supports partial updates on these three fields — see
  // Pydantic QuizUpdate in app.modules.quizzes.schemas.
  const handleSaveQuizSettings = async () => {
    if (!selectedQuiz || !latestTokenRef.current) return;
    const isCurrent = beginRequest('mutation', selectedQuiz.id);
    if (!isCurrent()) return;
    setSavingSettings(true);
    try {
      const body: Record<string, unknown> = {
        pass_score: settingsDraft.pass_score,
        attempt_limit: settingsDraft.attempt_limit,
        variant_config: settingsDraft.variant_enabled ? {
          question_count: settingsDraft.question_count,
          topic_quotas: settingsDraft.topic_quotas,
          mandatory_question_ids: settingsDraft.mandatory_question_ids,
        } : null,
      };
      const tl = settingsDraft.time_limit.trim();
      if (tl === '') {
        body.time_limit = null;
      } else {
        const n = parseInt(tl, 10);
        if (!Number.isFinite(n) || n <= 0) {
          toast.error(t('authenticatedUi.quizUi.timeInvalid'));
          return;
        }
        body.time_limit = n;
      }
      const res = await api.put<Quiz>(`/v1/quizzes/${selectedQuiz.id}`, body);
      const updated = await res.data;
      if (!isCurrent()) return;
      if (updated.id !== selectedQuiz.id) throw new Error('Quiz identity mismatch');
      applyUpdatedQuiz(updated, isCurrent);
      setEditingSettings(false);
      toast.success(t('authenticatedUi.quizUi.settingsSaved'));
    } catch (e) {
      if (isCurrent()) toast.error(`${t('authenticatedUi.quizUi.saveFailed')}: ${apiErrorMessage(e)}`);
    } finally {
      if (isCurrent()) setSavingSettings(false);
    }
  };

  const handleApproveQuiz = async () => {
    if (!selectedQuiz || !latestTokenRef.current) return;
    const isCurrent = beginRequest('mutation', selectedQuiz.id);
    if (!isCurrent()) return;
    try {
      const response = await api.post<Quiz>(`/v1/quizzes/${selectedQuiz.id}/approve`);
      const updated = await response.data;
      if (!isCurrent()) return;
      if (updated.id !== selectedQuiz.id) throw new Error('Quiz identity mismatch');
      applyUpdatedQuiz(updated, isCurrent);
      toast.success(t('authenticatedUi.quizUi.approved'));
    } catch (error) {
      if (isCurrent()) toast.error(`${t('authenticatedUi.quizUi.approveFailed')}: ${apiErrorMessage(error)}`);
    }
  };

  // (Removed dev-only "Load quiz by ID" handler — the grouped list panel
// is the only supported way to pick a quiz now. Methodologists don't
// have access to UUIDs without opening the database.)

  if (editorOwnerRef.current !== draftScope) return <WorkspacePage id="quiz-authoring"><WorkspacePanel><p role="status">{t('common.loading')}</p></WorkspacePanel></WorkspacePage>;

  const visibleCourses = grouped?.courses.filter((course) => !requestedCourseId || course.id === requestedCourseId) ?? [];
  const visibleOrphans = requestedCourseId ? [] : grouped?.orphans ?? [];
  const visibleQuizCount = visibleCourses.reduce((count, course) => count + course.modules.reduce(
    (moduleCount, module) => moduleCount + module.lessons.filter((lesson) => lesson.quiz).length, 0), visibleOrphans.length);
  const scopedCourse = requestedCourseId ? visibleCourses[0] : undefined;

  return (
    <WorkspacePage id="quiz-authoring" className="mx-auto max-w-[1560px]" title={t('authenticatedUi.quizUi.title')} icon={<CheckCircle2 />} actions={
        <Button onClick={() => setShowCreateQuiz(!showCreateQuiz)} className="h-11 px-5">
          {t('quiz.create')}
        </Button>
      }>

      {requestedCourseId && <WorkspaceToolbar className="items-center gap-3">
        {scopedCourse && <>
          <span className="break-words text-sm font-medium">{scopedCourse.title}</span>
          <Link className="inline-flex min-h-10 items-center text-sm text-primary hover:underline"
            href={courseEditorHref(scopedCourse.id, reviewQuery, '#course-release')}>{t('releaseSteps.back')}</Link>
        </>}
        <a href="/quizzes" className="inline-flex min-h-10 items-center text-sm text-primary hover:underline">{t('releaseSteps.allQuizzes')}</a>
      </WorkspaceToolbar>}

      {correctionUnavailable && <p role="alert" className="rounded-lg border border-border p-4 text-sm">{copy.correctionUnavailable}</p>}

      {recoveredDraftRef.current && (draftRecoveryUnavailable || questionConflict) && <div role="alert" className="space-y-3 rounded-lg border border-amber-300 p-4 text-sm">
        <p>{questionConflict ? copy.draftConflict : copy.draftRecoveryUnavailable}</p>
        <div className="space-y-2 whitespace-pre-wrap rounded-md border border-border bg-muted/30 p-3">
          <p>{recoveredDraftRef.current.question.text}</p>
          {recoveredDraftRef.current.choices.map((choice, index) => <p key={choice.id ?? index}>{choice.is_correct ? '✓ ' : ''}{choice.text}</p>)}
          <p>{recoveredDraftRef.current.question.explanation}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="outline" onClick={() => void fetchGrouped()}>{copy.retry}</Button>
          <Button variant="outline" onClick={() => { clearQuestionDraft(draftScope); recoveredDraftRef.current = null; setDraftRecoveryUnavailable(false); setQuestionConflict(false); }}>{copy.discard}</Button>
        </div>
      </div>}

      {/* Create Quiz Form */}
      {showCreateQuiz && (
        <Card>
          <CardContent className="p-4 space-y-3">
            <h3 className="font-semibold">{t('quiz.create')}</h3>
            {/* Cascade selector: Курс → Модуль → Урок.
                The old free-form Lesson ID input was a usability dead end
                — methodologists had no way to discover the UUID. We now
                use the tree returned by GET /v1/quizzes/grouped (already
                loaded into `grouped`) to enumerate lessons in the chosen
                course, marking ones that already have a quiz so we don't
                accidentally create a second quiz for the same lesson. */}
            <div className="grid md:grid-cols-3 gap-2">
              <div>
                <label htmlFor="new-quiz-course" className="text-sm text-muted-foreground">{t('authenticatedUi.quizUi.course')}</label>
                <select
                  id="new-quiz-course"
                  className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                  value={newQuiz.course_id}
                  onChange={(e) => {
                    const cid = e.target.value;
                    setNewQuiz((p) => ({ ...p, course_id: cid, module_id: '', lesson_id: '' }));
                  }}
                >
                <option value="">— {t('authenticatedUi.quizUi.selectCourse').toLowerCase()} —</option>
                  {grouped?.courses.map((c) => (
                    <option key={c.id} value={c.id}>{c.title}</option>
                  ))}
                </select>
              </div>
              <div>
                <label htmlFor="new-quiz-module" className="text-sm text-muted-foreground">{t('authenticatedUi.quizUi.module')}</label>
                <select
                  id="new-quiz-module"
                  className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                  value={newQuiz.module_id}
                  onChange={(e) => setNewQuiz((p) => ({ ...p, module_id: e.target.value, lesson_id: '' }))}
                  disabled={!newQuiz.course_id}
                >
                  <option value="">— {t('authenticatedUi.quizUi.selectModule').toLowerCase()} —</option>
                  {selectedCourseInForm?.modules.map((m) => (
                    <option key={m.id} value={m.id}>{m.title}</option>
                  ))}
                </select>
              </div>
              <div>
                <label htmlFor="new-quiz-lesson" className="text-sm text-muted-foreground">{t('authenticatedUi.quizUi.lesson')}</label>
                <select
                  id="new-quiz-lesson"
                  className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                  value={newQuiz.lesson_id}
                  onChange={(e) => setNewQuiz((p) => ({ ...p, lesson_id: e.target.value }))}
                  disabled={!newQuiz.module_id}
                >
                  <option value="">— {t('authenticatedUi.quizUi.selectLesson').toLowerCase()} —</option>
                  {selectedCourseInForm?.modules
                    .find((m) => m.id === newQuiz.module_id)
                    ?.lessons.map((l) => (
                      <option key={l.id} value={l.id} disabled={l.quiz != null}>
                        {l.title}{l.quiz ? t('authenticatedUi.quizUi.hasTest') : ''}
                      </option>
                    ))}
                </select>
              </div>
            </div>
            <label htmlFor="new-quiz-title" className="sr-only">{t('quiz.title')}</label>
            <Input
              id="new-quiz-title"
              placeholder={t('quiz.title')}
              value={newQuiz.title}
              onChange={(e) => setNewQuiz((p) => ({ ...p, title: e.target.value }))}
            />
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label htmlFor="new-quiz-pass-score" className="text-sm text-muted-foreground">{t('quiz.passScore')}</label>
                <Input
                  id="new-quiz-pass-score"
                  type="number"
                  value={newQuiz.pass_score}
                  onChange={(e) => setNewQuiz((p) => ({ ...p, pass_score: parseInt(e.target.value) || 80 }))}
                />
              </div>
              <div>
                <label htmlFor="new-quiz-time-limit" className="text-sm text-muted-foreground">{t('quiz.timeLimit')} ({t('authenticatedUi.quizUi.minutesShort')})</label>
                <Input
                  id="new-quiz-time-limit"
                  type="number"
                  placeholder="∞"
                  value={newQuiz.time_limit}
                  onChange={(e) => setNewQuiz((p) => ({ ...p, time_limit: e.target.value }))}
                />
              </div>
              <div>
                <label htmlFor="new-quiz-attempt-limit" className="text-sm text-muted-foreground">{t('authenticatedUi.quizUi.attemptLimit')}</label>
                <Input
                  id="new-quiz-attempt-limit"
                  type="number"
                  value={newQuiz.attempt_limit}
                  onChange={(e) => setNewQuiz((p) => ({ ...p, attempt_limit: parseInt(e.target.value) || 3 }))}
                />
              </div>
            </div>
            <div className="flex gap-2">
              <Button
                onClick={handleCreateQuiz}
                disabled={!newQuiz.lesson_id || !newQuiz.title.trim()}
              >
                {t('common.create')}
              </Button>
              <Button variant="outline" onClick={() => setShowCreateQuiz(false)}>{t('common.cancel')}</Button>
            </div>

            {/* AI assistant — generate a draft quiz from the lesson content.
                The methodologist reviews the draft in a preview modal before
                saving. Backend POST /v1/quizzes/generate returns ~10s on Qwen
                self-hosted, with DeepSeek fallback if Qwen is down. We do NOT
                auto-save — the AI might write nonsense questions about
                content that wasn't in the lesson.
                Gated on 2026-06-27: only show this section once a lesson is
                picked. Before that, the AI has no source material to work
                from, so the section was just noise that confused the
                methodologist about what the button does. */}
            {newQuiz.lesson_id ? (
              <div className="mt-3 pt-3 border-t border-border/50">
                <div className="flex items-center gap-2 mb-2">
                  <Lightbulb size={14} className="text-amber-500" />
                  <span className="text-sm font-medium">{t('authenticatedUi.quizUi.generateDraft')}</span>
                </div>
                <div className="grid grid-cols-2 gap-2 mb-2">
                  <div>
                    <label htmlFor="ai-quiz-difficulty" className="text-xs text-muted-foreground">{t('authenticatedUi.quizUi.difficulty')}</label>
                    <select
                      id="ai-quiz-difficulty"
                      className="w-full rounded-md border border-input bg-background px-3 py-1.5 text-sm"
                      value={aiDifficulty}
                      onChange={(e) => setAiDifficulty(e.target.value as 'easy' | 'medium' | 'hard')}
                      disabled={aiGenerating}
                    >
                      <option value="easy">{t('authenticatedUi.quizUi.easy')}</option>
                      <option value="medium">{t('authenticatedUi.quizUi.medium')}</option>
                      <option value="hard">{t('authenticatedUi.quizUi.hard')}</option>
                    </select>
                  </div>
                  <div>
                    <label htmlFor="ai-quiz-preferences" className="text-xs text-muted-foreground">{t('authenticatedUi.quizUi.preferences')}</label>
                    <Input
                      id="ai-quiz-preferences"
                      placeholder={t('authenticatedUi.quizUi.guidancePlaceholder')}
                      value={aiGuidance}
                      onChange={(e) => setAiGuidance(e.target.value)}
                      disabled={aiGenerating}
                    />
                  </div>
                </div>
                <Button
                  variant="secondary"
                  onClick={handleGenerateWithAI}
                  disabled={!newQuiz.lesson_id || aiGenerating}
                  className="w-full"
                >
                  {!aiGenerating && <Plus size={16} strokeWidth={1.5} aria-hidden="true" className="mr-1.5" />}
                  {aiGenerating ? t('authenticatedUi.quizUi.generating') : t('authenticatedUi.quizUi.generate')}
                </Button>
                {aiDraft && (
                  <p className="text-xs text-muted-foreground mt-2">
                    {t('authenticatedUi.quizUi.draftReady')} ({tp('common.counts.question', aiDraft.questions.length)}
                    {aiDraft.latency_ms ? `, ${t('authenticatedUi.quizUi.secondsShort', { seconds: (aiDraft.latency_ms / 1000).toFixed(1) })}` : ''}).
                    {t('authenticatedUi.quizUi.draftHint')}
                  </p>
                )}
              </div>
            ) : (
              <div className="mt-3 pt-3 border-t border-border/50 rounded-lg bg-muted/40 px-3 py-2.5">
                <div className="flex items-start gap-2">
                  <Lightbulb size={14} className="text-muted-foreground mt-0.5 shrink-0" />
                  <p className="text-xs text-muted-foreground">
                    <span className="font-medium text-foreground">{t('authenticatedUi.quizUi.draftLabel')}</span>{' '}
                    {t('authenticatedUi.quizUi.draftInstruction')}
                  </p>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* AI draft preview. Rendered as a full-width section (not a modal)
          so the methodologist can scroll through all questions at once
          and edit fields inline. We deliberately keep this as a Card,
          not a Modal — the questions are too long for a typical modal
          viewport. */}
      {aiDraft && (
        <Card className="border-amber-300 dark:border-amber-700">
          <CardContent className="p-4 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Lightbulb size={16} className="text-amber-500" />
                <h3 className="font-semibold">
                  {t('authenticatedUi.quizUi.reviewBeforeSave')}
                </h3>
              </div>
              <button
                type="button"
                className="text-sm text-muted-foreground hover:underline"
                onClick={() => setAiDraft(null)}
              >
                {t('authenticatedUi.quizUi.reject')}
              </button>
            </div>
            <p className="text-xs text-muted-foreground">
              {tp('common.counts.question', aiDraft.questions.length)}
              {aiDraft.latency_ms ? `, ${t('authenticatedUi.quizUi.generatedIn', { seconds: (aiDraft.latency_ms / 1000).toFixed(1) })}` : ''}.
              {' '}{t('authenticatedUi.quizUi.reviewWarning')}
            </p>
            <div className="space-y-3 max-h-[60vh] overflow-y-auto pr-1">
              {aiDraft.questions.map((q, qi) => (
                <div
                  key={qi}
                  className="border border-border/60 rounded-md p-3 space-y-2"
                >
                  <div className="flex items-start gap-2">
                    <Badge variant="outline">{qi + 1}</Badge>
                    <textarea
                      className="flex-1 rounded-md border border-input bg-background px-2 py-1 text-sm"
                      value={q.text}
                      onChange={(e) => {
                        const v = e.target.value;
                        setAiDraft((d) =>
                          d
                            ? {
                                ...d,
                                questions: d.questions.map((qq, i) =>
                                  i === qi ? { ...qq, text: v } : qq
                                ),
                              }
                            : d
                        );
                      }}
                      rows={2}
                    />
                  </div>
                  <div className="pl-7 space-y-1">
                    {q.choices.map((ch, ci) => (
                      <label
                        key={ci}
                        className="flex items-start gap-2 text-sm cursor-pointer"
                      >
                        <input
                          type="radio"
                          name={`ai-q-${qi}`}
                          checked={ch.is_correct}
                          onChange={() => {
                            setAiDraft((d) =>
                              d
                                ? {
                                    ...d,
                                    questions: d.questions.map((qq, i) =>
                                      i === qi
                                        ? {
                                            ...qq,
                                            choices: qq.choices.map((cc, j) => ({
                                              ...cc,
                                              is_correct: j === ci,
                                            })),
                                          }
                                        : qq
                                    ),
                                  }
                                : d
                            );
                          }}
                          className="mt-1"
                        />
                        <input
                          type="text"
                          className="flex-1 rounded border border-input bg-background px-2 py-1 text-sm"
                          value={ch.text}
                          onChange={(e) => {
                            const v = e.target.value;
                            setAiDraft((d) =>
                              d
                                ? {
                                    ...d,
                                    questions: d.questions.map((qq, i) =>
                                      i === qi
                                        ? {
                                            ...qq,
                                            choices: qq.choices.map((cc, j) =>
                                              j === ci ? { ...cc, text: v } : cc
                                            ),
                                          }
                                        : qq
                                    ),
                                  }
                                : d
                            );
                          }}
                        />
                      </label>
                    ))}
                  </div>
                  {q.explanation && (
                    <div className="pl-7 text-xs text-muted-foreground">
                      {q.explanation}
                    </div>
                  )}
                  <button
                    type="button"
                    className="text-xs text-destructive hover:underline pl-7"
                    onClick={() => {
                      setAiDraft((d) =>
                        d
                          ? {
                              ...d,
                              questions: d.questions.filter((_, i) => i !== qi),
                            }
                          : d
                      );
                    }}
                  >
                          {t('common.delete')} {t('quiz.question').toLowerCase()}
                  </button>
                </div>
              ))}
            </div>
            <div className="flex gap-2 pt-2 border-t border-border/50">
              <Button onClick={handleSaveAiDraft} disabled={aiGenerating}>
                {aiGenerating ? t('common.saving') : t('common.save')}
              </Button>
              <Button variant="outline" onClick={() => setAiDraft(null)}>
                {t('authenticatedUi.quizUi.reject')}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      <div data-quiz-workspace className="grid min-w-0 items-start gap-5 lg:grid-cols-[minmax(260px,0.45fr)_minmax(0,1fr)] xl:grid-cols-[320px_minmax(0,1fr)]">
        {/* Quiz list — grouped by Course → Module → Lesson.
            Data source is `grouped` (the response from GET /v1/quizzes/grouped).
            Each course row shows its quiz count; lessons without a quiz are
            skipped so we don't render empty rows. Orphans surface as their
            own bucket (real orphans: lesson deleted or FK nulled). */}
        <WorkspacePanel padded={false} className="overflow-hidden lg:sticky lg:top-4">
            <div className="flex items-center justify-between border-b border-border/70 px-4 py-3">
              <h3 className="text-sm font-semibold text-muted-foreground">{t('authenticatedUi.quizUi.tests')}</h3>
              <Badge variant="secondary" className="bg-muted text-foreground">{!grouped && (loading || loadError) ? '—' : visibleQuizCount}</Badge>
            </div>
            {loading ? (
              <p className="px-4 py-5 text-sm text-muted-foreground">{t('authenticatedUi.quizUi.loading')}</p>
            ) : loadError ? (
              <div role="alert" className="space-y-3 p-4 text-sm"><p>{copy.loadFailed}</p><Button variant="outline" size="sm" onClick={() => void fetchGrouped()}>{copy.retry}</Button></div>
            ) : grouped && visibleQuizCount === 0 ? (
              <p className="px-4 py-5 text-sm leading-6 text-muted-foreground">
                {t('authenticatedUi.quizUi.empty')}
              </p>
            ) : (
              <div className="max-h-[65dvh] space-y-2 overflow-y-auto p-3 lg:max-h-[calc(100dvh-7rem)]">
                {visibleCourses.map((course) => {
                  const isOpen = openCourses[course.id] ?? (requestedCourseId === course.id);
                  const moduleRows = course.modules
                    .map((m) => ({
                      module: m,
                      lessons: m.lessons.filter((l) => l.quiz),
                    }))
                    .filter((mb) => mb.lessons.length > 0);
                  const quizCount = moduleRows.reduce((acc, mb) => acc + mb.lessons.length, 0);
                  if (quizCount === 0) return null;
                  return (
                    <div key={course.id} className="rounded-md border border-border/60 bg-background">
                      <button
                        type="button"
                        aria-expanded={isOpen}
                        aria-controls={`quiz-course-${course.id}`}
                        className="flex w-full items-center gap-2 rounded-md px-3 py-2 text-left text-sm font-medium text-foreground hover:bg-muted/60 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                        onClick={() => setOpenCourses((p) => ({ ...p, [course.id]: !isOpen }))}
                      >
                        {isOpen ? <ChevronDown size={15} className="text-muted-foreground" /> : <ChevronRight size={15} className="text-muted-foreground" />}
                        <span className="min-w-0 flex-1 truncate">{course.title}</span>
                        <Badge variant="outline" className="border-border bg-card text-muted-foreground">{quizCount}</Badge>
                      </button>
                      {isOpen && (
                        <div id={`quiz-course-${course.id}`} className="space-y-2 px-3 pb-3">
                          {moduleRows.map(({ module, lessons }) => (
                            <div key={module.id}>
                              <div className="px-1 py-1.5 text-xs font-semibold leading-4 text-muted-foreground">
                                {module.title}
                              </div>
                              {lessons.map((l) => {
                                const quiz = l.quiz!;
                                return (
                                  <button
                                    type="button"
                                    key={quiz.id}
                                    aria-pressed={selectedQuiz?.id === quiz.id}
                                    className={`w-full rounded-md px-3 py-2 text-left text-sm transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
                                      selectedQuiz?.id === quiz.id ? 'bg-primary/10 text-primary' : 'text-foreground hover:bg-muted/70'
                                    }`}
                                    onClick={() => setSelectedQuiz(quiz)}
                                  >
                                    <div className="flex items-center gap-2">
                                      <Circle size={9} className="shrink-0 text-muted-foreground" />
                                      <span className="min-w-0 flex-1 truncate">{l.title}</span>
                                      {scopedCourse && quiz.review_status === 'needs_review' && <Badge variant="outline" className="whitespace-normal">{t('authenticatedUi.editor.needsReview')}</Badge>}
                                      <Badge variant="secondary" className="ml-2 bg-primary/10 text-primary">{quiz.questions.length}</Badge>
                                    </div>
                                  </button>
                                );
                              })}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })}
                {visibleOrphans.length > 0 && (
                  <div className="mt-2 rounded-md border border-dashed border-border/70 bg-background">
                    <div className="px-3 py-2 text-xs font-semibold text-muted-foreground">
                      {t('authenticatedUi.quizUi.noLesson')}
                    </div>
                    {visibleOrphans.map(({ quiz }) => (
                      <button
                        type="button"
                        key={quiz.id}
                        aria-pressed={selectedQuiz?.id === quiz.id}
                        className={`w-full rounded-md px-3 py-2 text-left text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
                          selectedQuiz?.id === quiz.id ? 'bg-primary/10 text-primary' : 'hover:bg-muted/70'
                        }`}
                        onClick={() => setSelectedQuiz(quiz)}
                      >
                        <div className="flex items-center gap-2">
                          <Circle size={10} className="shrink-0" />
                          <span className="min-w-0 flex-1 truncate">{quiz.title}</span>
                          <Badge variant="secondary" className="ml-2 bg-primary/10 text-primary">{quiz.questions.length}</Badge>
                        </div>
                      </button>
                    ))}
                  </div>
                )}
              </div>
            )}
        </WorkspacePanel>

        {/* Selected Quiz */}
        {selectedQuiz ? (
          <div className="min-w-0 space-y-5">
            {selectedContext && <WorkspaceToolbar className="items-center"><nav aria-label={copy.context} className="min-w-0 text-sm">
              <p className="break-words text-muted-foreground">{selectedContext.course.title} · {selectedContext.module.title} · {selectedContext.lesson.title}</p>
              <div className="flex flex-wrap gap-4 font-medium text-primary">
                <Link className="inline-flex min-h-10 items-center" href={`/courses/${encodeURIComponent(selectedContext.course.id)}?lessonId=${encodeURIComponent(selectedContext.lesson.id)}`}>{copy.openLesson}</Link>
                <Link className="inline-flex min-h-10 items-center" href={`/courses/${encodeURIComponent(selectedContext.course.id)}/edit?lessonId=${encodeURIComponent(selectedContext.lesson.id)}`}>{copy.editLesson}</Link>
              </div>
            </nav></WorkspaceToolbar>}
            <WorkspacePanel>
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div className="min-w-0">
                    <h2 className="break-words text-lg font-semibold leading-7 text-foreground sm:text-xl">{selectedQuiz.title}</h2>
                    <div className="mt-2 text-sm text-muted-foreground">
                      {tp('common.counts.question', selectedQuiz.questions.length)} ·{' '}
                      {tp(
                        'common.counts.point',
                        selectedQuiz.questions.reduce((a, q) => a + q.points, 0)
                      )}
                    </div>
                    {selectedQuiz.review_status === 'needs_review' && (
                      <div className="mt-3 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-950">
                        {t('authenticatedUi.quizUi.aiWarning')}
                      </div>
                    )}
                    {selectedQuiz.review_status === 'approved' && <Badge variant="outline" className="mt-3">{copy.approved}</Badge>}
                    <p className="mt-2 max-w-2xl text-xs leading-5 text-muted-foreground">{copy.questionHint}</p>
                  </div>
                  {selectedQuiz.review_status === 'needs_review' && (
                    <Button size="sm" onClick={handleApproveQuiz}>
                      {t('authenticatedUi.quizUi.approveAfterReview')}
                    </Button>
                  )}
                </div>
            </WorkspacePanel>
            <WorkspacePanel>
                <section aria-labelledby="quiz-settings-heading">
                  <div className="mb-3 flex min-h-9 flex-wrap items-center justify-between gap-3">
                    <h4 id="quiz-settings-heading" className="text-sm font-semibold text-foreground">
                      {t('authenticatedUi.quizUi.settings')}
                    </h4>
                    {!editingSettings && (
                      <div className="flex flex-wrap gap-2">
                        {hasCapability(actor?.role, 'configure_proctoring_recording') && (
                          <Link
                            className={buttonVariants({ size: 'sm', variant: 'outline', className: 'h-9' })}
                            href={`/proctoring/settings/${encodeURIComponent(selectedQuiz.id)}`}
                          >
                            {t('proctoringReview.recordingSettings')}
                          </Link>
                        )}
                        <Button size="sm" className="h-9" onClick={() => startEditSettings(selectedQuiz)}>
                          <Pencil className="mr-1.5 h-4 w-4" />
                          {t('authenticatedUi.quizUi.editSettings')}
                        </Button>
                      </div>
                    )}
                  </div>
                  <div className="grid grid-cols-1 gap-3 text-sm md:grid-cols-3">
                  {editingSettings ? (
                    <>
                      <label className="flex flex-col gap-1">
                        <span className="text-muted-foreground">{t('quiz.passScore')}, %</span>
                        <Input
                          type="number"
                          min={1}
                          max={100}
                          value={settingsDraft.pass_score}
                          onChange={(e) =>
                            setSettingsDraft((s) => ({
                              ...s,
                              pass_score: Math.max(1, Math.min(100, parseInt(e.target.value, 10) || 80)),
                            }))
                          }
                        />
                      </label>
                      <label className="flex flex-col gap-1">
                        <span className="text-muted-foreground">{t('authenticatedUi.quizUi.timeLimitHint')}</span>
                        <Input
                          type="number"
                          min={1}
                          value={settingsDraft.time_limit}
                          onChange={(e) =>
                            setSettingsDraft((s) => ({ ...s, time_limit: e.target.value }))
                          }
                          placeholder="∞"
                        />
                      </label>
                      <label className="flex flex-col gap-1">
                        <span className="text-muted-foreground">{t('authenticatedUi.quizUi.attempts')}</span>
                        <Input
                          type="number"
                          min={1}
                          max={99}
                          value={settingsDraft.attempt_limit}
                          onChange={(e) =>
                            setSettingsDraft((s) => ({
                              ...s,
                              attempt_limit: Math.max(1, parseInt(e.target.value, 10) || 1),
                            }))
                          }
                        />
                      </label>
                      <label className="flex min-h-10 items-center gap-2 md:col-span-3">
                        <input type="checkbox" checked={settingsDraft.variant_enabled}
                          onChange={(event) => setSettingsDraft((draft) => ({ ...draft, variant_enabled: event.target.checked, question_count: draft.question_count || selectedQuiz.questions.length }))} />
                        {lang === 'kk' ? 'Әрекетке нұсқа таңдау' : lang === 'en' ? 'Select a variant per attempt' : 'Выбирать вариант для попытки'}
                      </label>
                      {settingsDraft.variant_enabled && <>
                        <label className="flex flex-col gap-1">
                          <span className="text-muted-foreground">{lang === 'kk' ? 'Нұсқадағы сұрақтар' : lang === 'en' ? 'Questions per variant' : 'Вопросов в варианте'}</span>
                          <Input type="number" min={1} max={selectedQuiz.questions.length} value={settingsDraft.question_count}
                            onChange={(event) => setSettingsDraft((draft) => ({ ...draft, question_count: Math.max(1, Math.min(selectedQuiz.questions.length, parseInt(event.target.value, 10) || 1)) }))} />
                        </label>
                        <div className="space-y-1 md:col-span-2">
                          <span className="text-muted-foreground">{lang === 'kk' ? 'Топтар бойынша квота' : lang === 'en' ? 'Quota by group' : 'Квота по группам'}</span>
                          {[...new Set(selectedQuiz.questions.map((question) => question.pool_group?.trim()).filter(Boolean))].map((group) => <label key={group} className="flex items-center gap-2 text-sm"><span>{group}</span><Input aria-label={`${lang === 'en' ? 'Quota by group' : 'Квота по группам'}: ${group}`} type="number" min={0} value={settingsDraft.topic_quotas[group!] ?? 0} onChange={(event) => setSettingsDraft((draft) => ({ ...draft, topic_quotas: { ...draft.topic_quotas, [group!]: Number(event.target.value) } }))} /></label>)}
                        </div>
                        <fieldset className="space-y-2 md:col-span-3">
                          <legend className="text-sm text-muted-foreground">{lang === 'kk' ? 'Нұсқаға міндетті түрде қосу' : lang === 'en' ? 'Always include in a variant' : 'Обязательно включать в вариант'}</legend>
                          {selectedQuiz.questions.map((question, index) => <label key={question.id} className="flex items-center gap-2 text-sm"><input type="checkbox" checked={settingsDraft.mandatory_question_ids.includes(question.id)} onChange={(event) => setSettingsDraft((draft) => ({ ...draft, mandatory_question_ids: event.target.checked ? [...draft.mandatory_question_ids, question.id] : draft.mandatory_question_ids.filter((id) => id !== question.id) }))} />{index + 1}. {question.text}</label>)}
                        </fieldset>
                      </>}
                      <div className="flex justify-end gap-2 md:col-span-3">
                        <Button variant="outline" size="sm" onClick={() => setEditingSettings(false)} disabled={savingSettings}>
                          {t('common.cancel')}
                        </Button>
                        <Button size="sm" onClick={handleSaveQuizSettings} disabled={savingSettings}>
                          {savingSettings ? t('common.saving') : t('common.save')}
                        </Button>
                      </div>
                    </>
                  ) : (
                    <>
                      <div className="rounded-md border border-border/70 bg-muted/30 px-4 py-3">
                        <div className="text-sm text-muted-foreground">{t('quiz.passScore')}</div>
                        <div className="mt-1 text-lg font-semibold tabular-nums">{selectedQuiz.pass_score}%</div>
                      </div>
                      <div className="rounded-md border border-border/70 bg-muted/30 px-4 py-3">
                        <div className="text-sm text-muted-foreground">{t('quiz.timeLimit')}</div>
                        <div className="mt-1 text-lg font-semibold tabular-nums">{selectedQuiz.time_limit ? `${selectedQuiz.time_limit} ${t('authenticatedUi.quizUi.minutesShort')}` : '∞'}</div>
                      </div>
                      <div className="rounded-md border border-border/70 bg-muted/30 px-4 py-3">
                        <div className="text-sm text-muted-foreground">{t('authenticatedUi.quizUi.attempts')}</div>
                        <div className="mt-1 text-lg font-semibold tabular-nums">{selectedQuiz.attempt_limit}</div>
                      </div>
                    </>
                  )}
                  </div>
                </section>
                <section
                  className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-border/70 pt-4"
                  aria-labelledby="quiz-danger-heading"
                >
                  <div>
                    <h4 id="quiz-danger-heading" className="text-sm font-medium text-foreground">{t('authenticatedUi.quizUi.deleteTitle')}</h4>
                    <p className="mt-1 text-xs text-muted-foreground">{t('authenticatedUi.quizUi.deleteDescription')}</p>
                  </div>
                  <Button
                    variant="outline"
                    size="sm"
                    className="h-9 border-destructive/40 text-destructive hover:bg-destructive/10 hover:text-destructive"
                    aria-label={t('authenticatedUi.quizUi.deleteTest')}
                    onClick={() => handleDeleteQuiz(selectedQuiz.id)}
                  >
                    <Trash2 className="mr-1.5 h-4 w-4" />
                    {t('authenticatedUi.quizUi.deleteTest')}
                  </Button>
                </section>
            </WorkspacePanel>

            {/* Questions */}
            <WorkspacePanel title={t('authenticatedUi.quizUi.questions')} padded={false} bodyClassName="space-y-3 p-4 sm:p-5" actions={
                <Button size="sm" className="h-9" onClick={openCreateQuestionEditor} disabled={draftRecoveryUnavailable || questionConflict}>
                  <Plus className="mr-1.5 h-4 w-4" />
                  {t('common.create')} {t('authenticatedUi.quizUi.question')}
                </Button>
            }>

              {selectedQuiz.questions.length === 0 && <p className="rounded-lg border border-dashed border-border p-5 text-sm text-muted-foreground">{copy.noQuestions}</p>}
              {selectedQuiz.questions.length > 0 && <nav aria-label={copy.questionNavigation} className="flex flex-wrap gap-2">
                {selectedQuiz.questions.map((question, index) => <a key={question.id} href={`#question-${question.id}`} className="inline-flex min-h-10 items-center rounded-md border border-border px-3 text-sm text-primary" aria-label={`${copy.question} ${index + 1}: ${question.text}`}>{index + 1}</a>)}
              </nav>}

              {selectedQuiz.questions.map((q, i) => (
                <article key={q.id} id={`question-${q.id}`} tabIndex={-1} aria-label={`${copy.question} ${i + 1}`} className="scroll-mt-4 rounded-lg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring">
                <Card className="rounded-xl border-border/70 bg-muted/10 shadow-none">
                  <CardContent className="p-0">
                    <div className="grid grid-cols-[36px_minmax(0,1fr)] gap-3 px-4 py-4 lg:grid-cols-[44px_minmax(0,1fr)_auto] lg:gap-4">
                      <div className="flex h-7 w-7 items-center justify-center rounded-full border border-border bg-muted text-sm font-medium tabular-nums text-muted-foreground">
                        {i + 1}
                      </div>
                      <div className="min-w-0">
                        <div className="mb-3 flex flex-wrap items-start gap-2">
                          <span className="min-w-0 flex-1 text-base font-medium leading-6 text-foreground">{q.text}</span>
                          <Badge variant="secondary" className="bg-primary/10 text-primary">
                            {tp('common.counts.point', q.points)}
                          </Badge>
                          <Badge variant="outline" className="border-border bg-card text-muted-foreground">{q.type === MATCHING_PAIRS ? matchingCopy(lang).type : q.type === 'ordering' ? orderCopy.type : questionTypeLabel(q.type) ? t(questionTypeLabel(q.type)!) : q.type}</Badge>
                        </div>
                        <div className="space-y-2">
                          {q.type === MATCHING_PAIRS ? q.choices.filter((_, index) => index % 2 === 0).map((choice, index) => (
                            <div key={choice.id} className="grid grid-cols-2 gap-3 text-sm">
                              <span className="min-w-0 break-words">{choice.text}</span>
                              <span className="min-w-0 break-words">{q.choices[index * 2 + 1]?.text}</span>
                            </div>
                          )) : q.choices.map((c) => (
                            <div key={c.id} className={`flex items-start gap-2 text-sm leading-5 ${c.is_correct ? 'font-medium text-success' : 'text-muted-foreground'}`}>
                              {c.is_correct ? <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" /> : <Circle className="mt-0.5 h-4 w-4 shrink-0" />}
                              <span className="min-w-0 break-words">{c.text}</span>
                            </div>
                          ))}
                        </div>
                        {q.explanation && (
                          <div className="mt-3 flex items-start gap-2 rounded-md bg-primary/5 px-3 py-2 text-sm leading-5 text-primary">
                            <Lightbulb className="mt-0.5 h-4 w-4 shrink-0" />
                            <span>{q.explanation}</span>
                          </div>
                        )}
                      </div>
                      <div className="col-start-2 flex flex-wrap justify-end gap-2 lg:col-start-auto lg:flex-col">
                        <Button
                          variant="outline"
                          size="sm"
                          className="h-9"
                          disabled={draftRecoveryUnavailable || questionConflict}
                          onClick={() => openEditQuestionEditor(q)}
                        >
                          <Pencil className="mr-1.5 h-4 w-4" />
                          {t('common.edit')}
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-9 text-destructive hover:bg-destructive/10 hover:text-destructive"
                          onClick={() => handleDeleteQuestion(q.id)}
                        >
                          <Trash2 className="mr-1.5 h-4 w-4" />
                          {t('common.delete')}
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
                </article>
              ))}
            </WorkspacePanel>

          </div>
        ) : (
          <Card className="border-border/70 shadow-none">
            <CardContent className="p-10 text-center text-muted-foreground">
              {t('authenticatedUi.quizUi.loadOrCreate')}
            </CardContent>
          </Card>
        )}
      </div>

      <Modal
        open={questionEditorMode !== null}
        onClose={closeQuestionEditor}
        title={questionEditorMode === 'edit' ? t('authenticatedUi.quizUi.editQuestion') : t('authenticatedUi.quizUi.newQuestion')}
        description={t('authenticatedUi.quizUi.questionDescription')}
        dismissable={false}
        className="max-h-[calc(100dvh-1.5rem)] w-[calc(100%-1.5rem)] max-w-4xl overscroll-contain overflow-y-auto p-5 sm:p-6"
      >
        <div className="space-y-5">
          <div className="space-y-2 rounded-md border border-border bg-muted/30 p-3">
            <p className="break-words text-sm text-muted-foreground">{selectedContext ? `${selectedContext.course.title} · ${selectedContext.module.title} · ${selectedContext.lesson.title}` : t('authenticatedUi.quizUi.noLesson')} · {selectedQuiz?.title}</p>
            <p role="status" className={`text-sm font-medium ${isQuestionEditorDirty ? 'text-amber-700' : 'text-muted-foreground'}`}>
              {savingQuestion ? t('common.saving') : questionEditorMode === 'create' ? copy.questionNew : isQuestionEditorDirty ? copy.questionDirty : copy.questionSaved}
            </p>
            <p className="text-xs leading-5 text-muted-foreground">{copy.questionHint}</p>
            <p className="text-xs leading-5 text-muted-foreground">{draftRestored ? copy.draftRestored : copy.draftNavigationHint}</p>
          </div>
          {questionConflict && <p role="alert" className="rounded-md border border-amber-300 p-3 text-sm">{copy.draftConflict}</p>}
          <fieldset disabled={savingQuestion || questionConflict} className="min-w-0 space-y-5 border-0 p-0" aria-label={t('authenticatedUi.quizUi.editQuestion')}>
          <label className="block space-y-2">
            <span className="text-sm font-medium text-foreground">{t('authenticatedUi.quizUi.questionText')}</span>
            <textarea
              value={newQuestion.text}
              onChange={(event) =>
                setNewQuestion((current) => ({ ...current, text: event.target.value }))
              }
              name="question-text"
              autoComplete="off"
              className="min-h-28 w-full resize-y rounded-md border border-input bg-background px-4 py-3 text-base leading-6 text-foreground outline-none transition-colors placeholder:text-muted-foreground focus:border-primary focus:ring-2 focus:ring-primary/20"
              placeholder={t('authenticatedUi.quizUi.questionPlaceholder')}
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block space-y-2">
              <span className="text-sm font-medium text-foreground">{t('authenticatedUi.quizUi.questionType')}</span>
              <select
                value={newQuestion.type}
                name="question-type"
                onChange={(event) => {
                  const type = event.target.value;
                  setNewQuestion((current) => ({ ...current, type }));
                  if (type === MATCHING_PAIRS) {
                    setNewChoices((current) => [...current, ...Array.from({
                      length: Math.max(4 - current.length, current.length % 2),
                    }, () => ({ text: '', is_correct: false }))]);
                  }
                }}
                className="h-10 w-full rounded-md border border-input bg-background px-3 text-sm text-foreground outline-none focus:border-primary focus:ring-2 focus:ring-primary/20"
              >
                <option value="MCQ">{t('authenticatedUi.quizUi.singleOption')}</option>
                <option value="multiple_choice">{t('authenticatedUi.quizUi.multipleOptions')}</option>
                <option value="true_false">{t('authenticatedUi.quizUi.trueFalse')}</option>
                <option value="ordering">{orderCopy.type}</option>
                <option value={MATCHING_PAIRS}>{matchingCopy(lang).type}</option>
                {newQuestion.type === 'matching' && (
                  <option value="matching" disabled>
                    {t('authenticatedUi.quizUi.matchingUnavailable')}
                  </option>
                )}
              </select>
            </label>
            <label className="block space-y-2">
              <span className="text-sm font-medium text-foreground">{t('authenticatedUi.quizUi.points')}</span>
              <Input
                type="number"
                name="question-points"
                autoComplete="off"
                min={1}
                max={100}
                value={newQuestion.points}
                onChange={(event) =>
                  setNewQuestion((current) => ({
                    ...current,
                    points: Math.max(1, parseInt(event.target.value, 10) || 1),
                  }))
                }
              />
            </label>
            <label className="block space-y-2">
              <span className="text-sm font-medium text-foreground">{lang === 'kk' ? 'Сұрақтар тобы' : lang === 'en' ? 'Question pool group' : 'Группа пула вопросов'}</span>
              <Input name="question-pool-group" autoComplete="off" value={newQuestion.pool_group}
                onChange={(event) => setNewQuestion((current) => ({ ...current, pool_group: event.target.value }))} />
            </label>
          </div>

          <label className="block space-y-2">
            <span className="text-sm font-medium text-foreground">
              {t('authenticatedUi.quizUi.explanation')}
            </span>
            <textarea
              value={newQuestion.explanation}
              onChange={(event) =>
                setNewQuestion((current) => ({ ...current, explanation: event.target.value }))
              }
              name="question-explanation"
              autoComplete="off"
              className="min-h-24 w-full resize-y rounded-md border border-input bg-background px-4 py-3 text-sm leading-6 text-foreground outline-none transition-colors placeholder:text-muted-foreground focus:border-primary focus:ring-2 focus:ring-primary/20"
              placeholder={t('authenticatedUi.quizUi.explanationPlaceholder')}
            />
          </label>

          {newQuestion.type === MATCHING_PAIRS ? <MatchingPairEditor choices={newChoices} language={lang}
            onEdit={(index, text) => setNewChoices((current) => current.map((item, i) => i === index ? { ...item, text } : item))}
            onAdd={() => setNewChoices((current) => [...current, { text: '', is_correct: false }, { text: '', is_correct: false }])}
            onRemove={(index) => setNewChoices((current) => current.filter((_, i) => i !== index && i !== index + 1))}
          /> : <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h3 className="text-sm font-semibold text-foreground">{t('authenticatedUi.quizUi.answerChoices')}</h3>
                <p className="mt-1 text-sm text-muted-foreground">
                  {newQuestion.type === 'ordering' ? orderCopy.format : newQuestion.type === 'multiple_choice'
                    ? t('authenticatedUi.quizUi.selectAll')
                    : t('authenticatedUi.quizUi.selectOne')}
                </p>
              </div>
              <Button
                type="button"
                variant="outline"
                size="sm"
                className="h-9"
                onClick={() =>
                  setNewChoices((current) => [
                    ...current,
                    { text: '', is_correct: false },
                  ])
                }
              >
                <Plus className="mr-1.5 h-4 w-4" />
                {t('authenticatedUi.quizUi.addChoice')}
              </Button>
            </div>
            <div className="space-y-3">
              {newChoices.map((choice, index) => (
                <div
                  key={index}
                  className="grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 rounded-md border border-border/70 bg-muted/20 p-3"
                >
                  {newQuestion.type === 'ordering' ? <span>{index + 1}.</span> : <input
                    type={newQuestion.type === 'multiple_choice' ? 'checkbox' : 'radio'}
                    id={`correct-choice-${index}`}
                    name="correct-choice"
                    aria-label={t('authenticatedUi.quizUi.markChoice', { index: index + 1 })}
                    checked={choice.is_correct}
                    onChange={() =>
                      setNewChoices((current) =>
                        current.map((item, itemIndex) => ({
                          ...item,
                          is_correct:
                            newQuestion.type === 'multiple_choice'
                              ? itemIndex === index
                                ? !item.is_correct
                                : item.is_correct
                              : itemIndex === index,
                        }))
                      )
                    }
                    className="h-4 w-4 accent-primary"
                  />}
                  <label htmlFor={`choice-text-${index}`} className="sr-only">
                    {t('authenticatedUi.quizUi.choicePlaceholder', { index: index + 1 })}
                  </label>
                  <Input
                    id={`choice-text-${index}`}
                    name={`choice-${index + 1}`}
                    autoComplete="off"
                    placeholder={t('authenticatedUi.quizUi.choicePlaceholder', { index: index + 1 })}
                    value={choice.text}
                    onChange={(event) =>
                      setNewChoices((current) =>
                        current.map((item, itemIndex) =>
                          itemIndex === index ? { ...item, text: event.target.value } : item
                        )
                      )
                    }
                  />
                  {newQuestion.type === 'ordering' && (
                    <div className="col-span-3 flex justify-end">
                      <OrderingButtons index={index} count={newChoices.length} label={choice.text || `${orderCopy.step} ${index + 1}`}
                        lang={lang} onMove={(offset) => setNewChoices((current) => moveOrderingStep(current, index, offset))} />
                    </div>
                  )}
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    className={`h-9 w-9 p-0 text-muted-foreground hover:text-destructive ${newQuestion.type === 'ordering' ? 'col-start-3 row-start-1' : ''}`}
                    aria-label={t('authenticatedUi.quizUi.removeChoice', { index: index + 1 })}
                    disabled={newChoices.length <= 2}
                    onClick={() =>
                      setNewChoices((current) => {
                        const next = current.filter((_, itemIndex) => itemIndex !== index);
                        if (!next.some((item) => item.is_correct) && next.length > 0) {
                          next[0] = { ...next[0], is_correct: true };
                        }
                        return next;
                      })
                    }
                  >
                    <X className="h-4 w-4" />
                  </Button>
                </div>
              ))}
            </div>
          </div>}

          {questionEditorMode === 'edit' && selectedQuiz && editingQuestionId &&
          newQuestion.type === 'MCQ' && newChoices.length >= 2 &&
          newChoices.every((choice) => /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(choice.id ?? '')) &&
          new Set(newChoices.map((choice) => choice.id)).size === newChoices.length &&
          newChoices.filter((choice) => choice.is_correct).length === 1 ? (
            <QuestionAssistantPreview
              key={editingQuestionId}
              quizId={selectedQuiz.id}
              questionId={editingQuestionId}
              isDirty={isQuestionEditorDirty || questionConflict}
              disabledReason={t('authenticatedUi.quizUi.assistantDisabled')}
            />
          ) : questionEditorMode === 'edit' && selectedQuiz && editingQuestionId ? (
            <p className="rounded-lg border border-border bg-muted/40 px-3 py-2 text-sm text-muted-foreground">
              {t('authenticatedUi.quizUi.assistantAvailable')}
            </p>
          ) : null}
          </fieldset>

          {discardQuestionPrompt && <div role="alert" className="space-y-3 rounded-md border border-amber-300 p-3">
            <p className="text-sm font-medium">{copy.discardTitle}</p>
            <div className="flex flex-wrap gap-2">
              <Button variant="outline" onClick={() => setDiscardQuestionPrompt(false)}>{copy.stay}</Button>
              <Button variant="outline" onClick={resetQuestionEditor}>{copy.discard}</Button>
            </div>
          </div>}

          <div className="flex flex-col-reverse gap-2 border-t border-border pt-4 sm:flex-row sm:justify-end">
            <Button variant="outline" onClick={closeQuestionEditor} disabled={savingQuestion}>
              {t('common.cancel')}
            </Button>
            <Button
              onClick={handleSaveQuestion}
              disabled={
                savingQuestion ||
                questionConflict ||
                !newQuestion.text.trim() ||
                newQuestion.type === 'matching'
              }
            >
              {savingQuestion && <LoaderCircle className="mr-1.5 h-4 w-4 animate-spin" />}
              {savingQuestion
                ? t('common.saving')
                : questionEditorMode === 'edit'
                  ? t('common.save')
                  : `${t('common.create')} ${t('authenticatedUi.quizUi.question')}`}
            </Button>
          </div>
        </div>
      </Modal>

      {dialog}
    </WorkspacePage>
  );
}
