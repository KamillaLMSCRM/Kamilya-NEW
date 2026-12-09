'use client';

import { useState, useEffect, useCallback, useMemo, useRef } from 'react';
import { useSearchParams } from 'next/navigation';
import { Copy, KeyRound, Users } from 'lucide-react';
import {
  Button,
  Badge,
  Table,
  SearchInput,
  Input,
} from '@/components/ui';
import { useConfirm } from '@/components/ui/ConfirmDialog';
import { buttonVariants } from '@/components/ui/button';
import { toast } from '@/components/ui/Toast';
import { useAuthStore } from '@/store/authStore';
import ContextualNavigation from '@/components/layout/ContextualNavigation';
import { getAuthSessionEpoch } from '@/lib/auth';
import { useT, type TranslationKey } from '@/i18n/useT';
import { getAssignmentSourceInfo } from '@/lib/assignmentSource';
import { AssignmentSelectionPreview } from '@/features/learning-workspace/AssignmentSelectionPreview';
import { workspaceCopy } from '@/features/learning-workspace/copy';
import { authorSessionScope } from '@/features/course-authoring/authorSession';
import Link from 'next/link';
import { browserWorkspaceKey, writeWorkspaceValue } from '@/lib/browserWorkspaceStorage';
import { courseEditorHref, generationJobHref, journeyCopy } from '@/lib/courseJourneyLinks';
import { readAssignmentReceipt, receiptCopy, type AssignmentReceipt } from './assignmentReceipt';
import { buildTrainingLogBrowserHref } from '@/app/admin/training-log/query';
import { RecordList } from '@/features/workspace-design/RecordList';
import { WorkspacePage, WorkspacePanel, WorkspaceToolbar, WorkspaceEmpty } from '@/features/workspace-design';
import { TelegramAssignmentStatus, TelegramDeliveryLine, TelegramLearnerStatus, type TelegramDelivery } from '@/features/learning-notifications/TelegramStatus';

interface Course {
  id: string;
  title: string;
  status: string;
}

interface User {
  id: string;
  first_name: string;
  last_name: string;
  email: string;
  role: string;
  // Опциональные поля — бэк может вернуть табельный/должность
  // для лучшего UX в поиске.
  personnel_number?: string | null;
  position_id?: string | null;
  position_name?: string | null;
  has_login_access?: boolean;
}

type AudienceOption = { id: string; name: string };

const audienceLabels = {
  ru: {
    groups: 'Группы обучения', group: 'Учебная группа', position: 'Должность',
    allGroups: 'Все группы', noGroups: 'Групп пока нет', allPositions: 'Все должности',
    groupUnavailable: 'Не удалось загрузить состав группы.', selectCourse: 'Сначала выберите курс вверху.',
    noMatches: 'По выбранным фильтрам нет сотрудников, которым можно назначить курс.',
    noRecipients: 'Нет доступных сотрудников для назначения этого курса.',
    allEligibleAssigned: 'Всем подходящим сотрудникам этот курс уже назначен.',
    rosterUnavailable: 'Не удалось загрузить список получателей. Повторите загрузку перед назначением.',
    contextCourseUnavailable: 'Не удалось проверить курс из ссылки. Повторите проверку или выберите курс вручную.',
    contextRecipientUnavailable: 'Получатель из ссылки не доступен для назначения в активном списке обучающихся.',
    contextRecipientUnavailableRetry: 'Не удалось проверить получателя из ссылки. Повторите проверку.',
    alreadyAssigned: 'По этому курсу уже есть назначение',
    openAssignments: 'Открыть текущие назначения',
  },
  en: {
    groups: 'Learning groups', group: 'Learning group', position: 'Position',
    allGroups: 'All groups', noGroups: 'No groups yet', allPositions: 'All positions',
    groupUnavailable: 'Could not load group members.', selectCourse: 'Choose a course above first.',
    noMatches: 'No eligible employees match these filters.',
    noRecipients: 'There are no employees available to receive this course.',
    allEligibleAssigned: 'Every eligible employee already has this course.',
    rosterUnavailable: 'Could not load the recipient list. Retry loading before assigning.',
    contextCourseUnavailable: 'Could not verify the linked course. Retry the check or choose a course manually.',
    contextRecipientUnavailable: 'The linked recipient is not available for assignment in the active learner roster.',
    contextRecipientUnavailableRetry: 'Could not verify the linked recipient. Retry the check.',
    alreadyAssigned: 'Already assigned to this course',
    openAssignments: 'Open current assignments',
  },
  kk: {
    groups: 'Оқу топтары', group: 'Оқу тобы', position: 'Лауазым',
    allGroups: 'Барлық топтар', noGroups: 'Топтар әлі жоқ', allPositions: 'Барлық лауазымдар',
    groupUnavailable: 'Топ мүшелерін жүктеу мүмкін болмады.', selectCourse: 'Алдымен жоғарыдан курсты таңдаңыз.',
    noMatches: 'Таңдалған сүзгілер бойынша курс тағайындауға болатын қызметкерлер жоқ.',
    noRecipients: 'Бұл курсқа тағайындауға болатын қызметкерлер жоқ.',
    allEligibleAssigned: 'Барлық сәйкес қызметкерге бұл курс тағайындалған.',
    rosterUnavailable: 'Алушылар тізімі жүктелмеді. Тағайындаудан бұрын жүктеуді қайталаңыз.',
    contextCourseUnavailable: 'Сілтемедегі курсты тексеру мүмкін болмады. Тексеруді қайталаңыз не курсты қолмен таңдаңыз.',
    contextRecipientUnavailable: 'Сілтемедегі алушы белсенді оқушылар тізімінде тағайындауға қолжетімсіз.',
    contextRecipientUnavailableRetry: 'Сілтемедегі алушыны тексеру мүмкін болмады. Тексеруді қайталаңыз.',
    alreadyAssigned: 'Бұл курс бұрын тағайындалған',
    openAssignments: 'Ағымдағы тағайындауларды ашу',
  },
} as const;

interface Enrollment {
  id: string;
  user_id: string;
  course_id: string;
  status: string; // 'enrolled' | 'in_progress' | 'completed'
  source: 'manual' | 'position' | 'department' | string;
  enrolled_at: string;
  notification_status?: 'pending' | 'claimed' | 'retry' | 'delivered' | 'dead' | null;
  notification_attempt_count?: number;
  notification_delivered_at?: string | null;
  notification_error?: string | null;
}

interface AccessLink {
  email: string;
  invite_url: string;
}

interface EnrollmentAccess {
  enrollment_id: string;
  user_id: string;
  access_kind: 'course_access' | 'account_activation' | 'access_without_email' | 'personal_link';
  state: 'available' | 'needs_activation' | 'blocked' | 'revoked';
  access_url: string | null;
  expires_at?: string | null;
  message: string;
}

interface NoEmailAccessIssue {
  enrollment_id: string;
  access_url: string;
  temporary_pin: string;
  expires_at?: string;
  link_expires_at?: string;
  completion_window_minutes?: number | null;
}

interface VisibleNoEmailAccess extends NoEmailAccessIssue {
  learner_name: string;
}

interface ReassignmentResult {
  delivery_mode: DeliveryMode;
  personal_access?: NoEmailAccessIssue | null;
}

interface RecurringLearningRule {
  id: string;
  course_id: string | null;
  learning_path_id?: string | null;
  target_type?: 'course' | 'learning_path';
  user_id: string;
  cadence_days: number;
  due_days: number;
  status: 'draft' | 'active' | 'inactive';
  next_run_at: string | null;
  last_run_at: string | null;
  reminder_enabled?: boolean;
  reminder_days_before_due?: number;
}

interface ReminderDraft {
  enabled: boolean;
  daysBeforeDue: string;
}

interface EmailReminderStatus {
  id: string;
  status: 'queued' | 'sending' | 'sent' | 'failed' | 'skipped' | string;
  attempt_count: number;
  scheduled_at: string;
  delivered_at: string | null;
  last_error_category: string | null;
  channel?: 'email';
}

type ReminderStatus = EmailReminderStatus | (TelegramDelivery & { channel: 'telegram' });

type ReminderHistoryState =
  | { state: 'idle' }
  | { state: 'loading' }
  | { state: 'loaded'; items: ReminderStatus[] }
  | { state: 'error' };

interface RecurringOccurrence {
  id: string;
  rule_id: string;
  scheduled_for: string;
  due_at: string;
  completed_at: string | null;
  status: 'assigned' | 'overdue' | 'completed' | 'completed_late' | 'skipped';
}

// UI-фильтры по статусу (frontend-side, потому что /courses/{id}/enrollments
// возвращает все записи разом — фильтрация дешевле клиентом).
type StatusFilter = 'all' | 'enrolled' | 'in_progress' | 'completed';
type DeliveryMode = 'email' | 'personal_link';
type AssignmentMode = 'compose' | 'manage';

// ── helpers ────────────────────────────────────────────────

function matchesUserQuery(u: User, q: string): boolean {
  if (!q) return true;
  const needle = q.toLowerCase();
  return (
    (u.first_name || '').toLowerCase().includes(needle) ||
    (u.last_name || '').toLowerCase().includes(needle) ||
    ((u.first_name + ' ' + u.last_name).toLowerCase().includes(needle)) ||
    (u.email || '').toLowerCase().includes(needle) ||
    (u.personnel_number || '').toLowerCase().includes(needle) ||
    (u.position_name || '').toLowerCase().includes(needle)
  );
}

function matchesCourseQuery(c: Course, q: string): boolean {
  if (!q) return true;
  return (c.title || '').toLowerCase().includes(q.toLowerCase());
}

type ContextualSearchParams = Pick<URLSearchParams, 'get' | 'getAll'>;

function contextualAssignmentQuery(searchParams: ContextualSearchParams): string {
  const courseId = searchParams.get('courseId') || searchParams.get('course_id') || searchParams.get('course') || '';
  const fallbackUser = searchParams.get('employeeId') || searchParams.get('user');
  const userIds = [...new Set(searchParams.getAll('user_id').length ? searchParams.getAll('user_id') : fallbackUser ? [fallbackUser] : [])]
    .sort();
  return JSON.stringify({ courseId, userIds, enrollmentId: searchParams.get('enrollment_id') || '' });
}

const STATUS_LABEL_KEYS = {
  enrolled: 'courseAssignments.status.enrolled',
  in_progress: 'courseAssignments.status.inProgress',
  completed: 'courseAssignments.status.completed',
} as const;
const STATUS_BADGE_VARIANT: Record<string, 'default' | 'outline' | 'secondary'> = {
  enrolled: 'outline',
  in_progress: 'secondary',
  completed: 'default',
};
const REMINDER_STATUS_LABEL_KEYS = {
  queued: 'courseAssignments.reminderStatus.queued',
  sending: 'courseAssignments.reminderStatus.sending',
  sent: 'courseAssignments.reminderStatus.sent',
  failed: 'courseAssignments.reminderStatus.failed',
  skipped: 'courseAssignments.reminderStatus.skipped',
} as const;
const NOTIFICATION_STATUS_LABEL_KEYS = {
  pending: 'courseAssignments.notificationStatus.pending',
  claimed: 'courseAssignments.notificationStatus.claimed',
  retry: 'courseAssignments.notificationStatus.retry',
  delivered: 'courseAssignments.notificationStatus.delivered',
  dead: 'courseAssignments.notificationStatus.dead',
} as const;
const REMINDER_ERROR_LABEL_KEYS = {
  configuration_missing: 'courseAssignments.reminderErrors.configurationMissing',
  delivery_uncertain: 'courseAssignments.reminderErrors.deliveryUncertain',
  transport_changed: 'courseAssignments.reminderErrors.transportChanged',
  recipient_missing: 'courseAssignments.reminderErrors.recipientMissing',
  activation_required: 'courseAssignments.reminderErrors.activationRequired',
  ineligible: 'courseAssignments.reminderErrors.ineligible',
  expired: 'courseAssignments.reminderErrors.expired',
  attempt_limit: 'courseAssignments.reminderErrors.attemptLimit',
  retry_window_expired: 'courseAssignments.reminderErrors.retryWindowExpired',
  payload_changed: 'courseAssignments.reminderErrors.payloadChanged',
  provider_timeout: 'courseAssignments.reminderErrors.providerTimeout',
  provider_unreachable: 'courseAssignments.reminderErrors.providerUnreachable',
  provider_rate_limited: 'courseAssignments.reminderErrors.providerRateLimited',
  provider_unavailable: 'courseAssignments.reminderErrors.providerUnavailable',
  provider_rejected: 'courseAssignments.reminderErrors.providerRejected',
  internal_error: 'courseAssignments.reminderErrors.internalError',
} as const;
// ── component ─────────────────────────────────────────────

export default function EnrollmentsPage() {
  const actor = useAuthStore((s) => s.user);
  const accessToken = useAuthStore((s) => s.accessToken);
  const sessionEpoch = useAuthStore((s) => s.sessionEpoch);
  const searchParams = useSearchParams();
  const scope = authorSessionScope({ accessToken, user: actor, sessionEpoch });
  return <AssignmentsContent key={`${scope.generation}:${sessionEpoch}:${contextualAssignmentQuery(searchParams)}`} />;
}

function AssignmentsContent() {
  const { t, tp, lang } = useT();
  const m = workspaceCopy(lang);
  const audienceLabel = audienceLabels[lang] ?? audienceLabels.ru;
  const translatedLabel = (
    labels: Record<string, TranslationKey>,
    value: string,
    fallback?: TranslationKey,
  ) => labels[value] ? t(labels[value]) : fallback ? t(fallback) : value;
  const { confirm, dialog } = useConfirm();
  const [courses, setCourses] = useState<Course[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [selectedCourse, setSelectedCourse] = useState<string>('');
  const actor = useAuthStore(state => state.user);
  const receiptKey = selectedCourse && actor?.role === 'methodologist'
    ? browserWorkspaceKey('course-assignment', actor, selectedCourse) : null;
  const [assignmentResult, setAssignmentResult] = useState<{ key: string | null; value: AssignmentReceipt | null } | null>(null);
  const displayedReceipt = assignmentResult?.key === receiptKey ? assignmentResult.value : null;
  const resultCopy = receiptCopy[lang];
  const [enrollments, setEnrollments] = useState<Enrollment[]>([]);
  const [repeatReasons, setRepeatReasons] = useState<Record<string, string>>({});
  const [repeatTarget, setRepeatTarget] = useState<string | null>(null);
  const [repeating, setRepeating] = useState(false);
  const [loading, setLoading] = useState(true);
  const [catalogReadState, setCatalogReadState] = useState<'loading' | 'ready' | 'error'>('loading');
  const [rosterReadState, setRosterReadState] = useState<'loading' | 'ready' | 'error'>('loading');
  const [contextCourseError, setContextCourseError] = useState<string | null>(null);
  const [contextCourseLookupAttempt, setContextCourseLookupAttempt] = useState(0);
  const [contextRecipientResolution, setContextRecipientResolution] = useState<'idle' | 'loading' | 'unavailable' | 'error'>('idle');
  const [contextRecipientLookupAttempt, setContextRecipientLookupAttempt] = useState(0);
  const [enrollmentReadState, setEnrollmentReadState] = useState<'idle' | 'loading' | 'ready' | 'error'>('idle');
  const [invalidCourseSelection, setInvalidCourseSelection] = useState<string | null>(null);
  const enrollmentRequest = useRef(0);
  const alive = useRef(true);
  const assignmentCommand = useRef(false);
  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
      enrollmentRequest.current += 1;
      contextualRecipientRequest.current += 1;
    };
  }, []);
  const [enrolling, setEnrolling] = useState(false);
  const [selectedUsers, setSelectedUsers] = useState<Set<string>>(new Set());
  const [accessLinks, setAccessLinks] = useState<AccessLink[]>([]);
  const [issuedNoEmailAccess, setIssuedNoEmailAccess] = useState<VisibleNoEmailAccess | null>(null);
  const [accessStates, setAccessStates] = useState<Record<string, EnrollmentAccess>>({});
  const [recurringRules, setRecurringRules] = useState<RecurringLearningRule[]>([]);
  const [recurringOccurrences, setRecurringOccurrences] = useState<RecurringOccurrence[]>([]);
  const [recurringCourseId, setRecurringCourseId] = useState('');
  const [recurringUserId, setRecurringUserId] = useState('');
  const [cadenceDays, setCadenceDays] = useState(180);
  const [dueDays, setDueDays] = useState(14);
  const [savingRule, setSavingRule] = useState(false);
  const [reminderDrafts, setReminderDrafts] = useState<Record<string, ReminderDraft>>({});
  const [savingReminderRuleIds, setSavingReminderRuleIds] = useState<Set<string>>(new Set());
  const [reminderHistories, setReminderHistories] = useState<Record<string, ReminderHistoryState>>({});
  const searchParams = useSearchParams();
  const generationJob = searchParams.get('courseId') === selectedCourse ? searchParams.get('generationJob') : null;
  const journalReturnTo = searchParams.get('return_to') === '/dashboard' ? '/dashboard' : null;
  useEffect(() => {
    setAssignmentResult({ key: receiptKey, value: readAssignmentReceipt(receiptKey) });
    const onStorage = (event: StorageEvent) => {
      if (event.key === receiptKey) setAssignmentResult({ key: receiptKey, value: readAssignmentReceipt(receiptKey) });
    };
    window.addEventListener('storage', onStorage);
    return () => window.removeEventListener('storage', onStorage);
  }, [receiptKey]);
  const [assignmentMode, setAssignmentMode] = useState<AssignmentMode>(() => (
    searchParams.get('enrollment_id') ? 'manage' : 'compose'
  ));
  const [enrollmentFocus, setEnrollmentFocus] = useState<string | null>(() => {
    const value = searchParams.get('enrollment_id');
    return value && /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(value) ? value : null;
  });
  const preselectionApplied = useRef(false);
  const reminderHistoryControllers = useRef<Record<string, AbortController>>({});
  const token = useAuthStore((s) => s.accessToken);
  const userRole = useAuthStore((s) => s.user?.role);
  const tokenRef = useRef(token);
  const selectedCourseRef = useRef(selectedCourse);
  tokenRef.current = token;
  selectedCourseRef.current = selectedCourse;
  const dataRequest = useRef(0);
  const contextualRecipientRequest = useRef(0);
  const recurringRequest = useRef(0);
  const canManageAssignments = userRole === 'methodologist';
  const [showEnrollmentTable, setShowEnrollmentTable] = useState(false);
  const API_URL = process.env.NEXT_PUBLIC_API_URL;
  const reminderAuthTokenRef = useRef(token);
  const reminderRequestEpoch = useRef(0);
  reminderAuthTokenRef.current = token;

  useEffect(() => {
    reminderRequestEpoch.current += 1;
    setReminderDrafts({});
    setReminderHistories({});
    setSavingReminderRuleIds(new Set());
    return () => {
      reminderRequestEpoch.current += 1;
      Object.values(reminderHistoryControllers.current).forEach((controller) => controller.abort());
      reminderHistoryControllers.current = {};
    };
  }, [token, canManageAssignments]);

  // ── фильтры (UI-side) ──────────────────────────────────
  const [userSearch, setUserSearch] = useState('');
  const [positionFilter, setPositionFilter] = useState('');
  const [groupFilter, setGroupFilter] = useState('');
  const [audienceCatalog, setAudienceCatalog] = useState<{
    token: string; positions: AudienceOption[]; groups: AudienceOption[]; groupsUnavailable: boolean;
  }>();
  const [groupMembers, setGroupMembers] = useState<{
    token: string; id: string; users: Set<string> | null;
  }>();
  const [courseSearch, setCourseSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all');
  const [deliveryMode, setDeliveryMode] = useState<DeliveryMode>('email');
  const [completionWindowMinutes, setCompletionWindowMinutes] = useState<number | null>(null);
  const [linkValidityDays, setLinkValidityDays] = useState(7);
  const [dueAt, setDueAt] = useState('');
  const selectedRecipients = users.filter((user) => selectedUsers.has(user.id));
  const recipientNames = selectedRecipients.map((user) => `${user.first_name} ${user.last_name}`.trim() || user.email || user.personnel_number || user.id);
  const emailBlocked = deliveryMode === 'email' && selectedRecipients.some((user) => !user.email?.trim());
  const deliveryLabel = t(deliveryMode === 'personal_link' ? 'courseAssignments.ui.personalLink' : 'courseAssignments.ui.email');
  const selectionIdentity = JSON.stringify([selectedCourse, [...selectedUsers].sort(), deliveryMode, completionWindowMinutes, linkValidityDays, dueAt, userRole]);
  const selectionIdentityRef = useRef(selectionIdentity);
  const contextEpoch = useRef(0);
  if (selectionIdentityRef.current !== selectionIdentity) contextEpoch.current += 1;
  selectionIdentityRef.current = selectionIdentity;
  const chooseDelivery = (mode: DeliveryMode) => {
    contextEpoch.current += 1;
    setDeliveryMode(mode);
  };
  const captureCurrentAction = () => {
    const epoch = contextEpoch.current;
    return () => alive.current && Boolean(token) && tokenRef.current === token
      && selectedCourseRef.current === selectedCourse && contextEpoch.current === epoch;
  };

  const fetchData = useCallback(async () => {
    if (!token || !canManageAssignments || !alive.current || tokenRef.current !== token) return;
    const request = ++dataRequest.current;
    const isCurrent = () => alive.current && tokenRef.current === token && dataRequest.current === request;
    setRosterReadState('loading');
    setCatalogReadState('loading');
    try {
      const [coursesResult, usersResult] = await Promise.allSettled([
        fetch(`${API_URL}/v1/courses?per_page=100`, {
          headers: { Authorization: `Bearer ${token}` },
        }),
        // Course assignments are learner-only. Team/system users live on
        // /admin/team and must not be mixed into this picker.
        fetch(
          `${API_URL}/v1/users?per_page=500&role=student&is_active=true`,
          { headers: { Authorization: `Bearer ${token}` } },
        ),
      ]);
      if (coursesResult.status === 'fulfilled' && coursesResult.value.ok) {
        const data = await coursesResult.value.json();
        if (!isCurrent()) return;
        setCourses(Array.isArray(data) ? data.filter((course) => course.status === 'published') : []);
        setCatalogReadState('ready');
      } else if (isCurrent()) {
        setCatalogReadState('error');
      }
      if (usersResult.status === 'fulfilled' && usersResult.value.ok) {
        const data = await usersResult.value.json();
        if (!isCurrent()) return;
        setUsers(data.users || []);
        setRosterReadState('ready');
      } else if (isCurrent()) {
        setRosterReadState('error');
      }
    } finally {
      if (isCurrent()) setLoading(false);
    }
  }, [token, API_URL, canManageAssignments]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    if (!token || !canManageAssignments || assignmentMode !== 'compose') return;
    const controller = new AbortController();
    const headers = { Authorization: `Bearer ${token}` };
    const getOptions = async (path: string): Promise<AudienceOption[]> => {
      const response = await fetch(`${API_URL}/v1/${path}`, { headers, signal: controller.signal });
      if (!response.ok) throw new Error('Audience options unavailable');
      return response.json();
    };
    void Promise.allSettled([getOptions('positions'), getOptions('cohorts')]).then(([positions, groups]) => {
      if (!controller.signal.aborted && tokenRef.current === token) {
        setAudienceCatalog({
          token, positions: positions.status === 'fulfilled' ? positions.value : [],
          groups: groups.status === 'fulfilled' ? groups.value : [],
          groupsUnavailable: groups.status === 'rejected',
        });
      }
    });
    return () => controller.abort();
  }, [API_URL, assignmentMode, canManageAssignments, token]);

  useEffect(() => {
    if (!token || !canManageAssignments || assignmentMode !== 'compose' || !groupFilter) return;
    const controller = new AbortController();
    void fetch(`${API_URL}/v1/cohorts/${encodeURIComponent(groupFilter)}`, {
      headers: { Authorization: `Bearer ${token}` }, signal: controller.signal,
    }).then(async (response) => {
      if (!response.ok) throw new Error('Group members unavailable');
      const { user_ids } = await response.json() as { user_ids: string[] };
      if (!controller.signal.aborted && tokenRef.current === token) {
        setGroupMembers({ token, id: groupFilter, users: new Set(user_ids) });
      }
    }).catch(() => {
      if (!controller.signal.aborted && tokenRef.current === token) {
        setGroupMembers({ token, id: groupFilter, users: null });
      }
    });
    return () => controller.abort();
  }, [API_URL, assignmentMode, canManageAssignments, groupFilter, token]);

  const fetchRecurringRules = useCallback(async () => {
    if (!token || !canManageAssignments || !alive.current || tokenRef.current !== token) return;
    const request = ++recurringRequest.current;
    const isCurrent = () => alive.current && tokenRef.current === token && recurringRequest.current === request;
    try {
      const headers = { Authorization: `Bearer ${token}` };
      const [rulesResponse, occurrencesResponse] = await Promise.all([
        fetch(`${API_URL}/v1/learning-cycles`, { headers }),
        fetch(`${API_URL}/v1/learning-cycles/occurrences`, { headers }),
      ]);
      if (rulesResponse.ok) { const rules = await rulesResponse.json(); if (isCurrent()) setRecurringRules(rules); }
      if (occurrencesResponse.ok) { const occurrences = await occurrencesResponse.json(); if (isCurrent()) setRecurringOccurrences(occurrences); }
    } catch {
      // The assignments workflow remains usable if the preview API is absent.
    }
  }, [API_URL, canManageAssignments, token]);

  useEffect(() => {
    void fetchRecurringRules();
  }, [fetchRecurringRules]);

  const fetchEnrollments = useCallback(async (courseId: string, preserveSelection = false) => {
    if (!alive.current || tokenRef.current !== token) return;
    const request = ++enrollmentRequest.current;
    const isCurrent = () => alive.current && tokenRef.current === token && request === enrollmentRequest.current;
    if (selectedCourseRef.current !== courseId) {
      contextEpoch.current += 1;
      setIssuedNoEmailAccess(null);
      setAccessLinks([]);
    }
    selectedCourseRef.current = courseId;
    setSelectedCourse(courseId);
    if (!preserveSelection) setSelectedUsers(new Set());
    setEnrollments([]);
    setAccessStates({});
    setStatusFilter('all'); // сброс при смене курса
    if (!token || !courseId) { setEnrollmentReadState('idle'); return; }
    setEnrollmentReadState('loading');
    try {
    const res = await fetch(`${API_URL}/v1/courses/${courseId}/enrollments`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!isCurrent()) return;
    if (!res.ok) throw new Error('enrollment_read_failed');
      const items = await res.json() as Enrollment[];
      if (!isCurrent()) return;
      setEnrollments(items);
      if (!assignmentCommand.current) {
        setSelectedUsers((current) => new Set([...current].filter((id) => !items.some((item) => item.user_id === id))));
      }
      setEnrollmentReadState('ready');
      const noEmail = items.filter((item) => !users.find((user) => user.id === item.user_id)?.email);
      const states = await Promise.all(noEmail.map(async (item) => {
        try {
          const response = await fetch(`${API_URL}/v1/courses/enrollments/${item.id}/access`, {
            headers: { Authorization: `Bearer ${token}` },
          });
          return response.ok ? await response.json() as EnrollmentAccess : null;
        } catch {
          return null;
        }
      }));
      if (isCurrent()) setAccessStates(Object.fromEntries(states.filter(Boolean).map((state) => [state!.enrollment_id, state!] as const)));
    } catch {
      if (isCurrent()) setEnrollmentReadState('error');
    }
  }, [API_URL, token, users]);

  const fetchEnrollmentsRef = useRef(fetchEnrollments);
  fetchEnrollmentsRef.current = fetchEnrollments;

  const enrollmentToken = useRef(token);
  useEffect(() => {
    const previous = enrollmentToken.current;
    enrollmentToken.current = token;
    if (previous && token && previous !== token && selectedCourseRef.current) {
      void fetchEnrollments(selectedCourseRef.current, true);
    }
  }, [token, fetchEnrollments]);

  useEffect(() => {
    if (loading || preselectionApplied.current) return;
    const courseId = searchParams.get('courseId') || searchParams.get('course_id') || searchParams.get('course');
    const legacyUser = searchParams.get('employeeId') || searchParams.get('user');
    const explicitUsers = searchParams.getAll('user_id');
    const userIds = [...new Set(explicitUsers.length ? explicitUsers : legacyUser ? [legacyUser] : [])].slice(0, 50);
    // Do not mark contextual preselection complete until every referenced
    // entity is present. Fetch effects can commit their collections in
    // separate renders, and an early ref flip would strand an empty picker.
    if (courseId && !courses.some((course) => course.id === courseId)) {
      if (invalidCourseSelection === courseId || contextCourseError === courseId) return;
      // The catalogue is deliberately bounded. Verify a deep-linked course through
      // the existing tenant-scoped exact read before declaring it unavailable.
      let cancelled = false;
      void fetch(`${API_URL}/v1/courses/${encodeURIComponent(courseId)}`, { headers: { Authorization: `Bearer ${token}` } })
        .then(async (response) => {
          if (cancelled) return;
          if (!response.ok) {
            if (response.status === 401 || response.status === 403 || response.status === 429 || response.status >= 500) {
              setContextCourseError(courseId);
              return;
            }
            setInvalidCourseSelection(courseId); setAssignmentMode('compose'); return;
          }
          const course = await response.json() as Course;
          if (cancelled) return;
          if (course.status !== 'published') { setInvalidCourseSelection(courseId); setAssignmentMode('compose'); return; }
          setContextCourseError(null);
          setCourses((current) => current.some((item) => item.id === course.id) ? current : [...current, course]);
        })
        .catch(() => { if (!cancelled) setContextCourseError(courseId); });
      return () => { cancelled = true; };
    }
    if (courseId && courses.some((course) => course.id === courseId)) {
      setInvalidCourseSelection(null);
      if (searchParams.get('enrollment_id')) setAssignmentMode('manage');
      void fetchEnrollments(courseId);
    }
    if (userIds.some((id) => !users.some((user) => user.id === id))) {
      if (rosterReadState !== 'ready') return;
      if (contextRecipientResolution === 'loading' || contextRecipientResolution === 'unavailable' || contextRecipientResolution === 'error') return;
      const request = ++contextualRecipientRequest.current;
      const expectedToken = token;
      const isRecipientRequestCurrent = () => alive.current && tokenRef.current === expectedToken
        && contextualRecipientRequest.current === request;
      setContextRecipientResolution('loading');
      const params = new URLSearchParams({ per_page: '50', role: 'student', is_active: 'true' });
      userIds.forEach((userId) => params.append('user_ids', userId));
      void fetch(`${API_URL}/v1/users?${params.toString()}`, { headers: { Authorization: `Bearer ${token}` } })
        .then(async (response) => {
          if (!isRecipientRequestCurrent()) return;
          if (!response.ok) { setContextRecipientResolution('error'); return; }
          const data = await response.json() as { users?: User[] };
          if (!isRecipientRequestCurrent()) return;
          const exactUsers = Array.isArray(data.users) ? data.users : [];
          setUsers((current) => [...current, ...exactUsers.filter((candidate) => !current.some((user) => user.id === candidate.id))]);
          setContextRecipientResolution(exactUsers.length === userIds.length ? 'idle' : 'unavailable');
        })
        .catch(() => { if (isRecipientRequestCurrent()) setContextRecipientResolution('error'); });
      return;
    } else if (contextRecipientResolution !== 'idle') {
      setContextRecipientResolution('idle');
    }
    if (userIds.length && userIds.every((id) => users.some((user) => user.id === id))) {
      setSelectedUsers(new Set(userIds));
      const user = userIds.length === 1 ? users.find((item) => item.id === userIds[0]) : undefined;
      setUserSearch(user ? `${user.first_name} ${user.last_name}`.trim() : '');
    }
    preselectionApplied.current = true;
  }, [API_URL, contextCourseError, contextCourseLookupAttempt, contextRecipientLookupAttempt, contextRecipientResolution, courses, fetchEnrollments, invalidCourseSelection, loading, rosterReadState, searchParams, token, users]);

  const handleEnroll = async () => {
    if (!selectedCourse || selectedUsers.size === 0 || enrolling || displayedReceipt || assignmentCommand.current
      || enrollmentReadState !== 'ready' || !alive.current || !canManageAssignments || !token) return;
    const persisted = readAssignmentReceipt(receiptKey);
    if (persisted) {
      setAssignmentResult({ key: receiptKey, value: persisted });
      void fetchEnrollments(selectedCourse, true);
      return;
    }
    const selected = selectedRecipients;
    const course = courses.find((item) => item.id === selectedCourse);
    if (!course || course.status !== 'published' || selected.length !== selectedUsers.size
      || selected.some((user) => user.role !== 'student')
      || enrollments.some((item) => item.course_id === selectedCourse && selectedUsers.has(item.user_id))) {
      toast.error(m.invalidSelection);
      return;
    }
    const confirmedSelection = selectionIdentity;
    const confirmedEpoch = contextEpoch.current;
    const confirmedAuthEpoch = getAuthSessionEpoch();
    const commandIsCurrent = () => alive.current && selectionIdentityRef.current === confirmedSelection
      && contextEpoch.current === confirmedEpoch && getAuthSessionEpoch() === confirmedAuthEpoch;
    const withoutAccess = selected.filter((user) => user.has_login_access === false);
    const personalLink = deliveryMode === 'personal_link';
    if (emailBlocked) {
      toast.error(t('courseAssignments.validation.missingEmail'), {
        description: t('courseAssignments.validation.missingEmailHint'),
      });
      return;
    }
    if (personalLink && selectedUsers.size !== 1) {
      toast.info(t('courseAssignments.validation.singlePersonalLink'), {
        description: t('courseAssignments.validation.singlePersonalLinkHint'),
      });
      return;
    }
    if (personalLink && dueAt && !Number.isFinite(new Date(dueAt).getTime())) {
      toast.error(m.invalidDate);
      return;
    }
    const dueAtIso = personalLink && dueAt ? new Date(dueAt).toISOString() : null;
    assignmentCommand.current = true;
    const ok = await confirm({
      title: t('courseAssignments.confirm.assignTitle'),
      message: [
        `${course?.title || t('courseAssignments.fallback.selectedCourse')} ${t('courseAssignments.confirm.willBeAssigned')}. ${t('courseAssignments.confirm.selected')}: ${tp('common.counts.learner', selected.length)}.`,
        `${t('courseAssignments.ui.learners')} — ${recipientNames.slice(0, 5).join(', ')}${recipientNames.length > 5 ? ` (+${recipientNames.length - 5})` : ''}.`,
        `${t('courseAssignments.ui.deliveryLegend')} — ${deliveryLabel}.`,
        personalLink
          ? t('courseAssignments.confirm.personalLinkCreated')
          : withoutAccess.length > 0
          ? `${t('courseAssignments.confirm.activationLinksPrepared')}: ${tp('common.counts.learner', withoutAccess.length)}.`
          : '',
      ].filter(Boolean).join(' '),
      variant: 'info',
      confirmLabel: t('courseAssignments.actions.assign'),
    }).catch(() => false);
    if (!ok) { assignmentCommand.current = false; return; }
    if (!commandIsCurrent() || tokenRef.current !== token) {
      assignmentCommand.current = false;
      if (!alive.current) return;
      toast.error(m.selectionChanged);
      return;
    }
    const newerReceipt = readAssignmentReceipt(receiptKey);
    if (newerReceipt) {
      assignmentCommand.current = false;
      setAssignmentResult({ key: receiptKey, value: newerReceipt });
      void fetchEnrollments(selectedCourse, true);
      return;
    }
    const receipt: AssignmentReceipt = {
      userIds: selected.map(user => user.id), createdUserIds: [], personalLink, response: 'waiting',
    };
    const record = (value: AssignmentReceipt) => {
      writeWorkspaceValue(receiptKey, value);
      if (alive.current && contextEpoch.current === confirmedEpoch && getAuthSessionEpoch() === confirmedAuthEpoch) {
        setAssignmentResult({ key: receiptKey, value });
      }
    };
    record(receipt);
    setEnrolling(true);
    try {
      if (personalLink) {
        const selectedUserId = Array.from(selectedUsers)[0];
        const linkExpiresAt = new Date(Date.now() + linkValidityDays * 24 * 60 * 60 * 1000).toISOString();
        const response = await fetch(`${API_URL}/v1/courses/${selectedCourse}/personal-link-enrollment`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            user_id: selectedUserId,
            link_expires_at: linkExpiresAt,
            completion_window_minutes: completionWindowMinutes,
            due_at: dueAtIso,
          }),
        });
        if (!response.ok) {
          const error = await response.json().catch(() => ({}));
          throw new Error(error?.detail || t('courseAssignments.errors.createPersonalAccess'));
        }
        const credential = await response.json() as NoEmailAccessIssue;
        if (!credential.enrollment_id) throw new Error('assignment_outcome_unknown');
        record({ ...receipt, response: 'received', createdUserIds: [selectedUserId] });
        if (!commandIsCurrent()) return;
        const learner = usersById.get(selectedUserId);
        setIssuedNoEmailAccess({
          ...credential,
          learner_name: learner ? `${learner.first_name} ${learner.last_name}`.trim() : selectedUserId,
        });
        toast.success(t('courseAssignments.success.personalLinkReady'));
        setSelectedUsers(new Set());
        await fetchEnrollmentsRef.current(selectedCourse);
        if (commandIsCurrent()) setAssignmentMode('manage');
        return;
      }
      const res = await fetch(`${API_URL}/v1/courses/${selectedCourse}/enrollments`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          user_ids: Array.from(selectedUsers),
          delivery_mode: deliveryMode,
          completion_window_minutes: personalLink ? completionWindowMinutes : null,
          due_at: dueAtIso,
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err?.detail || 'Assignment failed');
      }
      const created = await res.json() as Enrollment[];
      if (!Array.isArray(created)) throw new Error('assignment_outcome_unknown');
      record({ ...receipt, response: 'received', createdUserIds: created
        .filter(item => item.course_id === selectedCourse && receipt.userIds.includes(item.user_id))
        .map(item => item.user_id) });
      if (!commandIsCurrent()) return;
      if (created.length > 0) {
        toast.success(`${t('courseAssignments.success.assigned')}: ${tp('common.counts.learner', created.length)}`);
      } else {
        toast.info(t('courseAssignments.info.noNewAssignments'));
      }

      if (!personalLink && withoutAccess.length > 0) {
        toast.info(t('courseAssignments.info.accessSetupAfterSave'));
      }
      setSelectedUsers(new Set());
      await fetchEnrollmentsRef.current(selectedCourse);
      if (commandIsCurrent()) setAssignmentMode('manage');
    } catch {
      record({ ...receipt, response: 'uncertain' });
      if (alive.current && contextEpoch.current === confirmedEpoch && getAuthSessionEpoch() === confirmedAuthEpoch) {
        setSelectedUsers(new Set());
        await fetchEnrollmentsRef.current(selectedCourse);
      }
    } finally {
      assignmentCommand.current = false;
      if (alive.current) setEnrolling(false);
    }
  };

  const handleUnenroll = async (enrollment: Enrollment) => {
    const scopeCurrent = captureCurrentAction();
    const isCurrent = () => scopeCurrent() && enrollment.course_id === selectedCourse;
    if (!isCurrent()) return;
    const sourceInfo = getAssignmentSourceInfo(enrollment.source);
    if (sourceInfo.managedByRule) {
      toast.info(t(sourceInfo.labelKey), {
        description: t(sourceInfo.descriptionKey),
      });
      return;
    }
    const ok = await confirm({
      title: t('dialogs.confirmUnenrollUser'),
      variant: 'danger',
      confirmLabel: t('dialogs.delete'),
    });
    if (!ok || !isCurrent()) return;
    try {
      const res = await fetch(`${API_URL}/v1/courses/enrollments/${enrollment.id}`, {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!isCurrent()) return;
      if (!res.ok) throw new Error('Unenroll failed');
      toast.success(t('toast.courseDeleted'));
      fetchEnrollments(selectedCourse);
    } catch (err: any) {
      if (isCurrent()) toast.error(t('common.saveFailed'), { description: err?.message });
    }
  };

  const repeatEnrollment = async (enrollment: Enrollment) => {
    const scopeCurrent = captureCurrentAction();
    const isCurrent = () => scopeCurrent() && enrollment.course_id === selectedCourse;
    const reason = (repeatReasons[enrollment.id] || '').trim();
    if (!reason || !isCurrent() || enrollment.source !== 'manual') return;
    setRepeating(true);
    try {
      const response = await fetch(`${API_URL}/v1/courses/${selectedCourse}/reassignments`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({
          user_id: enrollment.user_id,
          previous_enrollment_id: enrollment.id,
          reason,
        }),
      });
      if (!isCurrent()) return;
      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error?.message || error?.detail || t('courseAssignments.repeat.failed'));
      }
      const result = await response.json() as ReassignmentResult;
      if (!isCurrent()) return;
      setIssuedNoEmailAccess(null);
      if (result.delivery_mode === 'personal_link' && result.personal_access) {
        const learner = users.find((item) => item.id === enrollment.user_id);
        setIssuedNoEmailAccess({
          ...result.personal_access,
          learner_name: learner
            ? `${learner.first_name} ${learner.last_name}`.trim()
            : enrollment.user_id,
        });
      }
      toast.success(t('courseAssignments.repeat.success'));
      setRepeatTarget(null);
      setRepeatReasons((current) => ({ ...current, [enrollment.id]: '' }));
      await fetchEnrollments(selectedCourse);
    } catch (error: any) {
      if (isCurrent()) toast.error(t('courseAssignments.repeat.failed'), { description: error?.message });
    } finally {
      if (alive.current) setRepeating(false);
    }
  };

  const toggleUser = (userId: string) => {
    contextEpoch.current += 1;
    setSelectedUsers((prev) => {
      const next = new Set(prev);
      if (next.has(userId)) next.delete(userId);
      else next.add(userId);
      return next;
    });
  };

  // ── derived state (фильтрация) ─────────────────────────

  // Курсы для левого picker'а — фильтруем по courseSearch.
  const filteredCourses = useMemo(
    () => courses.filter((c) => matchesCourseQuery(c, courseSearch)),
    [courses, courseSearch],
  );

  // Карта user.id → user для O(1) lookup'а в enrollment table.
  const usersById = useMemo(() => {
    const m = new Map<string, User>();
    for (const u of users) m.set(u.id, u);
    return m;
  }, [users]);

  const normalizedUserSearch = userSearch.trim();
  const searchedEnrollments = useMemo(() => {
    if (!normalizedUserSearch) return enrollments;
    return enrollments.filter((enrollment) => {
      const employee = usersById.get(enrollment.user_id);
      return employee && matchesUserQuery(employee, normalizedUserSearch);
    });
  }, [enrollments, normalizedUserSearch, usersById]);
  const filteredEnrollments = searchedEnrollments.filter((enrollment) =>
    (!enrollmentFocus || enrollment.id === enrollmentFocus) &&
    (statusFilter === 'all' || enrollment.status === statusFilter));
  const alreadyAssignedMatches = selectedCourse && enrollmentReadState === 'ready' && normalizedUserSearch
    ? searchedEnrollments : [];

  // Сотрудники для правой колонки — фильтруем по userSearch.
  // Исключаем тех, кто уже записан на выбранный курс (чтобы не было дублей).
  const enrolledUserIds = useMemo(() => {
    return new Set(enrollments.map((e) => e.user_id));
  }, [enrollments]);
  const audience = audienceCatalog?.token === token ? audienceCatalog : undefined;
  const activeGroup = groupMembers?.token === token && groupMembers?.id === groupFilter ? groupMembers : undefined;
  const audiencePending = (selectedCourse && (enrollmentReadState !== 'ready' || rosterReadState === 'loading')) || (groupFilter && !activeGroup?.users);
  const availableUsers = useMemo(() => {
    if (!selectedCourse || enrollmentReadState !== 'ready' || rosterReadState !== 'ready') return [];
    return users.filter(
      (u) => u.role === 'student'
        && (!positionFilter || u.position_id === positionFilter)
        && (!groupFilter || activeGroup?.users?.has(u.id))
        && matchesUserQuery(u, userSearch) && !enrolledUserIds.has(u.id),
    );
  }, [users, userSearch, enrolledUserIds, selectedCourse, enrollmentReadState, rosterReadState, positionFilter, groupFilter, activeGroup]);
  const eligibleUsers = useMemo(() => {
    if (!selectedCourse || enrollmentReadState !== 'ready' || rosterReadState !== 'ready') return [];
    return users.filter((u) => u.role === 'student'
      && (!positionFilter || u.position_id === positionFilter)
      && (!groupFilter || activeGroup?.users?.has(u.id))
      && matchesUserQuery(u, userSearch));
  }, [users, userSearch, selectedCourse, enrollmentReadState, rosterReadState, positionFilter, groupFilter, activeGroup]);
  const audienceEmptyReason = !selectedCourse || enrollmentReadState !== 'ready' || rosterReadState !== 'ready' || availableUsers.length > 0 ? null
    : eligibleUsers.length > 0 ? 'assigned' as const
      : (positionFilter || groupFilter || userSearch) ? 'filtered' as const : 'none' as const;

  const copyAccessLink = async (url: string, isCurrent = captureCurrentAction()) => {
    if (!isCurrent()) return;
    await navigator.clipboard.writeText(url);
    if (isCurrent()) toast.success(t('courseAssignments.success.accessLinkCopied'));
  };

  const handleAssignmentAccess = async (enrollment: Enrollment, learner?: User) => {
    const scopeCurrent = captureCurrentAction();
    const isCurrent = () => scopeCurrent() && enrollment.course_id === selectedCourse;
    if (!isCurrent()) return;
    const response = await fetch(`${API_URL}/v1/courses/enrollments/${enrollment.id}/access`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!isCurrent()) return;
    if (!response.ok) {
      toast.error(t('courseAssignments.errors.accessState'));
      return;
    }
    const access = await response.json() as EnrollmentAccess;
    if (!isCurrent()) return;
    if (access.access_kind === 'access_without_email' || access.access_kind === 'personal_link') {
      if (access.state === 'available') {
        const approved = await confirm({
          title: t('courseAssignments.confirm.reissueTitle'),
          message: t('courseAssignments.confirm.reissueMessage'),
          variant: 'danger',
          confirmLabel: t('courseAssignments.actions.reissue'),
        });
        if (!approved || !isCurrent()) return;
      }
      const issued = await fetch(`${API_URL}/v1/courses/enrollments/${enrollment.id}/access-link`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ delivery_mode: 'personal_link' }),
      });
      if (!isCurrent()) return;
      if (!issued.ok) {
        toast.error(t('courseAssignments.errors.preparePersonalAccess'));
        return;
      }
      const credential = await issued.json() as NoEmailAccessIssue;
      if (!isCurrent()) return;
      setAccessStates((current) => ({ ...current, [enrollment.id]: {
        enrollment_id: enrollment.id, user_id: enrollment.user_id,
        access_kind: access.access_kind, state: 'available', access_url: null,
        expires_at: credential.expires_at, message: t('courseAssignments.access.secureActive'),
      } }));
      setIssuedNoEmailAccess({
        ...credential,
        learner_name: learner ? `${learner.first_name} ${learner.last_name}`.trim() : enrollment.user_id,
      });
      return;
    }
    if (access.access_url) {
      await copyAccessLink(access.access_url, isCurrent);
      return;
    }
    if (!learner) return;
    const invitationRes = await fetch(`${API_URL}/v1/users/${learner.id}/invitation-link`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!isCurrent()) return;
    if (!invitationRes.ok) {
      const error = await invitationRes.json().catch(() => ({}));
      if (!isCurrent()) return;
      toast.error(t('courseAssignments.errors.prepareActivation'), { description: error?.detail });
      return;
    }
    const invitation = await invitationRes.json() as AccessLink;
    if (!isCurrent()) return;
    setAccessLinks([invitation]);
    toast.success(t('courseAssignments.success.activationReady'));
  };

  const handleRevokeAssignmentAccess = async (enrollment: Enrollment, learner?: User) => {
    const scopeCurrent = captureCurrentAction();
    const isCurrent = () => scopeCurrent() && enrollment.course_id === selectedCourse;
    if (!isCurrent()) return;
    const approved = await confirm({
      title: t('courseAssignments.confirm.revokeTitle'),
      message: `${t('courseAssignments.confirm.revokeMessagePrefix')} ${learner ? `${learner.first_name} ${learner.last_name}`.trim() : t('courseAssignments.fallback.employee')} ${t('courseAssignments.confirm.revokeMessageSuffix')}`,
      variant: 'danger',
      confirmLabel: t('courseAssignments.actions.revokeAccess'),
    });
    if (!approved || !isCurrent()) return;
    const response = await fetch(`${API_URL}/v1/courses/enrollments/${enrollment.id}/access-policy/revoke`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify({ reason: 'revoked_from_assignments_ui' }),
    });
    if (!isCurrent()) return;
    if (!response.ok) {
      toast.error(t('courseAssignments.errors.revokeAccess'));
      return;
    }
    setAccessStates((current) => ({
      ...current,
      [enrollment.id]: {
        ...(current[enrollment.id] || {
          enrollment_id: enrollment.id,
          user_id: enrollment.user_id,
          access_kind: 'personal_link',
          access_url: null,
          message: '',
        }),
        state: 'revoked',
        expires_at: null,
        message: t('courseAssignments.access.revoked'),
      },
    }));
    setIssuedNoEmailAccess((current) => current?.enrollment_id === enrollment.id ? null : current);
    toast.success(t('courseAssignments.success.personalAccessRevoked'));
  };

  const resendNotification = async (enrollment: Enrollment) => {
    const scopeCurrent = captureCurrentAction();
    const isCurrent = () => scopeCurrent() && enrollment.course_id === selectedCourse;
    if (!isCurrent()) return;
    const response = await fetch(`${API_URL}/v1/courses/enrollments/${enrollment.id}/notification/resend`, {
      method: 'POST', headers: { Authorization: `Bearer ${token}` },
    });
    if (!isCurrent()) return;
    if (!response.ok) {
      toast.error(t('courseAssignments.errors.resendNotification'));
      return;
    }
    toast.success(t('courseAssignments.success.notificationResent'));
    await fetchEnrollments(selectedCourse);
  };

  const createRecurringRule = async () => {
    const isCurrent = () => alive.current && Boolean(token) && tokenRef.current === token;
    if (!recurringCourseId || !recurringUserId || !isCurrent()) return;
    setSavingRule(true);
    try {
      const response = await fetch(`${API_URL}/v1/learning-cycles`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          course_id: recurringCourseId,
          user_id: recurringUserId,
          cadence_days: cadenceDays,
          due_days: dueDays,
        }),
      });
      if (!isCurrent()) return;
      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        if (!isCurrent()) return;
        throw new Error(error?.detail || t('courseAssignments.errors.saveRule'));
      }
      toast.success(t('courseAssignments.success.ruleDraftSaved'));
      await fetchRecurringRules();
    } catch (error: any) {
      if (isCurrent()) toast.error(t('courseAssignments.errors.saveRule'), { description: error?.message });
    } finally {
      if (alive.current) setSavingRule(false);
    }
  };

  const deactivateRecurringRule = async (ruleId: string) => {
    const isCurrent = () => alive.current && Boolean(token) && tokenRef.current === token;
    if (!isCurrent()) return;
    const response = await fetch(`${API_URL}/v1/learning-cycles/${ruleId}/deactivate`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!isCurrent()) return;
    if (response.ok) await fetchRecurringRules();
    else toast.error(t('courseAssignments.errors.stopRule'));
  };

  const reminderDraftFor = (rule: RecurringLearningRule): ReminderDraft => (
    reminderDrafts[rule.id] ?? {
      enabled: rule.reminder_enabled ?? false,
      daysBeforeDue: String(rule.reminder_days_before_due ?? 1),
    }
  );

  const updateReminderDraft = (rule: RecurringLearningRule, update: Partial<ReminderDraft>) => {
    setReminderDrafts((current) => ({
      ...current,
      [rule.id]: { ...reminderDraftFor(rule), ...update },
    }));
  };

  const saveReminderSettings = async (rule: RecurringLearningRule) => {
    const draft = reminderDraftFor(rule);
    const daysBeforeDue = Number(draft.daysBeforeDue);
    if (!Number.isInteger(daysBeforeDue) || daysBeforeDue < 1 || daysBeforeDue > 30) {
      toast.error(t('courseAssignments.validation.reminderDays'));
      return;
    }
    if (savingReminderRuleIds.has(rule.id)) return;

    const requestToken = token;
    const requestEpoch = reminderRequestEpoch.current;
    const isCurrentRequest = () => reminderAuthTokenRef.current === requestToken
      && reminderRequestEpoch.current === requestEpoch;
    setSavingReminderRuleIds((current) => new Set(current).add(rule.id));
    try {
      const response = await fetch(`${API_URL}/v1/learning-cycles/${rule.id}`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          reminder_enabled: draft.enabled,
          reminder_days_before_due: daysBeforeDue,
        }),
      });
      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error?.detail || t('courseAssignments.errors.saveReminderSettings'));
      }
      const saved = await response.json() as RecurringLearningRule;
      if (!isCurrentRequest()) return;
      setRecurringRules((current) => current.map((item) => item.id === rule.id ? saved : item));
      setReminderDrafts((current) => {
        const { [rule.id]: _savedDraft, ...remaining } = current;
        return remaining;
      });
      toast.success(t('courseAssignments.success.reminderSettingsSaved'));
    } catch (error: any) {
      if (isCurrentRequest()) {
        toast.error(t('courseAssignments.errors.saveReminderSettings'), { description: error?.message });
      }
    } finally {
      if (isCurrentRequest()) {
        setSavingReminderRuleIds((current) => {
          const next = new Set(current);
          next.delete(rule.id);
          return next;
        });
      }
    }
  };

  const loadReminderHistory = async (ruleId: string) => {
    reminderHistoryControllers.current[ruleId]?.abort();
    const controller = new AbortController();
    const requestToken = token;
    reminderHistoryControllers.current[ruleId] = controller;
    setReminderHistories((current) => ({ ...current, [ruleId]: { state: 'loading' } }));
    try {
      const response = await fetch(`${API_URL}/v1/learning-cycles/${ruleId}/reminders`, {
        headers: { Authorization: `Bearer ${token}` },
        signal: controller.signal,
      });
      if (!response.ok) throw new Error('Reminder history request failed');
      const items = await response.json() as ReminderStatus[];
      if (!controller.signal.aborted && reminderAuthTokenRef.current === requestToken) {
        setReminderHistories((current) => ({ ...current, [ruleId]: { state: 'loaded', items } }));
      }
    } catch (error) {
      if ((error as Error).name !== 'AbortError' && !controller.signal.aborted && reminderAuthTokenRef.current === requestToken) {
        setReminderHistories((current) => ({ ...current, [ruleId]: { state: 'error' } }));
      }
    }
  };

  const activateRecurringRule = async (ruleId: string) => {
    const isCurrent = () => alive.current && Boolean(token) && tokenRef.current === token;
    if (!isCurrent()) return;
    const response = await fetch(`${API_URL}/v1/learning-cycles/${ruleId}/activate`, {
      method: 'POST', headers: { Authorization: `Bearer ${token}` },
    });
    if (!isCurrent()) return;
    if (response.ok) {
      toast.success(t('courseAssignments.success.ruleStarted'));
      await fetchRecurringRules();
    } else {
      const error = await response.json().catch(() => ({}));
      if (!isCurrent()) return;
      toast.error(t('courseAssignments.errors.startRule'), { description: error?.detail });
    }
  };

  // ── render ────────────────────────────────────────────

  if (!canManageAssignments) {
    return (
      <WorkspacePage id="assignments" title={t('courseAssignments.accessDenied.title')}>
        <WorkspacePanel>
          <p className="text-sm text-muted-foreground">
            {t('courseAssignments.accessDenied.description')}
          </p>
        </WorkspacePanel>
      </WorkspacePage>
    );
  }

  const renderEnrollment = (e: Enrollment, asPanel = false) => {
    const Row = asPanel ? 'div' : 'tr';
    const Cell = asPanel ? 'div' : 'td';
    const u = usersById.get(e.user_id);
    const sourceInfo = getAssignmentSourceInfo(e.source);
    return (
      <Row key={e.id} className={asPanel ? 'grid min-w-0 gap-2 p-4 sm:grid-cols-2' : 'border-t align-top'}>
        <Cell className="p-2 align-top text-sm [overflow-wrap:anywhere]">
                {asPanel && <p className="text-xs font-semibold text-muted-foreground">{t('users.name')}</p>}
          {u ? (
            <>
              <div className="flex min-h-9 items-center font-medium leading-5">
                {u.first_name} {u.last_name}
              </div>
              {u.position_name && (
                <div className="text-xs text-muted-foreground">
                  {u.position_name}
                  {u.personnel_number &&
                    ` · ${u.personnel_number}`}
                </div>
              )}
            </>
          ) : (
            <span className="text-muted-foreground">
              {e.user_id} ({t('courseAssignments.ui.missingUser')})
            </span>
          )}
        </Cell>
        <Cell className="p-2 align-top [overflow-wrap:anywhere]">
                {asPanel && <p className="text-xs font-semibold text-muted-foreground">{t('courses.status')}</p>}
          <span data-testid="assignment-primary-line" className="flex min-h-9 items-center text-sm leading-5">
            <Badge
              className="text-sm font-normal leading-5"
              variant={STATUS_BADGE_VARIANT[e.status] || 'outline'}
            >
              {translatedLabel(STATUS_LABEL_KEYS, e.status)}
            </Badge>
          </span>
        </Cell>
        <Cell className="p-2 align-top [overflow-wrap:anywhere]">
                {asPanel && <p className="text-xs font-semibold text-muted-foreground">{t('courseAssignments.ui.source')}</p>}
          <span data-testid="assignment-primary-line" className="flex min-h-9 items-center text-sm leading-5" title={t(sourceInfo.descriptionKey)}>
            <Badge className="text-sm font-normal leading-5" variant={sourceInfo.managedByRule ? 'secondary' : 'outline'}>
              {t(sourceInfo.labelKey)}
            </Badge>
          </span>
          <p className="mt-1 max-w-56 text-xs text-muted-foreground">
            {t(sourceInfo.descriptionKey)}
          </p>
        </Cell>
        <Cell className="p-2 align-top [overflow-wrap:anywhere]">
                {asPanel && <p className="text-xs font-semibold text-muted-foreground">{t('courseAssignments.ui.access')}</p>}
          <div data-testid="assignment-primary-line" className="flex min-h-9 flex-wrap items-center gap-2 text-sm leading-5">
            {e.status !== 'completed' && (
              <Button
                className="h-9 whitespace-nowrap text-sm leading-5"
                variant="outline"
                size="sm"
                onClick={() => void handleAssignmentAccess(e, u)}
              >
                {u && !u.email
                  ? accessStates[e.id]?.state === 'available' ? t('courseAssignments.ui.reissueAccess') : t('courseAssignments.ui.createAccess')
                  : t('courseAssignments.ui.getLink')}
              </Button>
            )}
            {u && !u.email && accessStates[e.id]?.state === 'available' && (
              <Button
                className="h-9 whitespace-nowrap text-sm leading-5"
                variant="outline"
                size="sm"
                onClick={() => void handleRevokeAssignmentAccess(e, u)}
              >
                {t('courseAssignments.actions.revokeAccess')}
              </Button>
            )}
            {e.status === 'completed' && accessStates[e.id]?.state !== 'available' && (
              <span className="text-xs text-muted-foreground">{t('courseAssignments.access.revoked')}</span>
            )}
          </div>
          {u && !u.email && accessStates[e.id]?.state === 'available' && accessStates[e.id]?.expires_at && (
            <p className="mt-1 text-xs text-muted-foreground">
              {t('courseAssignments.ui.activeUntil')} {new Date(accessStates[e.id].expires_at!).toLocaleString()}
            </p>
          )}
        </Cell>
        <Cell className="p-2 align-top [overflow-wrap:anywhere]">
                {asPanel && <p className="text-xs font-semibold text-muted-foreground">{t('courseAssignments.ui.notification')}</p>}
          {e.notification_status ? (
            <div className="space-y-1">
              <span data-testid="assignment-primary-line" className="flex min-h-9 items-center text-sm leading-5">
                <Badge className="text-sm font-normal leading-5" variant={e.notification_status === 'delivered' ? 'default' : e.notification_status === 'dead' ? 'outline' : 'secondary'}>
                  {translatedLabel(NOTIFICATION_STATUS_LABEL_KEYS, e.notification_status)}
                </Badge>
              </span>
              {e.notification_error && <p className="text-xs text-muted-foreground">{e.notification_error}</p>}
              <Button variant="outline" size="sm" onClick={() => void resendNotification(e)}>{t('courseAssignments.ui.resend')}</Button>
            </div>
          ) : <span data-testid="assignment-primary-line" className="flex min-h-9 items-center text-sm leading-5 text-muted-foreground">{t('courseAssignments.ui.notRequired')}</span>}
          {asPanel && <div className="space-y-1" key={e.id}>
            <TelegramLearnerStatus learnerId={e.user_id} />
            <TelegramAssignmentStatus enrollmentId={e.id} />
          </div>}
        </Cell>
        <Cell className="p-2 align-top [overflow-wrap:anywhere]">
                {asPanel && <p className="text-xs font-semibold text-muted-foreground">{t('courseAssignments.ui.action')}</p>}
          <Button
            data-testid="assignment-primary-line"
            className="h-9 whitespace-nowrap text-sm leading-5"
            variant="outline"
            size="sm"
            onClick={() => handleUnenroll(e)}
            disabled={sourceInfo.managedByRule}
          >
            {sourceInfo.managedByRule ? t('assignmentSources.managedByRule') : t('common.delete')}
          </Button>
          {canManageAssignments && e.source === 'manual' && e.status !== 'cancelled' && e.status !== 'superseded' && (
            <div className="mt-2 space-y-2">
              {repeatTarget === e.id ? (
                <>
                  <label className="block text-xs" htmlFor={`repeat-reason-${e.id}`}>{t('courseAssignments.repeat.reason')}</label>
                  <Input id={`repeat-reason-${e.id}`} value={repeatReasons[e.id] || ''} onChange={(event) => setRepeatReasons((current) => ({ ...current, [e.id]: event.target.value}))} />
                  <p className="text-xs text-muted-foreground">{t('courseAssignments.repeat.historyPreserved')}</p>
                  <Button size="sm" disabled={!repeatReasons[e.id]?.trim() || repeating} onClick={() => void repeatEnrollment(e)}>{t('courseAssignments.repeat.confirm')}</Button>
                </>
              ) : <Button variant="outline" size="sm" onClick={() => setRepeatTarget(e.id)}>{t('courseAssignments.repeat.action')}</Button>}
            </div>
          )}
        </Cell>
      </Row>
    );
  };

  if (loading) return <WorkspacePage id="assignments" title={t('courseAssignments.title')}><p role="status">{t('common.loading')}</p></WorkspacePage>;

  return (
    <WorkspacePage id="assignments" title={t('courseAssignments.title')} icon={<Users />} actions={<>
      {searchParams.get('courseId') === selectedCourse && selectedCourse && courses.some(course => course.id === selectedCourse) && <>
        <Link className={buttonVariants({ variant: 'outline' })}
          href={courseEditorHref(selectedCourse, { generationJob })}>{journeyCopy[lang].course}</Link>
        {generationJob && <Link className={buttonVariants({ variant: 'outline' })}
          href={generationJobHref(generationJob)}>{journeyCopy[lang].job}</Link>}
      </>}
      <Link className={buttonVariants({ variant: 'outline' })} href="/cohorts">{audienceLabel.groups}</Link>
      <ContextualNavigation section="assignments" />
    </>}>

      {displayedReceipt && <WorkspacePanel title={resultCopy.title} bodyClassName="space-y-3" aria-label={resultCopy.title}>
        {displayedReceipt.response === 'uncertain' || (displayedReceipt.response === 'waiting' && !enrolling)
          ? <p role="status" className="text-sm text-muted-foreground">{resultCopy.noResponse}</p> : null}
        {enrollmentReadState === 'error' && <p role="alert" className="text-sm text-destructive">{resultCopy.readFailed}</p>}
        {enrollmentReadState === 'ready' && !enrolling && displayedReceipt.response !== 'received'
          && displayedReceipt.userIds.some(id => !enrollments.some(row => row.course_id === selectedCourse && row.user_id === id))
          && <p className="text-sm text-muted-foreground">{resultCopy.tryLater}</p>}
        <ul className="divide-y divide-border">
          {displayedReceipt.userIds.map(id => {
            const learner = usersById.get(id);
            const name = learner ? [learner.first_name, learner.last_name].filter(Boolean).join(' ') || learner.email : null;
            const row = enrollmentReadState === 'ready'
              ? enrollments.find(item => item.course_id === selectedCourse && item.user_id === id) : undefined;
            const label = row ? displayedReceipt.createdUserIds.includes(id) ? resultCopy.created
              : displayedReceipt.response === 'received' ? resultCopy.existing : resultCopy.confirmed
              : enrolling || enrollmentReadState === 'loading' || enrollmentReadState === 'idle'
                ? resultCopy.checking
                : enrollmentReadState === 'error' || displayedReceipt.response !== 'received'
                  ? resultCopy.uncertain : resultCopy.unassigned;
            return <li key={id} className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1 py-2 text-sm">
              <div className="min-w-0">
                <span className="font-medium">{name || learner?.personnel_number || id}</span>
                <span className="ml-2">{label}</span>
                {row && <p className="text-muted-foreground">
                  {displayedReceipt.personalLink ? resultCopy.personalLink
                    : row.notification_status ? translatedLabel(NOTIFICATION_STATUS_LABEL_KEYS, row.notification_status)
                      : resultCopy.notificationUnknown}
                  {!displayedReceipt.personalLink && learner?.has_login_access === false && <> · {resultCopy.activation}</>}
                </p>}
              </div>
              {row && <Link className="whitespace-nowrap text-primary underline"
                href={buildTrainingLogBrowserHref({ filters: { enrollment_id: row.id, course_id: row.course_id }, search: '', returnTo: journalReturnTo })}>
                {resultCopy.journal}
              </Link>}
            </li>;
          })}
        </ul>
        {displayedReceipt.personalLink && !issuedNoEmailAccess && enrollmentReadState === 'ready'
          && enrollments.some(row => row.course_id === selectedCourse && displayedReceipt.userIds.includes(row.user_id))
          && <p className="text-sm text-muted-foreground">{resultCopy.recoverLink}</p>}
        <div className="flex flex-wrap gap-2">
          <Button type="button" size="sm" variant="outline" disabled={enrolling || enrollmentReadState === 'loading'}
            onClick={() => void fetchEnrollments(selectedCourse, true)}>{resultCopy.check}</Button>
          <Button type="button" size="sm" variant="outline" disabled={enrolling || enrollmentReadState !== 'ready'}
            onClick={() => setAssignmentMode('manage')}>{audienceLabel.openAssignments}</Button>
          <Button type="button" size="sm" variant="ghost" disabled={enrolling || enrollmentReadState !== 'ready'}
            onClick={() => {
              writeWorkspaceValue(receiptKey, null);
              setAssignmentResult({ key: receiptKey, value: null });
            }}>{resultCopy.close}</Button>
        </div>
      </WorkspacePanel>}

      {accessLinks.length > 0 && (
        <WorkspacePanel className="border-primary/30" bodyClassName="space-y-3" aria-label={t('courseAssignments.ui.activationTitle')}>
            <div className="flex items-start gap-3">
              <KeyRound className="mt-0.5 h-5 w-5 shrink-0 text-primary" aria-hidden="true" />
              <div>
                <h2 className="font-semibold">{t('courseAssignments.ui.activationTitle')}</h2>
                <p className="text-sm text-muted-foreground">
                  {t('courseAssignments.ui.activationDescription')}
                </p>
              </div>
            </div>
            <div className="space-y-2">
              {accessLinks.map((item) => (
                <div key={item.email} className="flex flex-col gap-2 rounded-md border border-border bg-background p-3 sm:flex-row sm:items-center">
                  <span className="min-w-0 flex-1 truncate text-sm font-medium">{item.email}</span>
                  <Button variant="outline" size="sm" onClick={() => copyAccessLink(item.invite_url)}>
                    <Copy className="h-4 w-4" aria-hidden="true" />
                    {t('courseAssignments.ui.copyLink')}
                  </Button>
                </div>
              ))}
            </div>
        </WorkspacePanel>
      )}

      {issuedNoEmailAccess && (
        <WorkspacePanel className="border-primary/30" bodyClassName="space-y-2" aria-label={t('courseAssignments.ui.personalAccessTitle')}>
            <h2 className="font-semibold">{t('courseAssignments.ui.personalAccessTitle')}</h2>
            <p className="text-sm text-muted-foreground">
              {issuedNoEmailAccess.learner_name}. {t('courseAssignments.ui.pinNotice')}
            </p>
            <p className="break-all text-sm">{issuedNoEmailAccess.access_url}</p>
            <p className="font-mono text-lg">PIN: {issuedNoEmailAccess.temporary_pin}</p>
            <div className="flex flex-wrap gap-2">
              <Button type="button" variant="outline" size="sm" onClick={() => void copyAccessLink(issuedNoEmailAccess.access_url)}>
                <Copy className="mr-2 h-4 w-4" aria-hidden="true" />
                {t('courseAssignments.ui.copyLink')}
              </Button>
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={async () => {
                  const isCurrent = captureCurrentAction();
                  if (!isCurrent()) return;
                  await navigator.clipboard.writeText(issuedNoEmailAccess.temporary_pin);
                  if (isCurrent()) toast.success(t('courseAssignments.success.pinCopied'));
                }}
              >
                <KeyRound className="mr-2 h-4 w-4" aria-hidden="true" />
                {t('courseAssignments.ui.copyPin')}
              </Button>
            </div>
            <p className="text-xs text-muted-foreground">
              {t('courseAssignments.ui.expiresAt')} {new Date(issuedNoEmailAccess.link_expires_at || issuedNoEmailAccess.expires_at || '').toLocaleString()}.
              {issuedNoEmailAccess.completion_window_minutes
                ? t('courseAssignments.ui.completionWindow', { minutes: issuedNoEmailAccess.completion_window_minutes })
                : ''}
            </p>
        </WorkspacePanel>
      )}

      <WorkspaceToolbar aria-label={t('courses.title')} className="grid grid-cols-[minmax(0,1fr)] md:grid-cols-2">
            <div className="min-w-0 space-y-2"><h2 className="text-sm font-semibold">{t('courses.title')}</h2>
            <SearchInput
              value={courseSearch}
              onChange={setCourseSearch}
              placeholder={t('courseAssignments.ui.searchCourse')}
            />
            </div>
            <div className="min-w-0">
            <select
              aria-label={t('courseAssignments.ui.courseLabel')}
              value={selectedCourse}
              onChange={(e) => {
                setAccessLinks([]);
                setInvalidCourseSelection(null);
                setEnrollmentFocus(null);
                void fetchEnrollments(e.target.value, !selectedCourse);
              }}
              className="w-full min-w-0 max-w-full border rounded-md px-3 py-2 text-sm"
            >
              <option value="">
                {t('courses.selectCourseCount', { count: filteredCourses.length })}
              </option>
              {filteredCourses.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.title}
                </option>
              ))}
            </select>
            {courses.length > 0 && filteredCourses.length === 0 && (
              <p className="text-xs text-muted-foreground">
                {t('courseAssignments.ui.noCourses')}
              </p>
            )}
            </div>
      </WorkspaceToolbar>

      {invalidCourseSelection && (
        <div role="alert" className="rounded-lg border border-destructive/30 bg-destructive/5 p-3 text-sm">
          {lang === 'kk'
            ? 'Бұл курс қолжетімсіз немесе жарияланбаған. Басқа курсты таңдаңыз.'
            : lang === 'en'
              ? 'This course is unavailable or unpublished. Choose another course.'
              : 'Этот курс недоступен или не опубликован. Выберите другой курс.'}
        </div>
      )}
      {catalogReadState === 'error' && <div role="alert" className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-destructive/30 bg-destructive/5 p-3 text-sm">
        <span>{lang === 'kk' ? 'Курстар тізімі жүктелмеді. Тізім бос емес.' : lang === 'en' ? 'The course catalogue did not load. It is not empty.' : 'Список курсов не загрузился. Это не пустой каталог.'}</span>
        <Button type="button" variant="outline" size="sm" onClick={() => void fetchData()}>{m.retry}</Button>
      </div>}
      {contextCourseError && (
        <div role="alert" className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-destructive/30 bg-destructive/5 p-3 text-sm">
          <span>{audienceLabel.contextCourseUnavailable}</span>
          <Button type="button" variant="outline" size="sm" onClick={() => {
            setContextCourseError(null);
            setContextCourseLookupAttempt((value) => value + 1);
          }}>{m.retry}</Button>
        </div>
      )}

      <div className="flex min-w-0 flex-col gap-6">
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-card p-3" role="group" aria-label={lang === 'en' ? 'Assignment mode' : lang === 'kk' ? 'Тағайындау режимі' : 'Режим назначения'}>
          <div className="flex flex-wrap gap-2">
            <Button type="button" size="sm" variant={assignmentMode === 'compose' ? 'secondary' : 'ghost'} aria-pressed={assignmentMode === 'compose'} onClick={() => { setAssignmentMode('compose'); setEnrollmentFocus(null); }}>
              {lang === 'en' ? 'Assign' : lang === 'kk' ? 'Тағайындау' : 'Назначить'}
            </Button>
            <Button type="button" size="sm" variant={assignmentMode === 'manage' ? 'secondary' : 'ghost'} aria-pressed={assignmentMode === 'manage'} onClick={() => setAssignmentMode('manage')}>
              {lang === 'en' ? 'Current assignments' : lang === 'kk' ? 'Ағымдағы тағайындаулар' : 'Текущие назначения'}
            </Button>
          </div>
        </div>

        {assignmentMode === 'manage' && <WorkspacePanel title={t('courses.enrollments')} padded={false} bodyClassName="min-w-0 space-y-4 p-4 sm:p-6">

            {selectedCourse && (
              <>
                {enrollmentFocus && <div className="flex flex-wrap items-center justify-between gap-2 rounded-md border p-3 text-sm" role="status">
                  <span>{t('courseAssignments.ui.focusedEnrollment')}</span>
                  <Button size="sm" variant="outline" onClick={() => setEnrollmentFocus(null)}>{t('courseAssignments.ui.showAllEnrollments')}</Button>
                </div>}
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <h3 className="font-medium text-sm text-muted-foreground">
                    {t('courses.enrollments')}: {enrollmentReadState === 'ready' ? filteredEnrollments.length : '—'}
                    {filteredEnrollments.length !== enrollments.length &&
                      ` ${t('courseAssignments.ui.ofTotal', { total: enrollments.length })}`}
                  </h3>
                  {/* Status filter — backend уже вернул все,
                     фильтруем UI-сайдом потому что дешевле. */}
                  <select
                    value={statusFilter}
                    onChange={(e) =>
                      setStatusFilter(e.target.value as StatusFilter)
                    }
                    className="text-xs border rounded-md px-2 py-1"
                    aria-label={t('courseAssignments.ui.statusFilter')}
                  >
                    <option value="all">{t('courseAssignments.status.all')}</option>
                    <option value="enrolled">{t('courseAssignments.status.enrolled')}</option>
                    <option value="in_progress">{t('courseAssignments.status.inProgress')}</option>
                    <option value="completed">{t('courseAssignments.status.completed')}</option>
                  </select>
                </div>

                {canManageAssignments && enrollmentReadState === 'ready' && filteredEnrollments.length > 0 && (
                  <Button type="button" variant="outline" aria-pressed={showEnrollmentTable} onClick={() => setShowEnrollmentTable((value) => !value)}>
                    {showEnrollmentTable ? (lang === 'kk' ? 'Карточкалар' : lang === 'en' ? 'Record cards' : 'Карточки записей')
                      : (lang === 'kk' ? 'Толық кесте' : lang === 'en' ? 'Full table' : 'Полная таблица')}
                  </Button>
                )}
                {enrollments.length > 0 && (
                  <SearchInput
                    value={userSearch}
                    onChange={(value) => { setUserSearch(value); setEnrollmentFocus(null); }}
                    placeholder={t('courseAssignments.ui.searchEmployee')}
                  />
                )}

                {enrollmentReadState !== 'ready' ? <p className="text-sm text-muted-foreground">{m.enrollmentsUnknown}</p> : filteredEnrollments.length === 0 ? (
                  <WorkspaceEmpty title={enrollments.length === 0
                      ? t('courseAssignments.emptyEnrollments')
                      : t('courseAssignments.ui.noFilteredEnrollments')} />
                ) : (
                  canManageAssignments && !showEnrollmentTable ? (
                    <RecordList records={filteredEnrollments} getId={(enrollment) => enrollment.id}
                      title={(enrollment) => {
                        const employee = usersById.get(enrollment.user_id);
                        return employee ? `${employee.first_name} ${employee.last_name}` : t('courseAssignments.ui.missingUser');
                      }}
                      status={(enrollment) => translatedLabel(STATUS_LABEL_KEYS, enrollment.status)}
                      detailsLabel={t('courses.enrollments')}
                      renderDetails={(enrollment) => <>
                        {renderEnrollment(enrollment, true)}
                        <div className="border-t border-border px-5 py-3">
                          <Link className="text-sm font-semibold text-primary hover:underline"
                            href={buildTrainingLogBrowserHref({ filters: { enrollment_id: enrollment.id, course_id: enrollment.course_id }, search: '', returnTo: journalReturnTo })}>
                            {t('nav.trainingLog')}
                          </Link>
                        </div>
                      </>} />
                  ) : (
                  <Table className="min-w-0 max-w-full">
                    <thead>
                      <tr>
                        <th className="text-left p-2">{t('users.name')}</th>
                        <th className="text-left p-2">{t('courses.status')}</th>
                        <th className="text-left p-2">{t('courseAssignments.ui.source')}</th>
                        <th className="text-left p-2">{t('courseAssignments.ui.access')}</th>
                        <th className="text-left p-2">{t('courseAssignments.ui.notification')}</th>
                        <th className="text-left p-2">{t('courseAssignments.ui.action')}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filteredEnrollments.map((enrollment) => renderEnrollment(enrollment))}
                    </tbody>
                  </Table>
                  )
                )}
              </>
            )}
        </WorkspacePanel>}

        {/* New audience and delivery settings stay separate from existing enrollments. */}
        {assignmentMode === 'compose' && <WorkspacePanel title={t('courseAssignments.ui.learners')} bodyClassName="space-y-5" actions={
              <Button
                onClick={handleEnroll}
                disabled={
                  !selectedCourse || selectedUsers.size === 0 || enrolling || Boolean(displayedReceipt) || enrollmentReadState !== 'ready' || emailBlocked
                  || (deliveryMode === 'personal_link' && selectedUsers.size !== 1)
                }
              >
                {enrolling
                  ? t('common.loading')
                  : t('courseAssignments.ui.assignCount', { count: selectedUsers.size })}
              </Button>
        }>
          {emailBlocked && (
            <div role="status" className="space-y-2 rounded-lg border border-warning/40 bg-warning/10 px-4 py-3 text-sm">
              <p className="font-medium">{t('courseAssignments.validation.missingEmail')}</p>
              <p>{t(selectedUsers.size === 1 ? 'courseAssignments.validation.missingEmailHint' : 'courseAssignments.ui.singleEmployeeHint')}</p>
              {selectedUsers.size === 1 && <Button type="button" variant="outline" onClick={() => chooseDelivery('personal_link')}>
                {t('courseAssignments.ui.personalLink')}
              </Button>}
            </div>
          )}
          {selectedCourse && (
            <div data-testid="selected-assignment-course" className="rounded-lg border border-primary/30 bg-primary/5 px-4 py-3 text-sm">
              <span className="font-medium">{lang === 'en' ? 'Course' : lang === 'kk' ? 'Курс' : 'Курс'}:</span>{' '}
              {courses.find((course) => course.id === selectedCourse)?.title || selectedCourse}
            </div>
          )}
          <div className="grid min-w-0 gap-6 xl:grid-cols-2">
            <div className="min-w-0 space-y-4">
            {enrollmentReadState === 'loading' && <p role="status" className="text-sm text-muted-foreground">{t('common.loading')}</p>}
            {enrollmentReadState === 'error' && <div role="alert" className="space-y-2 rounded-lg border border-destructive/30 p-3 text-sm"><p>{t('common.loadFailed')}</p><Button type="button" variant="outline" size="sm" onClick={() => void fetchEnrollments(selectedCourse)}>{m.retry}</Button></div>}
            <p className="text-sm text-muted-foreground">
              {selectedCourse && (enrollmentReadState !== 'ready' || rosterReadState !== 'ready') ? m.recipientsUnknown : selectedCourse
                ? t('courseAssignments.ui.availableCount', { available: availableUsers.length, total: tp('common.counts.learnerTotal', users.length) })
                : audienceLabel.selectCourse}
            </p>
            {selectedCourse && <><SearchInput
              value={userSearch}
              onChange={setUserSearch}
              placeholder={t('courseAssignments.ui.searchEmployee')}
            />
            {rosterReadState === 'error' && <div role="alert" className="space-y-2 rounded-lg border border-destructive/30 p-3 text-sm">
              <p>{audienceLabel.rosterUnavailable}</p>
              <Button type="button" variant="outline" size="sm" onClick={() => void fetchData()}>{m.retry}</Button>
            </div>}
            {(contextRecipientResolution === 'unavailable' || contextRecipientResolution === 'error') && <div role="alert" className="space-y-2 rounded-lg border border-amber-500/30 bg-amber-500/5 p-3 text-sm">
              <p>{contextRecipientResolution === 'error' ? audienceLabel.contextRecipientUnavailableRetry : audienceLabel.contextRecipientUnavailable}</p>
              {contextRecipientResolution === 'error' && <Button type="button" variant="outline" size="sm" onClick={() => {
                setContextRecipientResolution('idle');
                setContextRecipientLookupAttempt((value) => value + 1);
              }}>{m.retry}</Button>}
            </div>}
            {alreadyAssignedMatches.length > 0 && (
              <div className="space-y-2 rounded-lg border border-border bg-muted/30 p-3 text-sm">
                <p className="font-medium">{audienceLabel.alreadyAssigned}</p>
                <ul className="space-y-1">
                  {alreadyAssignedMatches.slice(0, 3).map((enrollment) => {
                    const employee = usersById.get(enrollment.user_id);
                    return employee && <li key={enrollment.id}>{employee.first_name} {employee.last_name}</li>;
                  })}
                </ul>
                <Button type="button" variant="outline" size="sm" onClick={() => {
                  setEnrollmentFocus(null);
                  setStatusFilter('all');
                  setAssignmentMode('manage');
                }}>{audienceLabel.openAssignments} ({alreadyAssignedMatches.length})</Button>
              </div>
            )}
            <div className="grid min-w-0 gap-3 sm:grid-cols-2">
              <label className="grid min-w-0 gap-1.5 text-sm">
                {audienceLabel.position}
                <select className="min-h-10 min-w-0 rounded-md border border-input bg-background px-3 text-sm"
                  value={positionFilter} onChange={(event) => setPositionFilter(event.target.value)}>
                  <option value="">{audienceLabel.allPositions}</option>
                  {audience?.positions.map((position) => <option key={position.id} value={position.id}>{position.name}</option>)}
                </select>
              </label>
              <label className="grid min-w-0 gap-1.5 text-sm">
                {audienceLabel.group}
                <select className="min-h-10 min-w-0 rounded-md border border-input bg-background px-3 text-sm"
                  value={groupFilter} onChange={(event) => setGroupFilter(event.target.value)}>
                  <option value="">{audience && !audience.groupsUnavailable && !audience.groups.length ? audienceLabel.noGroups : audienceLabel.allGroups}</option>
                  {audience?.groups.map((group) => <option key={group.id} value={group.id}>{group.name}</option>)}
                </select>
              </label>
            </div>
            {audience?.groupsUnavailable && <p role="status" className="text-sm text-muted-foreground">{t('cohorts.loadFailed')}</p>}
            {groupFilter && !activeGroup && <p role="status" className="text-sm text-muted-foreground">{t('common.loading')}</p>}
            {activeGroup?.users === null && <p role="alert" className="text-sm text-destructive">{audienceLabel.groupUnavailable}</p>}
            <div className="max-h-96 overflow-y-auto space-y-2 rounded-xl border border-border p-2">
              {audiencePending ? null : audienceEmptyReason ? (
                <div className="space-y-2 p-2 text-xs text-muted-foreground">
                  <p>{audienceEmptyReason === 'assigned' ? audienceLabel.allEligibleAssigned
                    : audienceEmptyReason === 'filtered' ? audienceLabel.noMatches : audienceLabel.noRecipients}</p>
                  {audienceEmptyReason === 'assigned' && <Button type="button" variant="outline" size="sm" onClick={() => {
                    setEnrollmentFocus(null);
                    setStatusFilter('all');
                    setAssignmentMode('manage');
                  }}>{audienceLabel.openAssignments}</Button>}
                  {audienceEmptyReason === 'filtered' && <Button type="button" variant="outline" size="sm" onClick={() => {
                    setPositionFilter(''); setGroupFilter(''); setUserSearch('');
                  }}>{lang === 'kk' ? 'Сүзгілерді тазалау' : lang === 'en' ? 'Clear filters' : 'Сбросить фильтры'}</Button>}
                </div>
              ) : (
                availableUsers.map((user) => (
                  <label
                    key={user.id}
                    className={`flex items-center gap-3 p-3 rounded-lg cursor-pointer ${
                      selectedUsers.has(user.id)
                        ? 'bg-primary/10'
                        : 'hover:bg-muted'
                    }`}
                  >
                    <input
                      type="checkbox"
                      aria-label={`${user.first_name} ${user.last_name}`.trim()}
                      checked={selectedUsers.has(user.id)}
                      onChange={() => toggleUser(user.id)}
                      disabled={!selectedCourse}
                      className="rounded"
                    />
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-medium">
                        {user.first_name} {user.last_name}
                      </div>
                      <div className="text-xs text-muted-foreground">
                        {user.position_name && `${user.position_name} · `}
                        {user.email || t('courseAssignments.ui.emailMissing')}
                        {user.personnel_number && ` · ${user.personnel_number}`}
                      </div>
                      {user.has_login_access === false && (
                        <div className="mt-1 text-xs font-medium text-warning">
                          {t('courseAssignments.ui.accessLinkAfterAssignment')}
                        </div>
                      )}
                      {deliveryMode === 'email' && !user.email?.trim() && (
                        <div className="mt-1 text-xs font-medium text-warning">
                          {t('courseAssignments.ui.personalLinkRequired')}
                        </div>
                      )}
                    </div>
                  </label>
                ))
              )}
            </div></>}
            </div>
            <div className="min-w-0 space-y-4 rounded-xl bg-muted/25 p-4">
            <fieldset className="space-y-3 rounded-md border border-border p-3">
              <legend className="px-1 text-sm font-medium">{t('courseAssignments.ui.deliveryLegend')}</legend>
              <label className="flex items-start gap-2 text-sm">
                <input
                  type="radio"
                  name="delivery-mode"
                  value="email"
                  checked={deliveryMode === 'email'}
                  onChange={() => chooseDelivery('email')}
                />
                <span><b>{t('courseAssignments.ui.email')}</b><span className="block text-xs text-muted-foreground">{t('courseAssignments.ui.emailHint')}</span></span>
              </label>
              <label className="flex items-start gap-2 text-sm">
                <input
                  type="radio"
                  name="delivery-mode"
                  value="personal_link"
                  checked={deliveryMode === 'personal_link'}
                  onChange={() => chooseDelivery('personal_link')}
                />
                <span><b>{t('courseAssignments.ui.personalLink')}</b><span className="block text-xs text-muted-foreground">{t('courseAssignments.ui.personalLinkHint')}</span></span>
              </label>
              {deliveryMode === 'personal_link' && (
                <details className="rounded-md border border-border p-3">
                  <summary className="cursor-pointer text-sm font-medium">
                    <span>{t('courseAssignments.deadlineOptions.title')}</span>
                    <span className="mt-1 block text-xs font-normal text-muted-foreground">
                      {t('courseAssignments.deadlineOptions.validity', { days: linkValidityDays })}
                      {' · '}
                      {completionWindowMinutes
                        ? t('courseAssignments.deadlineOptions.window', { minutes: completionWindowMinutes })
                        : t('courseAssignments.deadlineOptions.noWindow')}
                      {dueAt && ` · ${t('courseAssignments.ui.dueDateAria')} ${new Date(dueAt).toLocaleString()}`}
                    </span>
                  </summary>
                  <div data-testid="personal-link-settings-grid" className="mt-3 grid gap-3 sm:grid-cols-2">
                  <label data-testid="personal-link-field" className="grid min-w-0 content-start gap-y-1 text-sm">
                    <span className="leading-5">{t('courseAssignments.ui.completionWindowLabel')}</span>
                    <Input
                      className="h-10"
                      type="number"
                      aria-label={t('courseAssignments.ui.completionWindowLabel')}
                      min={1}
                      max={1440}
                      value={completionWindowMinutes ?? ''}
                      placeholder={t('courseAssignments.ui.unlimited')}
                      onChange={(event) => { contextEpoch.current += 1; setCompletionWindowMinutes(event.target.value ? Number(event.target.value) : null); }}
                    />
                    <span className="block text-xs text-muted-foreground">{t('courseAssignments.ui.completionWindowHint')}</span>
                  </label>
                  <label data-testid="personal-link-field" className="grid min-w-0 content-start gap-y-1 text-sm">
                    <span className="leading-5">{t('courseAssignments.ui.linkValidityLabel')}</span>
                    <Input
                      className="h-10"
                      type="number"
                      aria-label={t('courseAssignments.ui.linkValidityLabel')}
                      min={1}
                      max={31}
                      value={linkValidityDays}
                      onChange={(event) => { contextEpoch.current += 1; setLinkValidityDays(Number(event.target.value)); }}
                    />
                    <span className="block text-xs text-muted-foreground">{t('courseAssignments.ui.linkValidityHint')}</span>
                  </label>
                  <label data-testid="personal-link-field" className="grid min-w-0 gap-y-1 text-sm sm:col-span-2">
                    <span className="leading-5">{t('courseAssignments.ui.dueDateLabel')}</span>
                    <Input
                      className="h-10"
                      type="datetime-local"
                      aria-label={t('courseAssignments.ui.dueDateAria')}
                      value={dueAt}
                      onChange={(event) => { contextEpoch.current += 1; setDueAt(event.target.value); }}
                    />
                    <span className="block text-xs text-muted-foreground">{t('courseAssignments.ui.dueDateHint')}</span>
                  </label>
                  </div>
                </details>
              )}
              {deliveryMode === 'personal_link' && selectedUsers.size > 1 && (
                <p className="text-sm text-warning" role="alert">
                  {t('courseAssignments.ui.singleEmployeeHint')}
                </p>
              )}
            </fieldset>
            {selectedUsers.size > 0 ? (
              <AssignmentSelectionPreview
                lang={lang}
                courseTitle={courses.find((course) => course.id === selectedCourse)?.title}
                names={recipientNames}
                existingCount={enrollmentReadState === 'ready' ? new Set(enrollments.filter((item) => item.course_id === selectedCourse).map((item) => item.user_id)).size : null}
                completedCount={enrollmentReadState === 'ready' ? new Set(enrollments.filter((item) => item.course_id === selectedCourse && item.status === 'completed').map((item) => item.user_id)).size : null}
                deliveryLabel={deliveryLabel}
              />
            ) : (
              <p className="rounded-lg border border-dashed border-border px-3 py-2 text-xs text-muted-foreground" data-testid="assignment-selection-empty">
                {lang === 'en' ? '0 employees selected' : lang === 'kk' ? '0 қызметкер таңдалды' : 'Выбрано сотрудников: 0'}
              </p>
            )}
            </div>
          </div>
        </WorkspacePanel>}
      </div>

      {assignmentMode === 'manage' && <WorkspacePanel title={t('courseAssignments.ui.recurringTitle')} description={t('courseAssignments.ui.recurringDescription')} bodyClassName="space-y-4">
          <WorkspaceToolbar className="bg-muted/25 shadow-none">
            <label className="min-w-0 max-w-full text-sm">
              {t('courseAssignments.ui.course')}
              <select className="mt-1 block w-full min-w-0 max-w-full rounded border bg-background px-2 py-1" value={recurringCourseId} onChange={(event) => setRecurringCourseId(event.target.value)}>
                <option value="">{t('courseAssignments.ui.selectCourse')}</option>
                {courses.map((course) => <option key={course.id} value={course.id}>{course.title}</option>)}
              </select>
            </label>
            <label className="min-w-0 max-w-full text-sm">
              {t('courseAssignments.ui.learner')}
              <select className="mt-1 block w-full min-w-0 max-w-full rounded border bg-background px-2 py-1" value={recurringUserId} onChange={(event) => setRecurringUserId(event.target.value)}>
                <option value="">{t('courseAssignments.ui.selectLearner')}</option>
                {users.map((learner) => <option key={learner.id} value={learner.id}>{learner.first_name} {learner.last_name}</option>)}
              </select>
            </label>
            <label className="text-sm">
              {t('courseAssignments.ui.cadence')}
              <input className="mt-1 block w-32 rounded border bg-background px-2 py-1" type="number" min={1} max={3660} value={cadenceDays} onChange={(event) => setCadenceDays(Number(event.target.value))} />
            </label>
            <label className="text-sm">
              {t('courseAssignments.ui.dueDays')}
              <input className="mt-1 block w-32 rounded border bg-background px-2 py-1" type="number" min={0} max={365} value={dueDays} onChange={(event) => setDueDays(Number(event.target.value))} />
            </label>
            <Button variant="outline" onClick={() => void createRecurringRule()} disabled={savingRule || !recurringCourseId || !recurringUserId}>
              {t('courseAssignments.ui.saveDraft')}
            </Button>
          </WorkspaceToolbar>
          <p className="text-xs text-muted-foreground">{t('courseAssignments.ui.recurringHint')}</p>
          <div className="space-y-2">
            {recurringRules.length === 0 ? (
              <p className="text-sm text-muted-foreground">{t('courseAssignments.ui.noRules')}</p>
            ) : recurringRules.map((rule) => {
              const course = courses.find((item) => item.id === rule.course_id);
              const learner = users.find((item) => item.id === rule.user_id);
              const occurrence = recurringOccurrences.find((item) => item.rule_id === rule.id);
              const reminderDraft = reminderDraftFor(rule);
              const savingReminder = savingReminderRuleIds.has(rule.id);
              const savedReminderEnabled = rule.reminder_enabled ?? false;
              const savedReminderDays = rule.reminder_days_before_due ?? 1;
              const reminderDraftIsSaved = reminderDraft.enabled === savedReminderEnabled
                && Number(reminderDraft.daysBeforeDue) === savedReminderDays;
              const reminderHistory = reminderHistories[rule.id] ?? { state: 'idle' as const };
              const occurrenceLabel = occurrence
                ? translatedLabel({
                    assigned: 'courseAssignments.occurrence.assigned',
                    overdue: 'courseAssignments.occurrence.overdue',
                    completed: 'courseAssignments.occurrence.completed',
                    completed_late: 'courseAssignments.occurrence.completedLate',
                    skipped: 'courseAssignments.occurrence.skipped',
                  }, occurrence.status)
                : null;
              const targetLabel = course?.title || (rule.target_type === 'learning_path' || rule.learning_path_id
                ? t('courseAssignments.ui.learningProgram')
                : t('courseAssignments.ui.learningCourse'));
              return (
                <div key={rule.id} className="space-y-3 rounded border p-3">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <p className="text-sm font-medium">{targetLabel} · {learner ? `${learner.first_name} ${learner.last_name}` : t('courseAssignments.ui.learnerFallback')}</p>
                    <p className="text-xs text-muted-foreground">{t('courseAssignments.ui.recurrenceSummary', { cadence: rule.cadence_days, due: rule.due_days, next: rule.next_run_at ? new Date(rule.next_run_at).toLocaleString() : t('courseAssignments.ui.notScheduled') })}</p>
                    {occurrence && <p className={`mt-1 text-xs ${occurrence.status === 'overdue' || occurrence.status === 'completed_late' ? 'font-medium text-destructive' : 'text-muted-foreground'}`}>
                      {t('courseAssignments.ui.occurrenceSummary', { status: occurrenceLabel || '', due: new Date(occurrence.due_at).toLocaleString() })}
                      {occurrence.completed_at ? ` ${t('courseAssignments.ui.completedSummary', { completed: new Date(occurrence.completed_at).toLocaleString() })}` : ''}
                    </p>}
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant="outline">{rule.status === 'draft' ? t('courseAssignments.ui.draft') : rule.status === 'active' ? t('courseAssignments.ui.active') : t('courseAssignments.ui.stopped')}</Badge>
                    {rule.status === 'active' && <Button size="sm" variant="outline" onClick={() => void deactivateRecurringRule(rule.id)}>{t('courseAssignments.ui.stop')}</Button>}
                    {rule.status !== 'active' && <Button size="sm" onClick={() => void activateRecurringRule(rule.id)}>{t('courseAssignments.ui.start')}</Button>}
                  </div>
                  </div>
                  <fieldset className="space-y-2 rounded bg-muted/30 p-3">
                    <legend className="px-1 text-sm font-medium">{t('courseAssignments.ui.reminderTitle')}</legend>
                    <p className="text-xs text-muted-foreground">{t('courseAssignments.ui.reminderDescription')}</p>
                    <div className="flex flex-wrap items-end gap-3">
                      <label className="flex items-center gap-2 text-sm">
                        <input
                          type="checkbox"
                          checked={reminderDraft.enabled}
                          disabled={savingReminder}
                          onChange={(event) => updateReminderDraft(rule, { enabled: event.target.checked })}
                        />
                        {t('courseAssignments.ui.enableReminder')}
                      </label>
                      <label className="text-sm">
                        {t('courseAssignments.ui.daysBeforeDue')}
                        <input
                          aria-label={t('courseAssignments.ui.daysBeforeDueForRule', { id: rule.id })}
                          className="mt-1 block w-28 rounded border bg-background px-2 py-1"
                          type="number"
                          min={1}
                          max={30}
                          inputMode="numeric"
                          value={reminderDraft.daysBeforeDue}
                          disabled={savingReminder}
                          onChange={(event) => updateReminderDraft(rule, { daysBeforeDue: event.target.value })}
                        />
                      </label>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => void saveReminderSettings(rule)}
                        disabled={savingReminder || reminderDraftIsSaved}
                      >
                        {savingReminder ? t('courseAssignments.ui.saving') : t('courseAssignments.ui.saveReminder')}
                      </Button>
                      <span className="text-xs text-muted-foreground" aria-live="polite">
                        {reminderDraftIsSaved ? t('courseAssignments.ui.saved') : t('courseAssignments.ui.unsaved')}
                      </span>
                    </div>
                  </fieldset>
                  <div className="space-y-2">
                    <Button size="sm" variant="ghost" onClick={() => void loadReminderHistory(rule.id)} disabled={reminderHistory.state === 'loading'}>
                      {reminderHistory.state === 'loading' ? t('courseAssignments.ui.loadingReminderStatuses') : t('courseAssignments.ui.showReminderStatuses')}
                    </Button>
                    <div aria-live="polite">
                      {reminderHistory.state === 'loading' && <p className="text-xs text-muted-foreground">{t('courseAssignments.ui.loadingReminderStatuses')}</p>}
                      {reminderHistory.state === 'error' && <p className="text-xs text-destructive">{t('courseAssignments.ui.reminderHistoryError')}</p>}
                      {reminderHistory.state === 'loaded' && reminderHistory.items.length === 0 && <p className="text-xs text-muted-foreground">{t('courseAssignments.ui.noReminderStatuses')}</p>}
                      {reminderHistory.state === 'loaded' && reminderHistory.items.length > 0 && (
                        <ul className="space-y-1 text-xs text-muted-foreground" aria-label={t('courseAssignments.ui.reminderStatusesForRule', { id: rule.id })}>
                          {reminderHistory.items.map((status) => (
                            <li key={status.id}>
                              {status.channel === 'telegram' ? <TelegramDeliveryLine delivery={status} /> : <>
                                Email · {t('courseAssignments.ui.reminderStatusSummary', { status: translatedLabel(REMINDER_STATUS_LABEL_KEYS, status.status, 'courseAssignments.reminderStatus.unknown'), attempts: status.attempt_count, scheduled: new Date(status.scheduled_at).toLocaleString() })}
                                {status.delivered_at ? ` · ${t('courseAssignments.ui.sentSummary', { sent: new Date(status.delivered_at).toLocaleString() })}` : ''}
                                {status.last_error_category ? ` · ${t('courseAssignments.ui.reasonSummary', { reason: translatedLabel(REMINDER_ERROR_LABEL_KEYS, status.last_error_category, 'courseAssignments.reminderErrors.unknown') })}` : ''}
                              </>}
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  </div>
                  </div>
              );
            })}
          </div>
      </WorkspacePanel>}

      {dialog}
    </WorkspacePage>
  );
}
