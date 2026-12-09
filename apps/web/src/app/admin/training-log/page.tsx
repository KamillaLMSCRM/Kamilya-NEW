'use client';

import { useCallback, useEffect, useMemo, useRef, useState, type MouseEvent } from 'react';
import Link from 'next/link';
import { useRouter, useSearchParams } from 'next/navigation';
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Button,
  Badge,
  Table,
  Input,
  DateInput,
} from '@/components/ui';
import { Check, FileDown, Link2, Package, RefreshCw, Square, SquareCheck } from 'lucide-react';
import { useAuthStore } from '@/store/authStore';
import ContextualNavigation from '@/components/layout/ContextualNavigation';
import { useT, type TranslationKey } from '@/i18n/useT';
import { toast } from '@/components/ui/Toast';
import { api } from '@/lib/api';
import { Skeleton } from '@/components/ui/Skeleton';
import { Modal } from '@/components/ui/modal';
import { canAccessRoute } from '@/lib/rolePolicy';
import {
  buildTrainingLogBrowserHref,
  buildTrainingLogFilterQuery,
  buildTrainingLogPageQuery,
  parseTrainingLogBrowserQuery,
  type TrainingLogFilters,
} from './query';
import { TRAINING_LOG_COLUMN_CLASS as columnClass } from './presentation';
import { getAssignmentSourceInfo } from '@/lib/assignmentSource';
import { RecordList } from '@/features/workspace-design/RecordList';
import { downloadGroupEvidence, downloadIndividualEvidence, type EvidenceExportFormat } from '@/features/training-evidence/exportApi';
import { EvidenceShareDialog } from '@/features/training-evidence/EvidenceShareDialog';
import { SignedScanControl, useSignedScanLedgers } from '@/features/training-evidence/SignedScanControl';
import { LearnerAnswers, LearningInsightsPanel, canUseLearningInsights } from '@/features/learning-insights/LearningInsights';
import { useLearningInsightsT } from '@/features/learning-insights/i18n';
import { LearningActionCenter } from '@/features/learning-actions/LearningActionCenter';
import type { AssignmentReason, RequirementAction, RequirementState } from '@/features/mandatory-training/types';
import { workspaceCopy } from '@/features/learning-workspace/copy';
import { WorkspacePage, WorkspacePageHeader, WorkspacePanel } from '@/features/workspace-design';
import { EmployeeLearning, useEmployeeLearningCopy } from '@/features/staff-structure/EmployeeLearning';

/**
 * Training log — единый журнал обучения (P0.3 first-tenant hardening).
 *
 * Backend: GET /api/v1/admin/training-log?…&format=csv
 *
 * Что показывает:
 * - Сотрудник × курс: ФИО, табельный, должность, отдел, курс (native/SCORM),
 *   статус enrollment, прогресс, лучший балл теста, дата завершения,
 *   сертификат, время последнего визита в киоск.
 * - Фильтры: курс, отдел, должность, статус (assigned/in_progress/completed/overdue),
 *   тип (native/scorm), диапазон дат, поиск по ФИО/email/табельному.
 * - Export CSV (UTF-8 BOM) с теми же фильтрами.
 * - Пагинация (limit/offset).
 */

type DeadlineStatus = 'not_applicable' | 'active' | 'overdue' | 'completed_on_time' | 'completed_late';
type DeadlineState = 'none' | 'upcoming' | 'overdue' | 'completed_on_time' | 'completed_late';
type CertificateStatus = 'none' | 'active' | 'expiring' | 'expired' | 'revoked';

interface TrainingLogRow {
  user_id: string;
  full_name: string;
  email: string | null;
  personnel_number: string | null;
  department_id: string | null;
  department_name: string | null;
  position_id: string | null;
  position_name: string | null;
  course_id: string;
  course_title: string;
  delivery_type: 'native' | 'scorm';
  enrollment_status: string;
  previous_enrollment_id?: string | null;
  reassignment_reason?: string | null;
  enrollment_source: string;
  requirement_state?: RequirementState;
  assignment_reason?: AssignmentReason;
  action_required?: RequirementAction;
  enrolled_at: string | null;
  completed_at: string | null;
  cycle_id: string | null;
  cycle_type: 'course' | 'learning_path' | null;
  cycle_scheduled_for: string | null;
  // Optional during the additive backend/frontend rollout: legacy responses do
  // not contain deadline fields and must not be presented as being on track.
  cycle_due_at?: string | null;
  deadline_status?: DeadlineStatus;
  assignment_due_at?: string | null;
  deadline_state?: DeadlineState;
  enrollment_id: string;
  latest_evidence_event_id: string | null;
  evidence_procedure_type: string | null;
  evidence_confirmation_status: 'not_required' | 'pending' | 'confirmed';
  evidence_signed_copy_status: 'awaiting_return' | 'uploaded_pending_review' | 'accepted' | 'replacement_requested';
  evidence_state: 'forming' | 'ready' | 'incomplete' | 'revoked' | 'legal_hold';
  evidence_events: Array<{
    event_id: string;
    procedure_type: string;
    confirmation_status: 'not_required' | 'pending' | 'confirmed';
    signed_copy_status: 'awaiting_return' | 'uploaded_pending_review' | 'accepted' | 'replacement_requested';
    evidence_state: 'forming' | 'ready' | 'incomplete' | 'revoked' | 'legal_hold';
  }>;
  // Computed by backend from real activity data. Deadline status is separate
  // and only applies to immutable recurring-cycle assignments.
  computed_status: 'assigned' | 'in_progress' | 'completed';
  progress_percent: number;
  best_score: number | null;
  quiz_attempts_count: number;
  certificate_id: string | null;
  certificate_number: string | null;
  certificate_issued_at: string | null;
  certificate_expires_at?: string | null;
  certificate_status?: CertificateStatus;
  kiosk_last_seen_at: string | null;
}

interface TrainingLogPage {
  items: TrainingLogRow[];
  total: number;
  limit: number;
  offset: number;
  reporting_scope: 'tenant' | 'restricted';
}

interface TrainingLogSummary {
  total: number;
  assigned: number;
  in_progress: number;
  completed: number;
  overdue: number;
}

type Filters = TrainingLogFilters;

// Mirrors backend TrainingLogFilter.status Literal.
const STATUS_OPTIONS = [
  { value: '', labelKey: 'trainingLog.filter.status.all' },
  { value: 'assigned', labelKey: 'trainingLog.filter.status.assigned' },
  { value: 'in_progress', labelKey: 'trainingLog.filter.status.inProgress' },
  { value: 'completed', labelKey: 'trainingLog.filter.status.completed' },
  { value: 'overdue', labelKey: 'trainingLog.filter.status.overdue' },
] as const;

const DELIVERY_OPTIONS: Array<{ value: string; label: string }> = [
  { value: '', label: 'Все типы' },
  { value: 'native', label: 'Нативный' },
  { value: 'scorm', label: 'SCORM 1.2' },
];

export default function AdminTrainingLogPage() {
  const { t, lang } = useT();
  const m = workspaceCopy(lang);
  const { text: insightsText } = useLearningInsightsT();
  const employeeCopy = useEmployeeLearningCopy();
  const router = useRouter();
  const searchParams = useSearchParams();
  const browserQuery = searchParams.toString();
  const browserState = useMemo(
    () => parseTrainingLogBrowserQuery(new URLSearchParams(browserQuery)),
    [browserQuery],
  );
  const accessToken = useAuthStore((s) => s.accessToken);
  const user = useAuthStore((s) => s.user);
  const isMethodologist = user?.role === 'methodologist';
  const [useTable, setUseTable] = useState(false);
  const [actionRevision, setActionRevision] = useState(0);
  const restrictedScopeCopy = lang === 'kk'
    ? 'Сізге бекітілген бөлімшелер мен топтардағы қызметкерлер ғана көрсетілген.'
    : lang === 'en'
      ? 'Only employees in the organization units and groups assigned to you are shown.'
      : 'Показаны только сотрудники из подразделений и групп, за которые вы отвечаете.';
  const canInspectLearning = canUseLearningInsights(user);

  const filters = browserState.filters;
  const includeHistory = Boolean(filters.history);
  const [pageResult, setPageResult] = useState<{ scope: string; value: TrainingLogPage } | null>(null);
  const [summaryResult, setSummaryResult] = useState<{ scope: string; value: TrainingLogSummary } | null>(null);
  const [loading, setLoading] = useState(false);
  const [failure, setFailure] = useState<{ scope: string; message: string } | null>(null);
  const pageGeneration = useRef(0);
  const limit = 100;
  const offset = ((browserState.page ?? 1) - 1) * limit;
  const [selectedEvidenceIds, setSelectedEvidenceIds] = useState<Set<string>>(new Set());
  const [exportingKey, setExportingKey] = useState<string | null>(null);
  const [shareEventIds, setShareEventIds] = useState<string[] | null>(null);
  const [selectedEnrollmentId, setSelectedEnrollmentId] = useState<string | null>(null);
  const [courseCatalog, setCourseCatalog] = useState<Array<{ id: string; title: string }>>([]);
  const [courseCatalogScopeKey, setCourseCatalogScopeKey] = useState<string | null>(null);
  const [courseCatalogError, setCourseCatalogError] = useState<string | null>(null);
  const [courseCatalogLoading, setCourseCatalogLoading] = useState(false);
  const [courseCatalogTruncated, setCourseCatalogTruncated] = useState(false);
  const courseCatalogGeneration = useRef(0);

  const [searchInput, setSearchInputState] = useState(browserState.search);
  const [debouncedSearch, setDebouncedSearch] = useState('');

  useEffect(() => {
    setSearchInputState(browserState.search);
  }, [browserState.search]);

  const replaceBrowserState = useCallback((nextFilters: Filters, nextSearch: string, history: 'push' | 'replace' = 'push') => {
    router[history](buildTrainingLogBrowserHref({
      filters: nextFilters,
      search: nextSearch,
      returnTo: browserState.returnTo,
      action_focus: browserState.action_focus,
      issue_type: browserState.issue_type,
    }), { scroll: false });
  }, [browserState.returnTo, browserState.action_focus, browserState.issue_type, router]);

  const updateFilters = useCallback((update: (current: Filters) => Filters) => {
    replaceBrowserState(update(filters), searchInput);
  }, [filters, replaceBrowserState, searchInput]);

  const setSearchInput = useCallback((value: string) => {
    setSearchInputState(value);
    replaceBrowserState(filters, value, 'replace');
  }, [filters, replaceBrowserState]);

  useEffect(() => {
    const id = setTimeout(() => setDebouncedSearch(searchInput), 350);
    return () => clearTimeout(id);
  }, [searchInput]);

  const queryString = useMemo(() => {
    return buildTrainingLogPageQuery({ ...filters, history: includeHistory || undefined }, debouncedSearch, limit, offset);
  }, [debouncedSearch, filters, includeHistory, limit, offset]);

  const summaryQueryString = useMemo(() => (
    buildTrainingLogFilterQuery({ ...filters, history: includeHistory || undefined }, debouncedSearch).toString()
  ), [debouncedSearch, filters, includeHistory]);

  const pageScope = JSON.stringify([accessToken, user?.user_id, user?.tenant_id, user?.role, queryString]);
  const summaryScope = JSON.stringify([accessToken, user?.user_id, user?.tenant_id, user?.role, summaryQueryString]);
  const currentPageScope = useRef(pageScope);
  currentPageScope.current = pageScope;
  const mounted = useRef(true);
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; }; }, []);
  const page = pageResult?.scope === pageScope ? pageResult.value : null;
  const summary = summaryResult?.scope === summaryScope ? summaryResult.value : null;
  const error = failure?.scope === pageScope ? failure.message : null;

  const fetchPage = useCallback(async () => {
    if (!accessToken) return;
    const request = ++pageGeneration.current;
    const isCurrent = () => request === pageGeneration.current && currentPageScope.current === pageScope;
    setLoading(true);
    setFailure(null);
    try {
      const res = await api.get<TrainingLogPage>(
        `/v1/admin/training-log?${queryString}`,
      );
      if (isCurrent()) setPageResult({ scope: pageScope, value: res.data });
    } catch (e: any) {
      const msg =
        e?.response?.data?.detail ||
        e?.message ||
        t('trainingLog.errors.loadFailed');
      if (isCurrent()) { setFailure({ scope: pageScope, message: String(msg) }); toast.error(String(msg)); }
    } finally {
      if (isCurrent()) setLoading(false);
    }
  }, [accessToken, pageScope, queryString, t]);

  useEffect(() => {
    void fetchPage();
    return () => { pageGeneration.current += 1; };
  }, [fetchPage]);

  useEffect(() => {
    if (!accessToken) return;
    let active = true;
    const suffix = summaryQueryString ? `?${summaryQueryString}` : '';
    api.get<TrainingLogSummary>(`/v1/admin/training-log/summary${suffix}`)
      .then((res) => { if (active) setSummaryResult({ scope: summaryScope, value: res.data }); })
      .catch(() => { if (active) setSummaryResult(null); });
    return () => { active = false; };
  }, [accessToken, summaryScope, summaryQueryString]);

  const courseCatalogIdentityKey = JSON.stringify({
    tenantId: user?.tenant_id ?? null,
    userId: user?.user_id ?? null,
    role: user?.role ?? null,
  });

  const loadCourseCatalog = useCallback(async () => {
    const request = ++courseCatalogGeneration.current;
    if (!accessToken || !canInspectLearning) {
      setCourseCatalog([]);
      setCourseCatalogTruncated(false);
      setCourseCatalogScopeKey(null);
      setCourseCatalogError(null);
      return;
    }

    setCourseCatalogLoading(true);
    setCourseCatalogError(null);
    try {
      const response = await api.get<Array<{ id: string; title: string }>>('/v1/courses?per_page=100');
      if (request === courseCatalogGeneration.current) {
        const nextCatalog = Array.isArray(response.data) ? response.data : [];
        setCourseCatalog(nextCatalog);
        setCourseCatalogTruncated(nextCatalog.length === 100);
        setCourseCatalogScopeKey(courseCatalogIdentityKey);
      }
    } catch (cause: any) {
      if (request === courseCatalogGeneration.current) {
        setCourseCatalog([]);
        setCourseCatalogTruncated(false);
        setCourseCatalogScopeKey(null);
        setCourseCatalogError(String(cause?.response?.data?.detail || cause?.message || t('common.loadFailed')));
      }
    } finally {
      if (request === courseCatalogGeneration.current) setCourseCatalogLoading(false);
    }
  }, [accessToken, canInspectLearning, courseCatalogIdentityKey, t]);

  useEffect(() => {
    setCourseCatalog([]);
    setCourseCatalogScopeKey(null);
    setCourseCatalogError(null);
    void loadCourseCatalog();
    return () => {
      courseCatalogGeneration.current += 1;
    };
  }, [courseCatalogIdentityKey, loadCourseCatalog]);

  const updatePage = (page: number) => {
    router.push(buildTrainingLogBrowserHref({ ...browserState, page }), { scroll: false });
  };

  const exportCsv = useCallback(async () => {
    if (!accessToken) return;
    const scope = pageScope;
    try {
      const res = await api.get(`/v1/admin/training-log?${queryString}&format=csv&lang=${lang}`, {
        responseType: 'blob',
      });
      const blob = res.data as Blob;
      if (!mounted.current || currentPageScope.current !== scope) return;
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      const ts = new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-');
      a.download = `training-log-${ts}.csv`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      toast.success(t('trainingLog.export.success'));
    } catch (e: any) {
      if (!mounted.current || currentPageScope.current !== scope) return;
      const msg =
        e?.response?.data?.detail ||
        e?.message ||
        t('trainingLog.errors.exportFailed');
      toast.error(String(msg));
    }
  }, [accessToken, lang, pageScope, queryString, t]);

  const signedScanEventIds = useMemo(() => (
    isMethodologist
      ? Array.from(new Set((page?.items ?? []).flatMap((row) => canAttachSignedScan(row) ? [row.latest_evidence_event_id as string] : [])))
      : []
  ), [isMethodologist, page?.items]);
  const signedScanLedgers = useSignedScanLedgers(signedScanEventIds, Boolean(isMethodologist && accessToken));

  const total = page?.total ?? 0;
  const items = page?.items ?? [];
  const visibleCourseCatalog = courseCatalogScopeKey === courseCatalogIdentityKey
    ? courseCatalog
    : [];
  const courseOptions = [
    { value: '', label: insightsText('selectCourse') },
    ...visibleCourseCatalog.map((course) => ({ value: course.id, label: course.title })),
  ];
  const hasActiveFilters = Object.values(filters).some(Boolean) || Boolean(searchInput.trim());
  const resetFilters = () => {
    setSearchInputState('');
    replaceBrowserState({}, '');
    setSelectedEvidenceIds(new Set());
  };
  const clearActionFocus = () => {
    router.push(buildTrainingLogBrowserHref({
      filters,
      search: searchInput,
      returnTo: browserState.returnTo,
    }), { scroll: false });
  };
  const employeeCard = canInspectLearning ? browserState.employeeCard : undefined;
  const journalRecords = useRef<HTMLDivElement>(null);
  const cardOrigin = useRef<{
    href: string;
    link: HTMLAnchorElement;
    inRecords: boolean;
    scroll: { top: number; left: number };
  } | null>(null);
  const previousCard = useRef<{ href: string; journalHref: string; enrollmentId: string; actor: string } | null>(null);
  const journalHref = buildTrainingLogBrowserHref({ ...browserState, employeeCard: undefined });
  const cardHref = employeeCard ? buildTrainingLogBrowserHref(browserState) : null;
  const cardEnrollmentId = employeeCard?.enrollmentId;
  const employeeCardHref = (userId: string, enrollmentId: string) => buildTrainingLogBrowserHref({
    ...browserState,
    employeeCard: { userId, enrollmentId },
  });
  const rememberEmployeeCardOrigin = (event: MouseEvent<HTMLAnchorElement>) => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.currentTarget;
    cardOrigin.current = {
      href: link.pathname + link.search,
      link,
      inRecords: journalRecords.current?.contains(link) ?? false,
      scroll: { top: window.scrollY, left: window.scrollX },
    };
  };
  const closeEmployeeCard = () => {
    router.replace(journalHref, { scroll: false });
  };

  useEffect(() => {
    const closed = previousCard.current;
    previousCard.current = cardHref && cardEnrollmentId
      ? { href: cardHref, journalHref, enrollmentId: cardEnrollmentId, actor: courseCatalogIdentityKey }
      : null;
    if (cardHref || !closed) return;
    const origin = cardOrigin.current?.href === closed.href ? cardOrigin.current : null;
    cardOrigin.current = null;
    if (closed.journalHref !== journalHref || closed.actor !== courseCatalogIdentityKey) return;

    // Restore after the dialog's own focus and body-scroll cleanup has run.
    const frame = window.requestAnimationFrame(() => {
      const records = journalRecords.current;
      if (!records) return;
      let target: HTMLElement = records;
      if (origin) {
        const rowButton = records.querySelector<HTMLButtonElement>(`[data-record-id="${closed.enrollmentId}"]`);
        const rowLinks = records.querySelectorAll<HTMLAnchorElement>(`[data-journal-employee-link="${closed.enrollmentId}"]`);
        const visibleRowLink = Array.from(rowLinks).find((link) => link.getClientRects().length > 0);
        const visibleActionLink = !origin.inRecords && origin.link.isConnected && origin.link.getClientRects().length > 0;
        target = visibleActionLink ? origin.link : (rowButton || visibleRowLink || records);
        if (target !== records) window.scrollTo({ ...origin.scroll, behavior: 'instant' });
      }
      target.focus({ preventScroll: true });
      const bounds = target.getBoundingClientRect();
      if (bounds.top < 0 || bounds.top >= window.innerHeight) target.scrollIntoView({ block: 'nearest', behavior: 'instant' });
    });
    return () => window.cancelAnimationFrame(frame);
  }, [cardEnrollmentId, cardHref, courseCatalogIdentityKey, journalHref]);

  // Auth gate: training-log is admin/HR work, not student work.
  if (user && !canAccessRoute(user.role, '/admin/training-log')) {
    return (
      <div className="p-8 text-center text-muted-foreground">
        {t('trainingLog.forbidden')}
      </div>
    );
  }

  const exportableRows = items.filter((row) => canExportEvidence(row));
  const allExportableSelected = exportableRows.length > 0
    && exportableRows.every((row) => selectedEvidenceIds.has(row.latest_evidence_event_id as string));

  const toggleEvidenceSelection = (eventId: string) => {
    setSelectedEvidenceIds((current) => {
      const next = new Set(current);
      if (next.has(eventId)) next.delete(eventId);
      else next.add(eventId);
      return next;
    });
  };

  const toggleAllEvidenceSelection = () => {
    setSelectedEvidenceIds((current) => {
      if (allExportableSelected) return new Set();
      return new Set(exportableRows.map((row) => row.latest_evidence_event_id as string));
    });
  };

  const exportEvidence = async (eventIds: string[], format: EvidenceExportFormat, key: string) => {
    if (!isMethodologist || eventIds.length === 0) return;
    setExportingKey(key);
    try {
      if (eventIds.length === 1) await downloadIndividualEvidence(eventIds[0], format);
      else await downloadGroupEvidence(eventIds, format);
      toast.success(t('trainingLog.evidence.exportSuccess'));
    } catch (e: any) {
      toast.error(e?.response?.data?.message || t('trainingLog.evidence.exportFailed'));
    } finally {
      setExportingKey(null);
    }
  };

  const signedScanControl = (eventId: string) => (
    <SignedScanControl
      eventId={eventId}
      ledger={signedScanLedgers.ledgers[eventId]}
      loading={signedScanLedgers.loadingEventIds.has(eventId)}
      uploading={signedScanLedgers.uploadingEventIds.has(eventId)}
      error={signedScanLedgers.errors[eventId]}
      onRetry={() => void signedScanLedgers.refresh(eventId)}
      onUpload={(file) => signedScanLedgers.upload(eventId, file)}
      reviewingScanIds={signedScanLedgers.reviewingScanIds}
      onReview={async (scanId, action, reason) => {
        await signedScanLedgers.review(eventId, scanId, action, reason);
        await fetchPage();
      }}
    />
  );

  const renderJournalRecord = (row: TrainingLogRow, idx = 0) => (
      <article key={row.enrollment_id || `${row.user_id}-${row.course_id}-${idx}`} className="space-y-3 p-4">
        <div>
          <h2 className="font-medium text-foreground">
            {canInspectLearning ? (
              <Link href={employeeCardHref(row.user_id, row.enrollment_id)} scroll={false} onClick={rememberEmployeeCardOrigin}
                data-journal-employee-link={row.enrollment_id} className="inline-flex min-h-11 items-center text-primary hover:underline">
                {row.full_name}
              </Link>
            ) : row.full_name}
          </h2>
          {isMethodologist ? (
            <button type="button" className="mt-1 text-left text-sm text-primary hover:underline" onClick={() => router.push(`/courses/${row.course_id}`)}>{row.course_title}</button>
          ) : (
            <p className="mt-1 text-sm text-muted-foreground">{row.course_title}</p>
          )}
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant={row.enrollment_status === 'cancelled' || row.enrollment_status === 'superseded' ? 'outline' : row.computed_status === 'completed' ? 'default' : 'secondary'}>
            {row.enrollment_status === 'cancelled' ? t('trainingLog.history.cancelled') : row.enrollment_status === 'superseded' ? t('trainingLog.history.superseded') : row.computed_status === 'completed' ? t('trainingLog.badge.completed') : row.computed_status === 'in_progress' ? t('trainingLog.badge.inProgress') : t('trainingLog.badge.assigned')}
          </Badge>
          <span className="text-sm tabular-nums text-muted-foreground">{t('trainingLog.table.progress')}: {row.progress_percent}%</span>
          {(row.assignment_due_at || row.cycle_due_at) && (
            <span className="text-sm text-muted-foreground">
              {t('trainingLog.table.deadline')}: {formatDate(row.assignment_due_at || row.cycle_due_at as string)}
            </span>
          )}
          <DeadlineStatusBadge row={row} t={t} />
          {row.certificate_number && (
            <span className="inline-flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
              <span>{row.certificate_number}</span>
              {row.certificate_expires_at && (
                <span>{t('trainingLog.table.certificateValidUntil')}: {formatDate(row.certificate_expires_at)}</span>
              )}
              <CertificateStatusBadge status={row.certificate_status} t={t} />
            </span>
          )}
          {row.latest_evidence_event_id && (
            <EvidenceStatusBadge row={row} t={t} />
          )}
        </div>
        <AssignmentReasonDetails row={row} t={t} />
        {isMethodologist && canAttachSignedScan(row) && signedScanControl(row.latest_evidence_event_id as string)}
        {isMethodologist && canExportEvidence(row) && (
          <div className="flex flex-wrap gap-2">
            <EvidenceDownloadButton
              label={t('trainingLog.evidence.pdf')}
              icon={<FileDown className="h-4 w-4" aria-hidden="true" />}
              busy={exportingKey === `${row.latest_evidence_event_id}-pdf`}
              disabled={exportingKey !== null}
              onClick={() => void exportEvidence([row.latest_evidence_event_id as string], 'pdf', `${row.latest_evidence_event_id}-pdf`)}
            />
            <EvidenceDownloadButton
              label={t('trainingLog.evidence.zip')}
              icon={<Package className="h-4 w-4" aria-hidden="true" />}
              busy={exportingKey === `${row.latest_evidence_event_id}-zip`}
              disabled={exportingKey !== null}
              onClick={() => void exportEvidence([row.latest_evidence_event_id as string], 'zip', `${row.latest_evidence_event_id}-zip`)}
            />
          </div>
        )}
        {canInspectLearning && (
          <Button type="button" variant="outline" size="sm" onClick={() => setSelectedEnrollmentId(row.enrollment_id)}>
            {insightsText('answers')}
          </Button>
        )}
      </article>
  );

  return (
    <WorkspacePage id="training-log">
      {browserState.returnTo && (
        <Link href={browserState.returnTo} className="inline-flex items-center text-sm font-medium text-primary hover:underline">
          {t('trainingLog.returnToDashboard')}
        </Link>
      )}
      <WorkspacePageHeader
        title={t('trainingLog.title')}
        icon={<FileDown />}
        actions={<>
          <ContextualNavigation section="trainingLog" />
          <Button type="button" variant="outline" onClick={resetFilters}>{t('trainingLog.filters.reset')}</Button>
          <Button type="button" onClick={exportCsv} title={m.exportScope} disabled={loading || total === 0}>{t('trainingLog.export.csv')}</Button>
          {isMethodologist && selectedEvidenceIds.size > 0 && <>
            <Button type="button" variant="outline" disabled={exportingKey !== null} onClick={() => void exportEvidence(Array.from(selectedEvidenceIds), 'pdf', 'group-pdf')}>
              <FileDown className="mr-2 h-4 w-4" aria-hidden="true" />
              {t('trainingLog.evidence.groupPdf')}
            </Button>
            <Button type="button" variant="outline" disabled={exportingKey !== null} onClick={() => void exportEvidence(Array.from(selectedEvidenceIds), 'zip', 'group-zip')}>
              <Package className="mr-2 h-4 w-4" aria-hidden="true" />
              {t('trainingLog.evidence.groupZip')}
            </Button>
            <Button type="button" variant="outline" onClick={() => setShareEventIds(Array.from(selectedEvidenceIds))}>
              <Link2 className="mr-2 h-4 w-4" aria-hidden="true" />
              {t('trainingLog.evidence.shareButton')}
            </Button>
          </>}
        </>}
      />

      {filters.enrollment_id && (
        <div role="status" className="rounded-xl border border-primary/30 bg-primary/5 px-4 py-3 text-sm text-foreground">
          {t('trainingLog.selectedAssignment')}
        </div>
      )}

      {filters.user_id && (
        <div role="status" className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-primary/30 bg-primary/5 px-4 py-3 text-sm">
          <span>
            {lang === 'en' ? 'Employee records' : lang === 'kk' ? 'Қызметкердің жазбалары' : 'Записи сотрудника'}
            {items[0]?.full_name && <> · <strong>{items[0].full_name}</strong></>}
          </span>
          <Button type="button" variant="outline" size="sm" onClick={() => {
            updateFilters(({ user_id: _userId, ...rest }) => rest);
          }}>
            {lang === 'en' ? 'Show all employees' : lang === 'kk' ? 'Барлық қызметкерлер' : 'Все сотрудники'}
          </Button>
        </div>
      )}

      {filters.assessment_status && (
        <div role="status" className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-amber-300/70 bg-amber-50 px-4 py-3 text-sm text-amber-950 dark:border-amber-800 dark:bg-amber-950/30 dark:text-amber-100">
          <span>{lang === 'en' ? `Assessment result: ${filters.assessment_status === 'failed' ? 'not passed' : 'attempts exhausted'}` : lang === 'kk' ? `Бағалау нәтижесі: ${filters.assessment_status === 'failed' ? 'өтпеген' : 'әрекеттер таусылды'}` : `Результат теста: ${filters.assessment_status === 'failed' ? 'не пройден' : 'попытки исчерпаны'}`}</span>
          <Button type="button" size="sm" variant="outline" onClick={() => updateFilters(({ assessment_status: _assessmentStatus, ...rest }) => rest)}>
            {lang === 'en' ? 'Clear result filter' : lang === 'kk' ? 'Нәтиже сүзгісін тазалау' : 'Сбросить фильтр результата'}
          </Button>
        </div>
      )}

      {page?.reporting_scope === 'restricted' && (
        <div role="status" className="rounded-xl border border-primary/30 bg-primary/5 px-4 py-3 text-sm text-foreground">
          {restrictedScopeCopy}
        </div>
      )}

      <div className="grid min-w-0 grid-cols-2 gap-3 lg:grid-cols-[minmax(0,1.45fr)_repeat(4,minmax(0,1fr))] [&>*:first-child]:col-span-2 lg:[&>*:first-child]:col-span-1">
        <SummaryCard label={t('trainingLog.title')} value={summary?.total ?? null} selected={!filters.status} onClick={() => updateFilters(({ status: _status, ...rest }) => rest)} />
        <SummaryCard label={t('trainingLog.filter.status.assigned')} value={summary?.assigned ?? null} selected={filters.status === 'assigned'} onClick={() => updateFilters((current) => ({ ...current, status: 'assigned' }))} />
        <SummaryCard label={t('trainingLog.filter.status.inProgress')} value={summary?.in_progress ?? null} selected={filters.status === 'in_progress'} onClick={() => updateFilters((current) => ({ ...current, status: 'in_progress' }))} />
        <SummaryCard label={t('trainingLog.filter.status.completed')} value={summary?.completed ?? null} selected={filters.status === 'completed'} onClick={() => updateFilters((current) => ({ ...current, status: 'completed' }))} />
        <SummaryCard label={t('trainingLog.filter.status.overdue')} value={summary?.overdue ?? null} selected={filters.status === 'overdue'} onClick={() => updateFilters((current) => ({ ...current, status: 'overdue' }))} />
      </div>
      {!summary && <p className="text-xs text-muted-foreground">{m.summaryUnavailable}</p>}

      {/* Filters */}
      <WorkspacePanel title={t('trainingLog.filters.title')}>
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3 lg:grid-cols-4">
          <div className="md:col-span-2 lg:col-span-1">
            <label htmlFor="training-log-search" className="block text-xs font-medium text-muted-foreground mb-1">
              {t('trainingLog.filter.search.label')}
            </label>
            <Input
              id="training-log-search"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              placeholder={t('trainingLog.filter.search.placeholder')}
            />
          </div>

          <SelectField
            label={t('trainingLog.filter.status.label')}
            value={filters.status ?? ''}
            options={STATUS_OPTIONS.map((option) => ({ value: option.value, label: t(option.labelKey) }))}
            onChange={(v) => updateFilters((f) => ({ ...f, status: (v || undefined) as Filters['status'] }))}
          />

        </div>
        <details className="mt-4 border-t border-border pt-2" open={includeHistory || !!filters.delivery_type || !!filters.date_from || !!filters.date_to || undefined}>
          <summary className="w-fit cursor-pointer rounded-lg px-1 py-2 text-sm font-medium text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring">
            {lang === 'kk' ? 'Қосымша сүзгілер' : lang === 'en' ? 'More filters' : 'Дополнительные фильтры'}
          </summary>
          <div className="mt-2 grid grid-cols-1 gap-3 md:grid-cols-3">
          <label className="flex items-center gap-2 text-sm md:col-span-3">
            <input type="checkbox" checked={includeHistory} onChange={(event) => updateFilters((current) => ({ ...current, history: event.target.checked || undefined }))} />
            {t('trainingLog.history.include')}
          </label>
          <SelectField
            label={t('trainingLog.filter.delivery.label')}
            value={filters.delivery_type ?? ''}
            options={DELIVERY_OPTIONS}
            onChange={(v) =>
              updateFilters((f) => ({ ...f, delivery_type: (v || undefined) as 'native' | 'scorm' }))
            }
          />

          <DateField
            label={t('trainingLog.filter.dateFrom')}
            value={filters.date_from ?? ''}
            onChange={(v) => updateFilters((f) => ({ ...f, date_from: v || undefined }))}
          />
          <DateField
            label={t('trainingLog.filter.dateTo')}
            value={filters.date_to ?? ''}
            onChange={(v) => updateFilters((f) => ({ ...f, date_to: v || undefined }))}
          />
          </div>
        </details>
        {canInspectLearning && <div className="mt-4 max-w-sm">
            <div className="space-y-2">
              <SelectField
                label={insightsText('title')}
                value={filters.course_id ?? ''}
                options={courseOptions}
                onChange={(v) => updateFilters((f) => ({ ...f, course_id: v || undefined }))}
              />
              {courseCatalogError && (
                <div className="flex items-center gap-2 text-xs text-destructive" role="alert">
                  <span>{courseCatalogError}</span>
                  <Button type="button" variant="outline" size="sm" disabled={courseCatalogLoading} onClick={() => void loadCourseCatalog()}>
                    {t('common.retry')}
                  </Button>
                </div>
              )}
            </div>
        </div>}
      </WorkspacePanel>

      {canInspectLearning && (
        <div id="learning-action-center" className="scroll-mt-6">
          <LearningActionCenter
            journalReturnTo={browserState.returnTo}
            key={JSON.stringify([filters.user_id, filters.enrollment_id])}
            courseId={filters.course_id}
            userId={filters.user_id}
            enrollmentId={filters.enrollment_id}
            actionRevision={actionRevision}
            focus={browserState.action_focus}
            issueType={browserState.issue_type}
            onClearFocus={clearActionFocus}
            employeeCardHref={employeeCardHref}
            onEmployeeCardOpen={rememberEmployeeCardOrigin}
            courseCatalog={visibleCourseCatalog}
            courseCatalogLoading={courseCatalogLoading}
            courseCatalogError={courseCatalogError}
            courseCatalogTruncated={courseCatalogTruncated}
            onSelectCourse={(courseId) => updateFilters((current) => ({ ...current, course_id: courseId }))}
          />
        </div>
      )}
      {canInspectLearning && !filters.user_id && !filters.enrollment_id && (
        <LearningInsightsPanel
          courseId={filters.course_id}
          departmentId={filters.department_id}
          positionId={filters.position_id}
          dateFrom={filters.date_from}
          dateTo={filters.date_to}
        />
      )}

      {/* Summary */}
      <div className="flex items-center justify-between text-sm text-muted-foreground">
        <div>
          {t('trainingLog.summary.total', { count: total })}
        </div>
        <div className="flex items-center gap-2">
          <span>{t('trainingLog.summary.showing', { from: items.length ? offset + 1 : 0, to: offset + items.length })}</span>
          <Button
            type="button"
            size="sm"
            variant="outline"
            disabled={offset === 0 || loading}
            onClick={() => updatePage(Math.max(1, (browserState.page ?? 1) - 1))}
          >
            {t('common.back')}
          </Button>
          <Button
            type="button"
            size="sm"
            variant="outline"
            disabled={!page || offset + limit >= total || loading}
            onClick={() => updatePage((browserState.page ?? 1) + 1)}
          >
            {t('common.next')}
          </Button>
        </div>
      </div>

      <div ref={journalRecords} role="region" aria-label={t('trainingLog.recordsLabel')} tabIndex={-1}
        className="space-y-4 rounded-xl focus-visible:outline focus-visible:outline-2 focus-visible:outline-ring">
      {isMethodologist && !error && items.length > 0 && (
        <Button type="button" variant="outline" aria-pressed={useTable} onClick={() => setUseTable((current) => !current)}>
          {useTable ? (lang === 'kk' ? 'Карточкалар' : lang === 'en' ? 'Record cards' : 'Карточки записей')
            : (lang === 'kk' ? 'Толық кесте' : lang === 'en' ? 'Full table' : 'Полная таблица')}
        </Button>
      )}
      {isMethodologist && !useTable && !error && items.length > 0 && (
        <RecordList records={items} getId={(row) => row.enrollment_id} title={(row) => row.full_name}
          initialSelectedId={employeeCard?.enrollmentId}
          description={(row) => row.course_title}
          status={(row) => row.computed_status === 'completed' ? t('trainingLog.badge.completed') : `${row.progress_percent}%`}
          detailsLabel={t('nav.trainingLog')} renderDetails={renderJournalRecord} />
      )}
      {/* Full table keeps group export and comparison controls available. */}
      {(!isMethodologist || useTable || error || items.length === 0) && <div>
      <Card>
        <CardContent className="p-0">
          {(loading || !page && !error) && !page ? (
            <div className="p-8 space-y-3">
              <Skeleton className="h-6 w-full" />
              <Skeleton className="h-6 w-full" />
              <Skeleton className="h-6 w-3/4" />
            </div>
          ) : error ? (
            <div role="alert" className="space-y-3 p-8 text-center text-destructive"><p>{error}</p><Button type="button" variant="outline" onClick={() => void fetchPage()}>{m.retry}</Button></div>
          ) : items.length === 0 ? (
            <div className="p-10 text-center">
              <p className="font-medium text-foreground">{t('trainingLog.empty')}</p>
              <p className="mx-auto mt-2 max-w-xl text-sm text-muted-foreground">
                {hasActiveFilters ? t('trainingLog.emptyFilteredHint') : t('trainingLog.emptyHint')}
              </p>
              {hasActiveFilters && (
                <Button type="button" variant="outline" className="mt-4" onClick={resetFilters}>
                  {t('trainingLog.filters.reset')}
                </Button>
              )}
            </div>
          ) : (
            <>
              <div className="divide-y divide-border lg:hidden" data-testid="training-log-mobile-list">
                {items.map((row, index) => renderJournalRecord(row, index))}
              </div>
              <Table
                className="training-log-table-scroll hidden max-w-full rounded-none border-0 lg:block"
                tableClassName="workspace-ledger w-max min-w-[2340px]"
              >
                <thead className="sticky top-0 z-10 bg-card">
                  <tr className="text-left text-xs font-medium text-muted-foreground">
                    {isMethodologist && (
                      <th className="w-12 min-w-12 px-3 py-3">
                        <button
                          type="button"
                          onClick={toggleAllEvidenceSelection}
                          disabled={exportableRows.length === 0}
                          className="rounded p-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                          aria-label={allExportableSelected ? t('trainingLog.evidence.clearSelection') : t('trainingLog.evidence.selectAll')}
                          title={allExportableSelected ? t('trainingLog.evidence.clearSelection') : t('trainingLog.evidence.selectAll')}
                        >
                          {allExportableSelected ? <SquareCheck className="h-4 w-4 text-primary" aria-hidden="true" /> : <Square className="h-4 w-4" aria-hidden="true" />}
                        </button>
                      </th>
                    )}
                    <th className={`${columnClass.fullName} ${isMethodologist ? 'workspace-ledger-name' : ''}`}>{t('trainingLog.table.fullName')}</th>
                    <th className={columnClass.personnelNumber}>{t('trainingLog.table.personnelNumber')}</th>
                    <th className={columnClass.department}>{t('trainingLog.table.department')}</th>
                    <th className={columnClass.position}>{t('trainingLog.table.position')}</th>
                    <th className={columnClass.course}>{t('trainingLog.table.course')}</th>
                    <th className={columnClass.type}>{t('trainingLog.table.type')}</th>
                    <th className={columnClass.status}>{t('trainingLog.table.status')}</th>
                    <th className={columnClass.deadline}>{t('trainingLog.table.deadline')}</th>
                    <th className="w-72 min-w-72 px-4 py-3">{t('trainingLog.table.evidence')}</th>
                    <th className={columnClass.source}>{t('assignmentSources.title')}</th>
                    <th className={columnClass.progress}>{t('trainingLog.table.progress')}</th>
                    <th className={columnClass.score}>{t('trainingLog.table.score')}</th>
                    <th className={columnClass.completedAt}>{t('trainingLog.table.completedAt')}</th>
                    <th className={columnClass.certificate}>{t('trainingLog.table.certificate')}</th>
                    {canInspectLearning && <th className="w-44 min-w-44 px-4 py-3">{t('trainingLog.table.actions')}</th>}
                  </tr>
                </thead>
                <tbody>
                  {items.map((row, idx) => {
                    return (
                    <tr key={`${row.user_id}-${row.course_id}-${idx}`} className="border-t border-border">
                      {isMethodologist && (
                        <td className="w-12 min-w-12 px-3 py-3 align-top">
                          {canExportEvidence(row) ? (
                            <button
                              type="button"
                              onClick={() => toggleEvidenceSelection(row.latest_evidence_event_id as string)}
                              className="rounded p-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                              aria-label={selectedEvidenceIds.has(row.latest_evidence_event_id as string) ? t('trainingLog.evidence.deselect') : t('trainingLog.evidence.select')}
                              title={selectedEvidenceIds.has(row.latest_evidence_event_id as string) ? t('trainingLog.evidence.deselect') : t('trainingLog.evidence.select')}
                            >
                              {selectedEvidenceIds.has(row.latest_evidence_event_id as string) ? <Check className="h-4 w-4 text-primary" aria-hidden="true" /> : <Square className="h-4 w-4" aria-hidden="true" />}
                            </button>
                          ) : <span className="text-muted-foreground">—</span>}
                        </td>
                      )}
                      <td className={`${columnClass.fullName} ${isMethodologist ? 'workspace-ledger-name' : ''}`}>
                        <div className="font-medium text-foreground">
                          {canInspectLearning ? (
                            <Link href={employeeCardHref(row.user_id, row.enrollment_id)} scroll={false} onClick={rememberEmployeeCardOrigin}
                              data-journal-employee-link={row.enrollment_id} className="inline-flex min-h-11 items-center text-primary hover:underline">
                              {row.full_name}
                            </Link>
                          ) : row.full_name}
                        </div>
                        {row.email && (
                          <div className="text-xs text-muted-foreground">{row.email}</div>
                        )}
                      </td>
                      <td className={`${columnClass.personnelNumber} text-sm text-muted-foreground`}>
                        {row.personnel_number || '—'}
                      </td>
                      <td className={`${columnClass.department} text-sm`}>{row.department_name || '—'}</td>
                      <td className={`${columnClass.position} text-sm`}>{row.position_name || '—'}</td>
                      <td className={columnClass.course}>
                        {isMethodologist ? (
                          <button
                            type="button"
                            className="line-clamp-3 text-left text-sm text-primary hover:underline"
                            title={row.course_title}
                            onClick={() => router.push(`/courses/${row.course_id}`)}
                          >
                            {row.course_title}
                          </button>
                        ) : (
                          <span className="line-clamp-3 text-sm" title={row.course_title}>{row.course_title}</span>
                        )}
                      </td>
                      <td className={columnClass.type}>
                        <Badge variant={row.delivery_type === 'scorm' ? 'outline' : 'default'}>
                          {row.delivery_type === 'scorm'
                            ? t('trainingLog.badge.scorm')
                            : t('trainingLog.badge.native')}
                        </Badge>
                      </td>
                      <td className={columnClass.status}>
                        <Badge
                          variant={row.enrollment_status === 'cancelled' || row.enrollment_status === 'superseded' ? 'outline' : row.computed_status === 'completed' ? 'default' : 'secondary'}
                        >
                          {row.enrollment_status === 'cancelled' ? t('trainingLog.history.cancelled') : row.enrollment_status === 'superseded' ? t('trainingLog.history.superseded') : row.computed_status === 'completed'
                            ? t('trainingLog.badge.completed')
                            : row.computed_status === 'in_progress'
                              ? t('trainingLog.badge.inProgress')
                              : t('trainingLog.badge.assigned')}
                        </Badge>
                      </td>
                      <td className={columnClass.deadline}>
                        {(row.assignment_due_at || row.cycle_due_at) ? (
                          <div className="space-y-1">
                            <div className="text-sm tabular-nums text-foreground">{formatDate(row.assignment_due_at || row.cycle_due_at as string)}</div>
                            <DeadlineStatusBadge row={row} t={t} />
                          </div>
                        ) : <span className="text-sm text-muted-foreground">—</span>}
                      </td>
                      <td className="w-72 min-w-72 px-4 py-3 align-top">
                        {row.latest_evidence_event_id ? (
                          <div className="space-y-2">
                            <EvidenceStatusBadge row={row} t={t} />
                            {isMethodologist && canAttachSignedScan(row) && signedScanControl(row.latest_evidence_event_id as string)}
                          </div>
                        ) : <span className="text-sm text-muted-foreground">—</span>}
                      </td>
                      <td className={columnClass.source}>
                        <AssignmentReasonDetails row={row} t={t} />
                      </td>
                      <td className={`${columnClass.progress} text-sm tabular-nums`}>
                        {row.progress_percent}%
                      </td>
                      <td className={`${columnClass.score} text-sm tabular-nums`}>
                        {row.best_score !== null ? `${row.best_score}%` : '—'}
                      </td>
                      <td className={`${columnClass.completedAt} text-sm text-muted-foreground`}>
                        {row.completed_at ? formatDate(row.completed_at) : '—'}
                      </td>
                      <td className={`${columnClass.certificate} text-sm`}>
                        {row.certificate_number ? (
                          <div className="space-y-1">
                            <span className="text-primary">{row.certificate_number}</span>
                            {row.certificate_expires_at && (
                              <p className="text-xs text-muted-foreground">
                                {t('trainingLog.table.certificateValidUntil')}: {formatDate(row.certificate_expires_at)}
                              </p>
                            )}
                            <CertificateStatusBadge status={row.certificate_status} t={t} />
                            {row.evidence_confirmation_status === 'pending' && (
                              <p className="text-xs text-muted-foreground">
                                {t('trainingLog.evidence.certificateIndependent')}
                              </p>
                            )}
                          </div>
                        ) : (
                          <span className="text-muted-foreground">—</span>
                        )}
                      </td>
                      {canInspectLearning && (
                        <td className="w-44 min-w-44 px-4 py-3 align-top">
                          {isMethodologist && (canExportEvidence(row) ? (
                            <div className="flex gap-1">
                              <EvidenceIconButton
                                label={t('trainingLog.evidence.pdf')}
                                icon={<FileDown className="h-4 w-4" aria-hidden="true" />}
                                busy={exportingKey === `${row.latest_evidence_event_id}-pdf`}
                                disabled={exportingKey !== null}
                                onClick={() => void exportEvidence([row.latest_evidence_event_id as string], 'pdf', `${row.latest_evidence_event_id}-pdf`)}
                              />
                              <EvidenceIconButton
                                label={t('trainingLog.evidence.zip')}
                                icon={<Package className="h-4 w-4" aria-hidden="true" />}
                                busy={exportingKey === `${row.latest_evidence_event_id}-zip`}
                                disabled={exportingKey !== null}
                                onClick={() => void exportEvidence([row.latest_evidence_event_id as string], 'zip', `${row.latest_evidence_event_id}-zip`)}
                              />
                              <EvidenceIconButton
                                label={t('trainingLog.evidence.shareButton')}
                                icon={<Link2 className="h-4 w-4" aria-hidden="true" />}
                                busy={false}
                                disabled={exportingKey !== null}
                                onClick={() => setShareEventIds([row.latest_evidence_event_id as string])}
                              />
                            </div>
                          ) : <span className="text-xs text-muted-foreground">{t('trainingLog.evidence.unavailable')}</span>)}
                          <Button type="button" variant="outline" size="sm" className="mt-2" onClick={() => setSelectedEnrollmentId(row.enrollment_id)}>
                            {insightsText('answers')}
                          </Button>
                        </td>
                      )}
                    </tr>
                    );
                  })}
                </tbody>
              </Table>
            </>
          )}
        </CardContent>
      </Card>
      </div>}
      </div>
      <EvidenceShareDialog
        open={shareEventIds !== null}
        eventIds={shareEventIds || []}
        onClose={() => setShareEventIds(null)}
      />
      <LearnerAnswers enrollmentId={selectedEnrollmentId} onClose={() => setSelectedEnrollmentId(null)} />
      {employeeCard && <Modal open placement="end" title={employeeCopy.card} onClose={closeEmployeeCard}>
        <div className="space-y-4">
          <Button type="button" variant="outline" className="min-h-11" onClick={closeEmployeeCard}>
            {employeeCopy.back}
          </Button>
          <EmployeeLearning
            key={`${user?.tenant_id}:${user?.user_id}:${employeeCard.userId}:${employeeCard.enrollmentId}`}
            employeeId={employeeCard.userId}
            enrollmentId={employeeCard.enrollmentId}
            showIdentity
            onActionChanged={() => setActionRevision((current) => current + 1)}
          />
        </div>
      </Modal>}
    </WorkspacePage>
  );
}

function canExportEvidence(row: TrainingLogRow): boolean {
  return Boolean(
    row.latest_evidence_event_id
    && (row.evidence_confirmation_status === 'confirmed' || row.evidence_signed_copy_status === 'accepted')
    && row.evidence_state === 'ready'
  );
}

const REQUIREMENT_STATE_KEYS: Record<RequirementState, TranslationKey> = {
  materialized: 'trainingLog.assignmentReason.materialized',
  missing_enrollment: 'trainingLog.assignmentReason.missing',
  protected_assignment: 'trainingLog.assignmentReason.protected',
  stale_managed_enrollment: 'trainingLog.assignmentReason.stale',
};

function AssignmentReasonDetails({ row, t }: { row: TrainingLogRow; t: ReturnType<typeof useT>['t'] }) {
  const reason = row.assignment_reason;
  const sourceInfo = getAssignmentSourceInfo(reason?.kind || row.enrollment_source);
  return (
    <details>
      <summary className="cursor-help list-none">
        <Badge variant={sourceInfo.managedByRule ? 'secondary' : 'outline'}>
          {t(sourceInfo.labelKey)}
        </Badge>
      </summary>
      <div className="mt-1 min-w-52 space-y-1 text-xs text-muted-foreground">
        <p>{t(sourceInfo.descriptionKey)}</p>
        {reason?.source_name && <p>{t('trainingLog.assignmentReason.source')}: <span className="text-foreground">{reason.source_name}</span></p>}
        {reason && reason.scope_path_names.length > 0 && <p>{t('trainingLog.assignmentReason.scope')}: <span className="text-foreground">{reason.scope_path_names.join(' → ')}</span></p>}
        {row.requirement_state && <p>{t('trainingLog.assignmentReason.state')}: <span className="text-foreground">{t(REQUIREMENT_STATE_KEYS[row.requirement_state])}</span></p>}
      </div>
    </details>
  );
}

function canAttachSignedScan(row: TrainingLogRow): boolean {
  return Boolean(
    row.latest_evidence_event_id
    && row.evidence_procedure_type === 'training'
  );
}

function EvidenceStatusBadge({ row, t }: { row: TrainingLogRow; t: ReturnType<typeof useT>['t'] }) {
  const label = row.evidence_state === 'legal_hold'
    ? t('trainingLog.evidence.legalHold')
    : row.evidence_state === 'revoked'
      ? t('trainingLog.evidence.revoked')
      : row.evidence_signed_copy_status === 'accepted'
        ? 'Подписанный экземпляр принят'
      : row.evidence_confirmation_status === 'pending'
        ? t('trainingLog.evidence.pending')
        : row.evidence_confirmation_status === 'confirmed'
          ? t('trainingLog.evidence.confirmed')
          : t('trainingLog.evidence.incomplete');
  const variant = row.evidence_state === 'revoked'
    ? 'destructive'
    : (row.evidence_confirmation_status === 'confirmed' || row.evidence_signed_copy_status === 'accepted') && row.evidence_state === 'ready'
      ? 'default'
      : 'secondary';
  return <Badge variant={variant}>{label}</Badge>;
}

function DeadlineStatusBadge({ row, t }: { row: Pick<TrainingLogRow, 'cycle_due_at' | 'deadline_status' | 'assignment_due_at' | 'deadline_state'>; t: ReturnType<typeof useT>['t'] }) {
  if (!row.assignment_due_at && !row.cycle_due_at) return null;

  switch (row.deadline_state || row.deadline_status) {
    case 'overdue':
      return <Badge variant="destructive">{t('trainingLog.badge.deadlineOverdue')}</Badge>;
    case 'completed_late':
      return <Badge variant="secondary">{t('trainingLog.badge.completedLate')}</Badge>;
    case 'completed_on_time':
      return <Badge variant="outline">{t('trainingLog.badge.completedOnTime')}</Badge>;
    case 'active':
    case 'upcoming':
      return <Badge variant="outline">{t('trainingLog.badge.deadlineActive')}</Badge>;
    case 'none':
    case 'not_applicable':
    default:
      return null;
  }
}

function CertificateStatusBadge({ status, t }: { status: CertificateStatus | undefined; t: ReturnType<typeof useT>['t'] }) {
  switch (status) {
    case 'active':
      return <Badge variant="outline">{t('trainingLog.badge.certificateActive')}</Badge>;
    case 'expiring':
      return <Badge variant="secondary">{t('trainingLog.badge.certificateExpiring')}</Badge>;
    case 'expired':
      return <Badge variant="destructive">{t('trainingLog.badge.certificateExpired')}</Badge>;
    case 'revoked':
      return <Badge variant="destructive">{t('trainingLog.badge.certificateRevoked')}</Badge>;
    case 'none':
    default:
      return null;
  }
}

function EvidenceIconButton({
  label,
  icon,
  busy,
  disabled,
  onClick,
}: {
  label: string;
  icon: React.ReactNode;
  busy: boolean;
  disabled: boolean;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      disabled={disabled}
      onClick={onClick}
      className="inline-flex h-9 w-9 items-center justify-center rounded-md border border-input text-foreground hover:bg-accent disabled:pointer-events-none disabled:opacity-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
    >
      {busy ? <RefreshCw className="h-4 w-4 animate-spin" aria-hidden="true" /> : icon}
    </button>
  );
}

function EvidenceDownloadButton({
  label,
  icon,
  busy,
  disabled,
  onClick,
}: {
  label: string;
  icon: React.ReactNode;
  busy: boolean;
  disabled: boolean;
  onClick: () => void;
}) {
  return (
    <Button type="button" variant="outline" size="sm" disabled={disabled} onClick={onClick}>
      {busy ? <RefreshCw className="mr-2 h-4 w-4 animate-spin" aria-hidden="true" /> : icon}
      <span className="ml-2">{label}</span>
    </Button>
  );
}

function SummaryCard({ label, value, onClick, selected }: { label: string; value: number | null; onClick: () => void; selected: boolean }) {
  return (
    <button type="button" onClick={onClick} disabled={value === null} aria-pressed={selected} className={`min-w-0 rounded-xl border bg-card p-4 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:opacity-70 ${selected ? 'border-primary/40' : 'border-border hover:border-primary/30'}`}>
        <div className="text-xs font-medium text-muted-foreground">{label}</div>
        <div className="mt-1 text-2xl font-semibold tabular-nums text-foreground">{value ?? '—'}</div>
    </button>
  );
}

function SelectField(props: {
  label: string;
  value: string;
  options: Array<{ value: string; label: string }>;
  onChange: (v: string) => void;
}) {
  return (
    <div>
      <label className="block text-xs font-medium text-muted-foreground mb-1">
        {props.label}
      </label>
      <select
        aria-label={props.label}
        value={props.value}
        onChange={(e) => props.onChange(e.target.value)}
        className="w-full h-10 rounded-md border border-input bg-background px-3 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
      >
        {props.options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
    </div>
  );
}

function DateField(props: {
  label: string;
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <div>
      <label className="block text-xs font-medium text-muted-foreground mb-1">
        {props.label}
      </label>
      <DateInput
        value={props.value}
        onChange={props.onChange}
        aria-label={props.label}
      />
    </div>
  );
}

function formatDate(iso: string): string {
  try {
    const d = new Date(iso);
    return d.toLocaleDateString('ru-RU', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    });
  } catch {
    return iso;
  }
}
