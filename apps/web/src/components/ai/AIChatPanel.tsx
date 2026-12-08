'use client';

import { useState, useRef, useEffect, useLayoutEffect } from 'react';
import { Button, Input, Badge } from '@/components/ui';
import { useAuthStore } from '@/store/authStore';
import { useT } from '@/i18n/useT';
import { toast } from '@/components/ui/Toast';
import { X, Send, Sparkles } from 'lucide-react';
import { buildCorrectionHandoffInstruction } from '@/lib/lessonCorrection';

interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  apply_lesson_id?: string;
  apply_lesson_content?: string;
  apply_lesson_title_hint?: string;
  applied_lesson_id?: string;
  audience_recommendation?: AudienceRecommendation;
  source_instruction?: string;
  reviewable_reply?: boolean;
  archived?: boolean;
}

interface DurableHistoryExchange {
  id: string;
  message: string;
  response: { reply?: string; apply_lesson_content?: string };
  created_at: string;
}

interface AudienceScope {
  type: 'organization' | 'department' | 'position' | 'cohort';
  id?: string | null;
  name: string;
  employee_count: number;
  priority: 'primary' | 'secondary';
  confidence: 'high' | 'medium' | 'low';
  reasons: string[];
}

interface AudienceRecommendation {
  course_status: 'draft' | 'review' | 'published' | 'archived';
  recommended_scopes: AudienceScope[];
  matched_employee_count: number;
  already_enrolled_count: number;
  data_warnings: string[];
  assignment_url?: string | null;
}

interface AIChatPanelProps {
  open: boolean;
  onClose: () => void;
  courseId: string;
  initialInstruction?: string;
  // Optional: lesson to focus on
  focusLessonId?: string;
  focusLessonTitle?: string;
  // Optional: module to focus on
  focusModuleId?: string;
  focusModuleTitle?: string;
  // Triggered when AI suggests a lesson edit and user clicks Apply
  onLessonApplied?: () => void;
  // Local staging only; the correction owner generates, validates and applies separately.
  onReviewLessonSuggestion?: (lessonId: string, instruction: string) => boolean;
}

interface ChatSession {
  active: boolean;
  sending: boolean;
  applying: boolean;
  requests: Set<AbortController>;
  history: { role: 'user' | 'assistant'; content: string }[];
  durableHistoryBlocked: boolean;
  durablePending: boolean;
  durableLoading: boolean;
  introMessage?: ChatMessage;
}

export function AIChatPanel({
  open,
  onClose,
  courseId,
  initialInstruction = '',
  focusLessonId,
  focusLessonTitle,
  focusModuleId,
  focusModuleTitle,
  onLessonApplied,
  onReviewLessonSuggestion,
}: AIChatPanelProps) {
  const { t, lang } = useT();
  const token = useAuthStore((s) => s.accessToken);
  const user = useAuthStore((s) => s.user);
  const impersonatingLesson = Boolean(focusLessonId && user?.role === 'methodologist' && user.impersonated_by);
  const durableEnabled = Boolean(focusLessonId && user?.role === 'methodologist' && !impersonatingLesson);
  const API_URL = process.env.NEXT_PUBLIC_API_URL;

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [reviewProvider, setReviewProvider] = useState('');
  const [applying, setApplying] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState(false);
  const [historyHasMore, setHistoryHasMore] = useState(false);
  const [historyBefore, setHistoryBefore] = useState<string | null>(null);
  const [durablePending, setDurablePending] = useState(false);
  const [durableInterrupted, setDurableInterrupted] = useState(false);
  const sessionRef = useRef<ChatSession | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);
  const panelRef = useRef<HTMLElement>(null);
  const messageInputRef = useRef<HTMLInputElement>(null);
  const onCloseRef = useRef(onClose);

  useEffect(() => {
    onCloseRef.current = onClose;
  }, [onClose]);

  // Each committed context owns its requests. Closing/reopening also starts a
  // new session: an abort-resistant late response must not cross that boundary.
  useLayoutEffect(() => {
    const session: ChatSession = { active: open, sending: false, applying: false, requests: new Set(), history: [], durableHistoryBlocked: open && durableEnabled, durablePending: false, durableLoading: false };
    sessionRef.current = session;
    setInput(open ? initialInstruction : '');
    setSending(false);
    setApplying(false);
    setMessages([]);
    setHistoryLoading(false); setHistoryError(false); setHistoryHasMore(false); setHistoryBefore(null); setDurablePending(false); setDurableInterrupted(false);
    if (open) {
      const focused: ChatMessage[] = [];
      if (focusLessonId && focusLessonTitle) {
        focused.push({
          role: 'assistant',
          content: t('aiAssistant.focusLesson', { title: focusLessonTitle }),
        });
      } else if (focusModuleId && focusModuleTitle) {
        focused.push({
          role: 'assistant',
          content: t('aiAssistant.focusModule', { title: focusModuleTitle }),
        });
      } else {
        focused.push({
          role: 'assistant',
          content: t('aiAssistant.intro'),
        });
      }
      setMessages(focused);
      session.introMessage = focused[0];
    }
    return () => {
      session.active = false;
      session.requests.forEach((request) => request.abort());
      session.requests.clear();
    };
  }, [open, courseId, initialInstruction, focusLessonId, focusLessonTitle, focusModuleId, focusModuleTitle, token, user?.user_id, user?.tenant_id, user?.role, durableEnabled, lang, t]);

  const durableArchiveMessages = (exchanges: DurableHistoryExchange[]): ChatMessage[] => exchanges.flatMap((exchange) => {
    const reply = typeof exchange.response?.reply === 'string' ? exchange.response.reply : '';
    if (!exchange.message || !reply) return [];
    const proposal = typeof exchange.response?.apply_lesson_content === 'string' && exchange.response.apply_lesson_content.trim()
      ? `\n\n${({ ru: 'Текст предложения (непроверенный архив):', kk: 'Ұсынылған мәтін (тексерілмеген мұрағат):', en: 'Proposed lesson text (unverified archive):' }[lang])}\n${exchange.response.apply_lesson_content}` : '';
    return [
      { role: 'user' as const, content: exchange.message, archived: true },
      { role: 'assistant' as const, content: reply + proposal, archived: true },
    ];
  });

  const loadDurableHistory = async (before?: string | null) => {
    const session = sessionRef.current;
    if (!durableEnabled || !focusLessonId || !token || !session?.active || session.durableLoading) return;
    const controller = new AbortController();
    session.requests.add(controller);
    const isCurrent = () => session.active && sessionRef.current === session && !controller.signal.aborted;
    if (!before) session.durableHistoryBlocked = true;
    session.durableLoading = true;
    setHistoryLoading(true);
    if (!before) setHistoryError(false);
    try {
      const params = new URLSearchParams({ course_id: courseId, lesson_id: focusLessonId, language: lang });
      if (before) params.set('before', before);
      const res = await fetch(`${API_URL}/v1/ai/chat/lesson-history?${params.toString()}`, { method: 'GET', signal: controller.signal, headers: { Authorization: `Bearer ${token}` } });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (!isCurrent()) return;
      if (!data || !Array.isArray(data.exchanges) || typeof data.has_more !== 'boolean'
        || !(data.next_before === null || typeof data.next_before === 'string')
        || !(data.pending_request_id === null || typeof data.pending_request_id === 'string')
        || !(data.interrupted_request_id == null || typeof data.interrupted_request_id === 'string')
        || data.exchanges.some((exchange: unknown) => {
          const item = exchange as Partial<DurableHistoryExchange>;
          return !item || typeof item.id !== 'string' || typeof item.message !== 'string' || !item.message.trim()
            || !item.response || typeof item.response !== 'object' || typeof item.response.reply !== 'string' || !item.response.reply.trim()
            || typeof item.created_at !== 'string';
        })) throw new Error('Malformed lesson history');
      const archived = durableArchiveMessages(data.exchanges as DurableHistoryExchange[]);
      setMessages((prev) => {
        if (before) return [...archived, ...prev];
        const intro = session.introMessage;
        return [...(intro ? [intro] : []), ...archived];
      });
      setHistoryHasMore(data.has_more === true);
      setHistoryBefore(typeof data.next_before === 'string' ? data.next_before : null);
      const pending = typeof data.pending_request_id === 'string' && data.pending_request_id.length > 0;
      session.durablePending = pending;
      setDurablePending(pending);
      setDurableInterrupted(typeof data.interrupted_request_id === 'string');
      session.durableHistoryBlocked = false;
      setHistoryError(false);
    } catch {
      if (isCurrent()) { session.durableHistoryBlocked = true; setHistoryError(true); }
    } finally {
      session.requests.delete(controller);
      session.durableLoading = false;
      if (isCurrent()) setHistoryLoading(false);
    }
  };

  useEffect(() => {
    if (open && durableEnabled) void loadDurableHistory();
    // Context/session changes intentionally trigger a fresh server-owned read.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, courseId, focusLessonId, focusLessonTitle, focusModuleId, focusModuleTitle, token, user?.user_id, user?.tenant_id, user?.role, lang, t, durableEnabled]);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  useEffect(() => {
    if (!open) return undefined;
    const previousActive = document.activeElement as HTMLElement | null;
    const panel = panelRef.current;
    const focusables = () => panel
      ? Array.from(panel.querySelectorAll<HTMLElement>('a[href], button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])'))
      : [];
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        event.preventDefault();
        onCloseRef.current();
        return;
      }
      if (event.key !== 'Tab') return;
      const items = focusables();
      if (!items.length) return;
      const first = items[0];
      const last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    };
    document.addEventListener('keydown', onKeyDown);
    const focusTimer = window.setTimeout(() => messageInputRef.current?.focus(), 0);
    return () => {
      window.clearTimeout(focusTimer);
      document.removeEventListener('keydown', onKeyDown);
      previousActive?.focus?.();
    };
  }, [open]);

  const sendMessage = async (messageOverride?: string, intent?: 'audience_recommendation' | 'course_review') => {
    const session = sessionRef.current;
    const userText = (messageOverride ?? input).trim();
    if (!userText || !token || !session?.active || session.sending || session.durableHistoryBlocked || session.durablePending) return;
    const controller = new AbortController();
    session.sending = true;
    session.requests.add(controller);
    const isCurrent = () => session.active && sessionRef.current === session && !controller.signal.aborted;
    setInput('');
    setMessages((prev) => [...prev, { role: 'user', content: userText }]);
    setSending(true);
    try {
      // Build chat payload — chat endpoint takes context/target_id, not lesson_focus_id
      const context = focusLessonId
        ? 'lesson'
        : focusModuleId
        ? 'module'
        : 'course';
      const isAudienceIntent = intent === 'audience_recommendation';
      const isCourseIntent = isAudienceIntent || intent === 'course_review';
      const requestContext = isCourseIntent ? 'course' : context;
      const target_id = isCourseIntent ? null : focusLessonId || focusModuleId || null;
      const durableLesson = Boolean(durableEnabled && !isCourseIntent);

      const res = await fetch(`${API_URL}/v1/ai/chat`, {
        method: 'POST',
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          course_id: courseId,
          context: requestContext,
          target_id,
          message: userText,
          language: lang,
          intent,
          ...(intent === 'course_review' && reviewProvider === 'chatgpt_reserve' ? { review_provider: reviewProvider } : {}),
          ...(durableLesson ? { durable_request_id: crypto.randomUUID() } : {}),
          ...(!durableLesson && session.history.length && !isAudienceIntent ? {
            history: { version: 1, course_id: courseId, context: requestContext, target_id, language: lang, turns: session.history },
          } : {}),
        }),
      });
      if (!res.ok) {
        const failure = await res.json().catch(() => null);
        const code = failure?.detail?.code;
        if (code === 'assistant_response_incomplete' || code === 'assistant_provider_unavailable') throw new Error(code);
        throw new Error(`HTTP ${res.status}`);
      }
      const data = await res.json();
      if (!isCurrent()) return;
      if (durableLesson) setDurableInterrupted(false);
      // Only completed exchanges, never UI copy, errors, IDs or apply receipts.
      // A forced course recommendation must not contaminate a lesson/module chat.
      if (data.history_eligible !== false && requestContext === context && typeof data.reply === 'string' && data.reply.trim()
        && Array.from(data.reply).length <= 12000 && Array.from(userText).length <= 2000) {
        const suggestion = typeof data.apply_lesson_content === 'string' && Array.from(data.apply_lesson_content).length <= 12000
          ? `\n\nProposed lesson text (unverified, not an execution receipt):\n${data.apply_lesson_content}` : '';
        session.history = [...session.history, { role: 'user', content: userText }, { role: 'assistant', content: data.reply + suggestion }].slice(-8) as ChatSession['history'];
        while (session.history.reduce((sum, turn) => sum + Array.from(turn.content).length, 0) > 32000) session.history.splice(0, 2);
      }
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: data.reply || t('aiAssistant.emptyReply'),
          apply_lesson_id: data.apply_lesson_id,
          apply_lesson_content: data.apply_lesson_content,
          apply_lesson_title_hint: data.apply_lesson_title_hint,
          audience_recommendation: data.audience_recommendation,
          source_instruction: userText,
          reviewable_reply: requestContext === 'lesson' && target_id === focusLessonId
            && !isAudienceIntent && data.history_eligible === true && typeof data.reply === 'string'
            && Boolean(data.reply.trim()) && Array.from(data.reply).length <= 12000,
        },
      ]);
    } catch (e) {
      if (!isCurrent()) return;
      toast.error(t('aiAssistant.errorToast'));
      const incompleteFailure = e instanceof Error && e.message === 'assistant_response_incomplete';
      const unavailableProvider = e instanceof Error && e.message === 'assistant_provider_unavailable';
      const knownFailure = unavailableProvider ? {
        ru: 'Luna недоступна для этого кабинета. Проверка не выполнена; другая модель автоматически не вызывалась.',
        kk: 'Бұл кабинетте Luna қолжетімсіз. Тексеру орындалмады; басқа модель автоматты шақырылмады.',
        en: 'Luna is unavailable for this workspace. Review was not performed; no other model was called automatically.',
      }[lang] : incompleteFailure ? {
        ru: 'Модель не завершила ответ. Неполный вариант не принят и не применён. Обновите историю урока перед следующим запросом.',
        kk: 'Модель жауабын аяқтамады. Толық емес нұсқа қабылданбады және қолданылмады. Келесі сұрау алдында сабақ тарихын жаңартыңыз.',
        en: 'The model did not complete its reply. No partial proposal was accepted or applied. Reload the lesson history before the next request.',
      }[lang] : null;
      if (durableEnabled && !intent) {
        session.durableHistoryBlocked = true;
        setHistoryError(true);
      }
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: knownFailure ?? (durableEnabled && !intent ? ({ ru: 'Запрос не подтверждён. Обновите историю урока, чтобы проверить результат; новый запрос автоматически не отправляется.', kk: 'Сұрау расталмады. Нәтижені тексеру үшін сабақ тарихын жаңартыңыз; жаңа сұрау автоматты түрде жіберілмейді.', en: 'The request outcome is unknown. Reload the lesson history to reconcile it; no new request was sent automatically.' }[lang]) : t('aiAssistant.errorReply')) },
      ]);
    } finally {
      session.requests.delete(controller);
      session.sending = false;
      if (isCurrent()) setSending(false);
    }
  };

  const scopeLabel: Record<AudienceScope['type'], string> = {
    organization: t('aiAssistant.organization'),
    department: t('aiAssistant.department'),
    position: t('aiAssistant.position'),
    cohort: t('aiAssistant.cohort'),
  };

  const reasonLabel = (code: string) => t(`aiAssistant.reason.${code}` as any);
  const warningLabel = (code: string) => t(`aiAssistant.warning.${code}` as any);

  const renderAudienceRecommendation = (recommendation: AudienceRecommendation) => {
    const primary = recommendation.recommended_scopes.filter((scope) => scope.priority === 'primary');
    const secondary = recommendation.recommended_scopes.filter((scope) => scope.priority === 'secondary');
    const renderScopes = (scopes: AudienceScope[]) => scopes.map((scope) => (
      <div key={`${scope.type}-${scope.id ?? scope.name}`} className="rounded-md border border-border p-2 space-y-1">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <div className="text-xs text-muted-foreground">{scopeLabel[scope.type]}</div>
            <div className="font-medium truncate">{scope.name}</div>
          </div>
          <Badge variant="secondary">{scope.employee_count}</Badge>
        </div>
        <div className="text-xs text-muted-foreground">{t('aiAssistant.confidence.' + scope.confidence as any)}</div>
        {scope.reasons.length > 0 && (
          <ul className="text-xs text-muted-foreground list-disc pl-4 space-y-0.5">
            {scope.reasons.map((reason) => <li key={reason}>{reasonLabel(reason)}</li>)}
          </ul>
        )}
      </div>
    ));

    return (
      <div className="w-full border border-primary/30 rounded-lg p-3 space-y-3 bg-background" data-testid="audience-recommendation">
        <div className="flex flex-wrap gap-2 text-xs">
          <Badge variant="secondary">{recommendation.course_status === 'published' ? t('aiAssistant.published') : t('aiAssistant.notPublished')}</Badge>
          <Badge variant="outline">{t('aiAssistant.matched', { count: recommendation.matched_employee_count })}</Badge>
          <Badge variant="outline">{t('aiAssistant.alreadyAssigned', { count: recommendation.already_enrolled_count })}</Badge>
        </div>
        {primary.length > 0 && (
          <section className="space-y-2">
            <h3 className="text-sm font-semibold">{t('aiAssistant.primary')}</h3>
            {renderScopes(primary)}
          </section>
        )}
        {secondary.length > 0 && (
          <section className="space-y-2">
            <h3 className="text-sm font-semibold">{t('aiAssistant.secondary')}</h3>
            {renderScopes(secondary)}
          </section>
        )}
        {recommendation.data_warnings.length > 0 && (
          <section className="rounded-md bg-muted/50 p-2 space-y-1">
            <h3 className="text-xs font-semibold">{t('aiAssistant.warnings')}</h3>
            {recommendation.data_warnings.map((warning) => <p className="text-xs text-muted-foreground" key={warning}>{warningLabel(warning)}</p>)}
          </section>
        )}
        {recommendation.course_status !== 'published' && (
          <p className="text-xs text-muted-foreground">{t('aiAssistant.reviewHint')}</p>
        )}
        {recommendation.assignment_url && recommendation.course_status === 'published' && (
          <a
            href={recommendation.assignment_url}
            className="inline-flex items-center justify-center rounded-md bg-primary px-3 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90"
          >
            {t('aiAssistant.openAssignments')}
          </a>
        )}
      </div>
    );
  };

  const applySuggestion = async (msg: ChatMessage) => {
    const session = sessionRef.current;
    if (!msg.apply_lesson_id || !msg.apply_lesson_content || !token || !session?.active || session.applying || !messages.includes(msg)) return;
    const controller = new AbortController();
    session.applying = true;
    session.requests.add(controller);
    setApplying(true);
    const isCurrent = () => session.active && sessionRef.current === session && !controller.signal.aborted;
    try {
      const res = await fetch(`${API_URL}/v1/lessons/${msg.apply_lesson_id}`, {
        method: 'PATCH',
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ content: msg.apply_lesson_content }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      if (!isCurrent()) return;
      // Mark as applied in chat
      setMessages((prev) =>
        prev.map((m, i) =>
          m === msg ? { ...m, applied_lesson_id: msg.apply_lesson_id } : m
        )
      );
      toast.success(t('aiAssistant.lessonUpdated'));
      onLessonApplied?.();
    } catch (e) {
      if (!isCurrent()) return;
      toast.error(t('aiAssistant.applyError'));
    } finally {
      session.requests.delete(controller);
      session.applying = false;
      if (isCurrent()) setApplying(false);
    }
  };

  const isReviewableReply = (msg: ChatMessage) => Boolean(
    onReviewLessonSuggestion && focusLessonId && msg.role === 'assistant' && msg.reviewable_reply
    && msg.content.trim() && msg.apply_lesson_id == null && msg.apply_lesson_content == null
    && msg.apply_lesson_title_hint == null && msg.audience_recommendation == null
    && messages.slice(0, messages.indexOf(msg)).some((prior) => prior.role === 'assistant'
      && prior.apply_lesson_id === focusLessonId && prior.apply_lesson_content)
  );

  const reviewSuggestion = (msg: ChatMessage) => {
    const session = sessionRef.current;
    const candidate = msg.apply_lesson_id === focusLessonId && msg.apply_lesson_content ? msg.apply_lesson_content
      : isReviewableReply(msg) ? msg.content : undefined;
    if (!session?.active || session.sending || session.applying || !messages.includes(msg) || !focusLessonId
      || !candidate || !msg.source_instruction || !onReviewLessonSuggestion) return;
    const ui = {
      ru: { large: 'Вариант слишком большой для проверки. Попросите ассистента сократить его и поручение.', blocked: 'Проверка сейчас недоступна. Нужен сохранённый текстовый урок в черновике; сначала завершите текущую проверку или подтверждение.' },
      kk: { large: 'Нұсқа тексеру үшін тым үлкен. Көмекшіден нұсқа мен тапсырманы қысқартуды сұраңыз.', blocked: 'Тексеру қазір қолжетімсіз. Сақталған мәтіндік сабақ жобасы қажет; алдымен ағымдағы тексеруді не растауды аяқтаңыз.' },
      en: { large: 'The candidate is too large to review. Ask the assistant to shorten it and the instruction.', blocked: 'Review is unavailable now. Select a saved draft text lesson and resolve the current request or confirmation first.' },
    }[lang];
    let instruction: string;
    try { instruction = buildCorrectionHandoffInstruction(msg.source_instruction, candidate, lang); }
    catch { toast.error(ui.large); return; }
    if (!onReviewLessonSuggestion(focusLessonId, instruction)) { toast.error(ui.blocked); return; }
    onClose();
  };

  if (!open) return null;

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black/30 z-40"
        onClick={onClose}
        aria-hidden="true"
      />
      {/* Side panel */}
      <aside
        ref={panelRef}
        className="fixed right-0 top-0 bottom-0 w-[480px] max-w-[90vw] bg-background border-l border-border shadow-xl z-50 flex flex-col"
        role="dialog"
        aria-label={t('aiAssistant.dialogLabel')}
        aria-modal="true"
      >
        <header className="flex items-center justify-between px-4 py-3 border-b border-border">
          <div className="flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-primary" />
            <h2 className="font-semibold">{t('aiAssistant.title')}</h2>
          </div>
          <Button variant="ghost" size="sm" onClick={onClose} aria-label={t('common.close')}>
            <X className="w-4 h-4" />
          </Button>
        </header>

        <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-3">
          {!focusLessonId && !focusModuleId && <div className="flex flex-wrap items-center gap-2">
          <label className="text-sm">{({ ru: 'Модель проверки', kk: 'Тексеру моделі', en: 'Review model' }[lang])}
            <select className="ml-2 rounded-md border bg-background px-2 py-1" value={reviewProvider} disabled={sending}
              onChange={(event) => setReviewProvider(event.target.value)}>
              <option value="">{({ ru: 'По настройкам', kk: 'Баптаулар бойынша', en: 'Configured default' }[lang])}</option>
              <option value="chatgpt_reserve">Luna</option>
            </select>
          </label>
          <Button type="button" size="sm" variant="outline"
            disabled={sending || historyLoading || Boolean(durablePending)}
            onClick={() => void sendMessage(({ ru: 'Проверь все уроки и тесты курса по исходнику. Предложи только подтверждённые исправления, ничего не применяй.', kk: 'Курстың барлық сабақтары мен тесттерін дереккөзбен салыстыр. Тек расталған түзетулерді ұсын, ештеңені өзгертпе.', en: 'Review all lessons and tests against the source. Propose only verified corrections; apply nothing.' }[lang]), 'course_review')}>
            {({ ru: 'Проверить весь курс', kk: 'Курсты толық тексеру', en: 'Review entire course' }[lang])}
          </Button></div>}
          {durableEnabled && durableInterrupted && <p className="text-sm text-muted-foreground" role="status">{{ ru: 'Предыдущий запрос прерван или не завершён. Сохранённая история ниже; повтор автоматически не выполнялся. Можно задать новый вопрос.', kk: 'Алдыңғы сұрау үзілді немесе аяқталмады. Сақталған тарих төменде; автоматты қайталау болған жоқ. Жаңа сұрақ қоюға болады.', en: 'The previous request was interrupted or did not complete. Saved history is below; it was not retried automatically. You may enter a new question.' }[lang]}</p>}
          {impersonatingLesson && <p className="text-sm text-muted-foreground">{{ ru: 'В режиме просмотра диалог доступен до закрытия панели.', kk: 'Қарап шығу режимінде диалог панель жабылғанша қолжетімді.', en: 'In view-as mode, the conversation is available until you close this panel.' }[lang]}</p>}
          {durableEnabled && historyLoading && <p className="text-sm text-muted-foreground" role="status">{{ ru: 'Загружаем историю урока…', kk: 'Сабақ тарихы жүктелуде…', en: 'Loading lesson history…' }[lang]}</p>}
          {durableEnabled && historyError && (
            <div className="rounded-md border border-destructive/40 p-3 space-y-2" role="alert">
              <p className="text-sm">{{ ru: 'Историю урока не удалось загрузить. Отправка заблокирована до успешного обновления.', kk: 'Сабақ тарихын жүктеу мүмкін болмады. Сәтті жаңартылғанша жіберу бұғатталды.', en: 'Lesson history could not be loaded. Sending is blocked until a successful reload.' }[lang]}</p>
              <Button type="button" size="sm" variant="outline" disabled={historyLoading} onClick={() => void loadDurableHistory()}>{{ ru: 'Обновить историю', kk: 'Тарихты жаңарту', en: 'Reload history' }[lang]}</Button>
            </div>
          )}
          {durableEnabled && durablePending && !historyError && <div className="space-y-2"><p className="text-sm text-muted-foreground" role="status">{{ ru: 'Предыдущий запрос ещё обрабатывается. Обновите историю перед продолжением.', kk: 'Алдыңғы сұрау әлі өңделуде. Жалғастырмас бұрын тарихты жаңартыңыз.', en: 'A previous request is still pending. Reload history before continuing.' }[lang]}</p><Button type="button" size="sm" variant="outline" disabled={historyLoading} onClick={() => void loadDurableHistory()}>{{ ru: 'Обновить историю', kk: 'Тарихты жаңарту', en: 'Reload history' }[lang]}</Button></div>}
          {durableEnabled && historyHasMore && historyBefore && !historyError && <Button type="button" size="sm" variant="outline" disabled={historyLoading} onClick={() => void loadDurableHistory(historyBefore)}>{{ ru: 'Загрузить более ранние сообщения', kk: 'Ескі хабарламаларды жүктеу', en: 'Load earlier messages' }[lang]}</Button>}
          {messages.length <= 1 && (
            <button
              type="button"
              className="w-full text-left rounded-lg border border-primary/30 px-3 py-2 text-sm hover:bg-muted"
              onClick={() => sendMessage(t('aiAssistant.audienceQuestion'), 'audience_recommendation')}
              disabled={sending || historyLoading || durablePending || Boolean(durableEnabled && historyError)}
            >
              {t('aiAssistant.audienceQuestion')}
            </button>
          )}
          {messages.map((m, i) => (
            <div
              key={i}
              className={
                m.role === 'user'
                  ? 'flex justify-end'
                  : 'flex flex-col items-start gap-2'
              }
            >
              <div
                className={
                  m.role === 'user'
                    ? 'bg-primary text-primary-foreground rounded-lg px-3 py-2 max-w-[85%] text-sm whitespace-pre-wrap'
                    : 'bg-muted rounded-lg px-3 py-2 max-w-[90%] text-sm whitespace-pre-wrap'
                }
              >
                {m.content}
              </div>
              {!m.archived && m.role === 'assistant' && m.apply_lesson_id && m.apply_lesson_content && (
                <div className="bg-background border border-primary/40 rounded-lg p-3 max-w-[90%] space-y-2">
                  <div className="text-xs font-medium text-primary">
                    {m.apply_lesson_title_hint
                      ? t('aiAssistant.lessonSuggestionWithTitle', { title: m.apply_lesson_title_hint })
                      : t('aiAssistant.lessonSuggestion')}
                  </div>
                  <pre className="text-xs whitespace-pre-wrap max-h-40 overflow-y-auto bg-muted/50 p-2 rounded">
                    {m.apply_lesson_content}
                  </pre>
                  {m.applied_lesson_id === m.apply_lesson_id ? (
                    <Badge variant="secondary">{t('aiAssistant.applied')}</Badge>
                  ) : (
                    <Button size="sm" variant="default" disabled={applying || (Boolean(onReviewLessonSuggestion && focusLessonId) && sending)} onClick={() => onReviewLessonSuggestion && focusLessonId ? reviewSuggestion(m) : void applySuggestion(m)}>
                      {onReviewLessonSuggestion && focusLessonId ? ({ ru: 'Проверить вариант по источникам', kk: 'Нұсқаны дереккөздермен тексеру', en: 'Review candidate against sources' }[lang]) : t('aiAssistant.applyLesson')}
                    </Button>
                  )}
                  {onReviewLessonSuggestion && focusLessonId && <p className="text-xs text-muted-foreground">{({ ru: 'Откроется поручение для ИИ-правки. Новый предпросмотр проверяется по документам и может отличаться от этого варианта. Переход не изменяет урок.', kk: 'AI түзету тапсырмасы ашылады. Жаңа ұсыныс құжаттармен тексеріледі және бұл нұсқадан өзгеше болуы мүмкін. Ауысу сабақты өзгертпейді.', en: 'This opens a correction instruction. The new preview is checked against documents and may differ from this candidate. Transferring it does not change the lesson.' }[lang])}</p>}
                </div>
              )}
              {!m.archived && isReviewableReply(m) && <div className="max-w-[90%] space-y-2">
                <Button size="sm" variant="outline" disabled={sending || applying} onClick={() => reviewSuggestion(m)}>
                  {({ ru: 'Проверить этот ответ по источникам', kk: 'Осы жауапты дереккөздермен тексеру', en: 'Review this reply against sources' }[lang])}
                </Button>
                <p className="text-xs text-muted-foreground">{({
                  ru: 'Это ответ диалога, а не готовая правка. Передать его можно только на проверку по документам; новый предпросмотр может отличаться. Урок не изменится до отдельного подтверждения.',
                  kk: 'Бұл дайын түзету емес, диалог жауабы. Оны тек құжаттармен тексеруге жіберуге болады; жаңа ұсыныс өзгеше болуы мүмкін. Сабақ бөлек растауға дейін өзгермейді.',
                  en: 'This is a dialogue reply, not an approved edit. It can only be sent for document review; the new preview may differ. The lesson stays unchanged until separate confirmation.',
                }[lang])}</p>
              </div>}
              {!m.archived && m.role === 'assistant' && m.audience_recommendation && renderAudienceRecommendation(m.audience_recommendation)}
            </div>
          ))}
          {sending && (
            <div className="text-sm text-muted-foreground">{t('aiAssistant.thinking')}</div>
          )}
        </div>

        <footer className="border-t border-border p-3">
          <p className="mb-2 text-xs text-muted-foreground">{(durableEnabled ? ({
            ru: 'История диалога урока сохраняется на сервере для этого курса, урока и языка. Предложения из архива не применяются автоматически.',
            kk: 'Сабақ диалогының тарихы осы курс, сабақ және тіл үшін серверде сақталады. Мұрағаттағы ұсыныстар автоматты түрде қолданылмайды.',
            en: 'This lesson dialogue is saved on the server for this course, lesson, and language. Archived proposals are never applied automatically.',
          }) : ({
            ru: 'Ассистент учитывает последние сообщения этого диалога. При закрытии панели или смене курса, урока либо языка история сбрасывается. Предложения не применяются автоматически.',
            kk: 'Көмекші осы диалогтың соңғы хабарламаларын ескереді. Панель жабылғанда немесе курс, сабақ не тіл өзгергенде тарих өшеді. Ұсыныстар автоматты түрде қолданылмайды.',
            en: 'The assistant uses recent messages in this dialogue. Closing the panel or changing course, lesson or language resets history. Suggestions are not applied automatically.',
          }))[lang]}</p>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex gap-2"
          >
            <Input
              ref={messageInputRef}
              id="ai-chat-message"
              aria-label={t('aiAssistant.chatPlaceholder')}
              value={input}
              maxLength={2000}
              onChange={(e) => setInput(e.target.value)}
              placeholder={
                focusLessonId
                  ? t('aiAssistant.lessonPlaceholder')
                  : t('aiAssistant.chatPlaceholder')
              }
              disabled={sending || historyLoading || durablePending || Boolean(durableEnabled && historyError)}
            />
            <Button type="submit" aria-label={t('aiGeneration.chat.send')} disabled={sending || historyLoading || durablePending || Boolean(durableEnabled && historyError) || !input.trim()}>
              <Send className="w-4 h-4" />
            </Button>
          </form>
        </footer>
      </aside>
    </>
  );
}
