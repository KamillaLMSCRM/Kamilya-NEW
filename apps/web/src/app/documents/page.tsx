'use client';

import { Suspense, useCallback, useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import { sourceReviewHref } from '@/features/source-editorial-review/contract';
import { sourceReviewCopy } from '@/features/source-editorial-review/copy';
import { useRouter, useSearchParams } from 'next/navigation';
import { withWorkspaceReturn } from '@/lib/workspaceReturn';
import {
  AlertCircle,
  ArrowRight,
  Download,
  File,
  FileImage,
  FileText,
  Film,
  FolderOpen,
  Loader2,
  Plus,
  RefreshCw,
  RotateCw,
  Search,
  Trash2,
  Upload,
} from 'lucide-react';

import { toast } from '@/components/ui/Toast';
import { Modal } from '@/components/ui/modal';
import { useConfirm } from '@/components/ui/ConfirmDialog';
import {
  AsyncOperationStatus,
  resolveAsyncOperationState,
  type AsyncOperation,
} from '@/components/ui/AsyncOperationStatus';
import { useT } from '@/i18n/useT';
import { api } from '@/lib/api';
import type { AIGenerationJob } from '@/lib/aiGenerationJobs';
import {
  DOCUMENT_INDEX_STREAM_LIMIT, isOperationActive, OperationStatusWatcher,
} from '@/features/ai-generation/operationStatusWatcher';
import { documentProcessingErrorMessage } from '@/lib/documentProcessingErrors';
import { DOCUMENT_UPLOAD_ACCEPT, documentUploadFile } from '@/lib/documentUpload';
import { useDebounce } from '@/lib/useDebounce';
import { useAuthStore } from '@/store/authStore';
import { SourceActualityPanel } from '@/features/source-actuality/SourceActualityPanel';
import { DocumentInspection } from '@/features/learning-workspace/DocumentInspection';
import { workspaceCopy } from '@/features/learning-workspace/copy';
import { WorkspacePage, WorkspacePageHeader, WorkspacePanel, WorkspaceToolbar } from '@/features/workspace-design';
import {
  documentDeleteError,
  getDuplicateDocumentConflict,
  isDocumentIndexing,
  type DocumentCatalogItem,
  type DocumentCatalogResponse,
  type DocumentCategory,
  type DocumentIndexStatus,
  type DocumentJobAccepted,
  type DocumentLifecycleStatus,
  type DocumentUsageResponse,
} from '@/lib/documentCatalog';

const PAGE_SIZE = 25;

const formatDocumentDateTime = (value: string) => {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '—';
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'short',
    timeStyle: 'short',
  }).format(date);
};

interface DocumentBackgroundOperation {
  streaming: boolean;
  watching: boolean;
  observation: number;
  document: DocumentCatalogItem;
  jobId: string;
  job: AsyncOperation;
}

interface YouTubeImportAccepted {
  job_id: string;
  status_url: string;
}

interface YouTubeImportStatus {
  status: 'pending' | 'ready' | 'failed';
  message: string;
  idempotent_reuse: boolean;
  document_id?: string | null;
  error?: { message_ru?: string } | null;
}

interface YouTubeAnalysisStatus {
  status: 'pending' | 'ready' | 'failed';
  message: string;
  preview?: {
    title: string;
    channel?: string | null;
    summary: string;
    language: string;
    is_auto_generated: boolean;
    duration_seconds?: number | null;
    recommended_course_format: 'brief' | 'standard' | 'detailed';
    quality_warnings: string[];
  } | null;
  error?: { message_ru?: string } | null;
}

export default function DocumentsPage() {
  const actor = useAuthStore((state) => state.user);
  const session = useAuthStore((state) => Boolean(state.accessToken));
  const sessionEpoch = useAuthStore((state) => state.sessionEpoch);
  const scope = JSON.stringify([actor?.user_id, actor?.tenant_id, actor?.role, actor?.impersonated_by, actor?.impersonated_role, session, sessionEpoch]);
  return <Suspense fallback={null}><ScopedDocumentsPage key={scope} /></Suspense>;
}

function ScopedDocumentsPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { t, tp, lang } = useT();
  const user = useAuthStore((state) => state.user);
  const accessToken = useAuthStore((state) => state.accessToken);
  const inspectionScope = JSON.stringify([user?.tenant_id, user?.user_id, user?.role, accessToken]);
  const m = workspaceCopy(lang);
  const [sourceInspection, setSourceInspection] = useState<{ scope: string; documentId: string } | null>(null);
  const { confirm, dialog } = useConfirm();
  const fileRef = useRef<HTMLInputElement>(null);
  const chooseFileRef = useRef<HTMLButtonElement>(null);
  const uploadTriggerRef = useRef<HTMLButtonElement>(null);
  const alive = useRef(true);
  useEffect(() => { alive.current = true; return () => { alive.current = false; }; }, []);
  const [documents, setDocuments] = useState<DocumentCatalogItem[]>([]);
  const inspectedDocument = sourceInspection?.scope === inspectionScope ? documents.find((item) => item.id === sourceInspection.documentId) : null;
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [loadError, setLoadError] = useState('');
  const [nextCursor, setNextCursor] = useState<string | null>(null);
  const [hasMore, setHasMore] = useState(false);
  const [documentId, setDocumentId] = useState(() => {
    if (typeof window === 'undefined') return null;
    const id = new URLSearchParams(window.location.search).get('document_id');
    return id && /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(id) ? id : null;
  });
  const clearDocumentFocus = () => {
    setDocumentId(null);
    const url = new URL(window.location.href);
    url.searchParams.delete('document_id');
    window.history.replaceState(window.history.state, '', url);
  };
  const requestedSearch = searchParams.get('q') ?? '';
  const requestedCategory = searchParams.get('category');
  const requestedStatus = searchParams.get('status');
  const requestedLifecycle = searchParams.get('lifecycle');
  const [search, setSearch] = useState(requestedSearch);
  const debouncedSearch = useDebounce(search, 250);
  const [categoryFilter, setCategoryFilter] = useState<'all' | DocumentCategory>('all');
  const [statusFilter, setStatusFilter] = useState<'all' | DocumentIndexStatus>('all');
  const [lifecycleFilter, setLifecycleFilter] = useState<DocumentLifecycleStatus>('active');
  useEffect(() => {
    setSearch(requestedSearch);
    setCategoryFilter(requestedCategory === 'general' || requestedCategory === 'job_instruction' ? requestedCategory : 'all');
    setStatusFilter(requestedStatus === 'ready' || requestedStatus === 'partial' || requestedStatus === 'processing' || requestedStatus === 'failed' ? requestedStatus : 'all');
    setLifecycleFilter(requestedLifecycle === 'deletion_pending' || requestedLifecycle === 'delete_failed' ? requestedLifecycle : 'active');
  }, [requestedCategory, requestedLifecycle, requestedSearch, requestedStatus]);
  const catalogFilters = new URLSearchParams();
  if (documentId) catalogFilters.set('document_id', documentId);
  if (search.trim()) catalogFilters.set('q', search.trim());
  if (categoryFilter !== 'all') catalogFilters.set('category', categoryFilter);
  if (statusFilter !== 'all') catalogFilters.set('status', statusFilter);
  if (lifecycleFilter !== 'active') catalogFilters.set('lifecycle', lifecycleFilter);
  const catalogReturn = catalogFilters.size ? `/documents?${catalogFilters}` : null;
  const hasCatalogFilters = Boolean(documentId || search.trim()) || categoryFilter !== 'all' || statusFilter !== 'all';
  const emptyTitle = hasCatalogFilters ? t('documents.noMatches')
    : lifecycleFilter === 'delete_failed' ? t('documents.noAttention')
    : lifecycleFilter === 'deletion_pending' ? t('documents.noneDeleting')
    : t('documents.noDocuments');
  const emptyHint = hasCatalogFilters ? t('documents.noMatchesHint')
    : lifecycleFilter === 'delete_failed' ? t('documents.noAttentionHint')
    : lifecycleFilter === 'deletion_pending' ? t('documents.noneDeletingHint')
    : t('documents.noDocumentsHint');

  const [showUpload, setShowUpload] = useState(false);
  const [youtubeEnabled, setYoutubeEnabled] = useState(false);
  const [showYoutubeImport, setShowYoutubeImport] = useState(false);
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [youtubeLanguage, setYoutubeLanguage] = useState<'ru' | 'kk' | 'en'>('ru');
  const [youtubeImporting, setYoutubeImporting] = useState(false);
  const [youtubeAnalysisJobId, setYoutubeAnalysisJobId] = useState<string | null>(null);
  const [youtubeAnalysis, setYoutubeAnalysis] = useState<NonNullable<YouTubeAnalysisStatus['preview']> | null>(null);
  const [versionSource, setVersionSource] = useState<DocumentCatalogItem | null>(null);
  const [duplicateConflict, setDuplicateConflict] = useState<{
    id: string;
    title: string;
    filename: string;
    version: number;
  } | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState<DocumentCategory>('general');
  const [uploading, setUploading] = useState(false);
  const [uploadStartedAt, setUploadStartedAt] = useState<string | null>(null);
  const [backgroundOperation, setBackgroundOperation] = useState<DocumentBackgroundOperation | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [reindexingId, setReindexingId] = useState<string | null>(null);
  const [downloadingId, setDownloadingId] = useState<string | null>(null);
  const [usageDocument, setUsageDocument] = useState<DocumentCatalogItem | null>(null);
  const [usageData, setUsageData] = useState<DocumentUsageResponse | null>(null);
  const [usageLoading, setUsageLoading] = useState(false);

  const fetchDocuments = useCallback(async (append = false, cursor?: string | null) => {
    append ? setLoadingMore(true) : setLoading(true);
    setLoadError('');
    try {
      const params = new URLSearchParams({
        limit: String(PAGE_SIZE),
        include: 'usages_summary',
      });
      if (documentId) params.set('document_id', documentId);
      if (debouncedSearch.trim()) params.set('q', debouncedSearch.trim());
      if (categoryFilter !== 'all') params.set('category', categoryFilter);
      if (statusFilter !== 'all') params.set('index_status', statusFilter);
      params.set('lifecycle_status', lifecycleFilter);
      if (cursor) params.set('cursor', cursor);
      const response = await api.get<DocumentCatalogResponse>(`/v1/documents/catalog?${params.toString()}`);
      if (!alive.current) return;
      setDocuments((current) => append ? [...current, ...response.data.items] : response.data.items);
      setNextCursor(response.data.page.next_cursor);
      setHasMore(response.data.page.has_more);
    } catch (error) {
      if (!alive.current) return;
      console.error('Document catalog load failed', error);
      setLoadError(t('documents.loadFailed'));
    } finally {
      if (alive.current) { setLoading(false); setLoadingMore(false); }
    }
  }, [categoryFilter, debouncedSearch, documentId, lifecycleFilter, statusFilter, t]);

  useEffect(() => {
    void fetchDocuments();
  }, [fetchDocuments]);

  useEffect(() => {
    api.get<{ enabled: boolean }>('/v1/youtube/limits')
      .then((response) => setYoutubeEnabled(Boolean(response.data.enabled)))
      .catch(() => setYoutubeEnabled(false));
  }, []);

  useEffect(() => {
    if (!youtubeEnabled) return;
    const requestedImport = new URLSearchParams(window.location.search).get('import');
    if (requestedImport === 'youtube') setShowYoutubeImport(true);
  }, [youtubeEnabled]);

  const indexingRows = documents
    .filter((item) => isDocumentIndexing(item.index) && item.index.job_id
      && item.index.job_id !== backgroundOperation?.jobId)
    .slice(0, Math.max(0, DOCUMENT_INDEX_STREAM_LIMIT - Number(backgroundOperation?.watching ?? false)));
  const hasUntrackedIndexing = documents.some((item) => isDocumentIndexing(item.index)
    && !indexingRows.includes(item)
    && !(backgroundOperation?.watching && backgroundOperation.streaming
      && item.index.job_id === backgroundOperation.jobId));

  useEffect(() => {
    if (!hasUntrackedIndexing) return;
    const timer = window.setInterval(() => void fetchDocuments(), 10_000);
    return () => window.clearInterval(timer);
  }, [fetchDocuments, hasUntrackedIndexing]);

  const resetUpload = () => {
    setShowUpload(false);
    setVersionSource(null);
    setDuplicateConflict(null);
    setSelectedFile(null);
    setTitle('');
    setDescription('');
    setCategory('general');
    setDragOver(false);
  };

  const openUpload = (source?: DocumentCatalogItem) => {
    setVersionSource(source || null);
    setDuplicateConflict(null);
    setSelectedFile(null);
    setTitle(source?.title || '');
    setDescription(source?.description || '');
    setCategory(source?.category || 'general');
    setShowUpload(true);
  };

  const chooseFile = (file?: File) => {
    if (!file) return;
    setDuplicateConflict(null);
    const accepted = documentUploadFile(file);
    setSelectedFile(accepted);
    if (!accepted) {
      toast.error(t('documents.uploadFailed'), { description: t('documents.allowedTypes') });
      return;
    }
    setTitle((current) => current || file.name.replace(/\.[^/.]+$/, ''));
  };

  const handleUpload = async () => {
    if (!selectedFile) return;
    setUploading(true);
    setUploadStartedAt(new Date().toISOString());
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('title', title.trim() || selectedFile.name);
    formData.append('description', description.trim());
    formData.append('category', category);
    if (versionSource) formData.append('new_version_of', versionSource.id);
    try {
      await api.post('/v1/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      resetUpload();
      toast.success(t('documents.uploadSuccess'));
      await fetchDocuments();
      // Refreshing the catalog replaces the row that opened a version upload.
      if (versionSource && document.activeElement === document.body) uploadTriggerRef.current?.focus();
    } catch (error: any) {
      const duplicate = getDuplicateDocumentConflict(error);
      if (duplicate) {
        setDuplicateConflict(duplicate);
        return;
      }
      const detail = error?.response?.data?.details ?? error?.response?.data?.detail;
      toast.error(t('documents.uploadFailed'), {
        description: typeof detail === 'string' ? detail : t('documents.uploadFailedHint'),
      });
    } finally {
      setUploading(false);
      setUploadStartedAt(null);
    }
  };

  const handleYoutubeAnalyze = async () => {
    if (!youtubeUrl.trim()) return;
    setYoutubeImporting(true);
    try {
      setYoutubeAnalysis(null);
      const accepted = await api.post<YouTubeImportAccepted>('/v1/youtube/analyze', {
        url: youtubeUrl.trim(),
        preferred_languages: [youtubeLanguage],
      });
      for (let attempt = 0; attempt < 60; attempt += 1) {
        await new Promise((resolve) => window.setTimeout(resolve, 2000));
        const current = await api.get<YouTubeAnalysisStatus>(accepted.data.status_url.replace('/api', ''));
        if (current.data.status === 'ready') {
          if (!current.data.preview) throw new Error(t('documents.youtubeImportFailed'));
          setYoutubeAnalysisJobId(accepted.data.job_id);
          setYoutubeAnalysis(current.data.preview);
          return;
        }
        if (current.data.status === 'failed') {
          throw new Error(current.data.error?.message_ru || current.data.message);
        }
      }
      throw new Error(t('documents.youtubeTimeout'));
    } catch (error: any) {
      const detail = error?.response?.data?.detail;
      const message = detail?.message_ru || error?.message || t('documents.youtubeImportFailed');
      toast.error(t('documents.youtubeImportFailed'), { description: message });
    } finally {
      setYoutubeImporting(false);
    }
  };

  const handleYoutubeConfirm = async (action: 'create_course' | 'save_captions') => {
    if (!youtubeAnalysisJobId) return;
    setYoutubeImporting(true);
    try {
      const accepted = await api.post<YouTubeImportAccepted>(`/v1/youtube/analyses/${youtubeAnalysisJobId}/confirm`, { action });
      for (let attempt = 0; attempt < 60; attempt += 1) {
        await new Promise((resolve) => window.setTimeout(resolve, 2000));
        const current = await api.get<YouTubeImportStatus>(accepted.data.status_url.replace('/api', ''));
        if (current.data.status === 'ready') {
          if (!current.data.document_id) throw new Error(t('documents.youtubeImportFailed'));
          toast.success(current.data.idempotent_reuse ? t('documents.youtubeReuseSuccess') : t('documents.youtubeImportSuccess'));
          setShowYoutubeImport(false);
          setYoutubeUrl('');
          setYoutubeAnalysis(null);
          setYoutubeAnalysisJobId(null);
          if (action === 'create_course') router.push(`/ai/generate?document_id=${encodeURIComponent(current.data.document_id)}`);
          else await fetchDocuments();
          return;
        }
        if (current.data.status === 'failed') throw new Error(current.data.error?.message_ru || current.data.message);
      }
      throw new Error(t('documents.youtubeTimeout'));
    } catch (error: any) {
      const detail = error?.response?.data?.detail;
      toast.error(t('documents.youtubeImportFailed'), { description: detail?.message_ru || detail?.message || error?.message || t('documents.youtubeImportFailed') });
    } finally {
      setYoutubeImporting(false);
    }
  };

  const refreshIndex = (documentId: string, jobId: string) => {
    setDocuments((items) => items.map((item) => (
      item.id === documentId && item.index.job_id === jobId
        ? { ...item, index: { ...item.index, job_id: null } } : item
    )));
    void fetchDocuments();
  };

  const updateBackgroundOperation = (operation: DocumentBackgroundOperation, job: AIGenerationJob) => {
    const watching = isOperationActive(job);
    setBackgroundOperation((current) => current?.jobId === operation.jobId
      ? { ...current, job, watching } : current);
    if (watching) return;
    if (job.status === 'completed') {
      toast.success(t('documents.reindexCompleted'));
    } else {
      toast.error(t('documents.backgroundJobFailed'), {
        description: job.message || t('documents.retry'),
      });
    }
    refreshIndex(operation.document.id, operation.jobId);
  };

  const handleReindex = async (document: DocumentCatalogItem) => {
    setReindexingId(document.id);
    try {
      const response = await api.post<DocumentJobAccepted>(
        `/v1/documents/${document.id}/reindex`
      );
      setDocuments((items) => items.map((item) => (
        item.id === document.id
          ? {
              ...item,
              index: {
                ...item.index,
                status: 'processing',
                revision: response.data.revision || item.index.revision,
                job_id: response.data.status_stream_available ? response.data.job_id : null,
                error_code: null,
                message: null,
              },
            }
          : item
      )));
      const startedAt = new Date().toISOString();
      setBackgroundOperation({
        document,
        jobId: response.data.job_id,
        streaming: response.data.status_stream_available === true,
        watching: true,
        observation: 0,
        job: {
          status: 'pending',
          stage: 'queued',
          progress: 0,
          message: t('documents.reindexStarted'),
          created_at: startedAt,
          updated_at: startedAt,
        },
      });
      toast.success(t('documents.reindexStarted'), { description: document.title });
    } catch (error) {
      toast.error(t('documents.reindexFailed'), {
        description: documentDeleteError(
          error,
          (count) => tp('common.counts.object', count)
        ),
      });
    } finally {
      setReindexingId(null);
    }
  };

  const retryBackgroundOperation = () => {
    if (!backgroundOperation) return;
    const state = resolveAsyncOperationState(backgroundOperation.job);
    if (state === 'stalled') {
      setBackgroundOperation((current) => current && !current.watching
        ? { ...current, watching: true, observation: current.observation + 1 } : current);
      return;
    }
    void handleReindex(backgroundOperation.document);
  };

  const firstBackgroundError = backgroundOperation?.job.errors?.[0];
  const backgroundErrorCode = (
    typeof firstBackgroundError === 'string' ? null : firstBackgroundError?.code
  ) || backgroundOperation?.document.index.error_code;
  const sourceBlobMissing = backgroundErrorCode === 'source_blob_missing';
  const ocrRequired = backgroundErrorCode === 'ocr_required';
  const displayedBackgroundJob = backgroundOperation && ocrRequired
    ? {
        ...backgroundOperation.job,
        message: t('documents.ocrRequiredHint'),
      }
    : backgroundOperation?.job;

  const handleDownload = async (document: DocumentCatalogItem) => {
    setDownloadingId(document.id);
    try {
      const response = await api.get(`/v1/documents/${document.id}/download`, {
        responseType: 'blob',
      });
      if (!alive.current) return;
      const href = URL.createObjectURL(response.data);
      const anchor = window.document.createElement('a');
      anchor.href = href;
      anchor.download = document.filename;
      anchor.click();
      URL.revokeObjectURL(href);
    } catch (error) {
      if (!alive.current) return;
      console.error('Document download failed', error);
      toast.error(t('documents.downloadFailed'));
    } finally {
      if (alive.current) setDownloadingId(null);
    }
  };

  const openUsages = async (document: DocumentCatalogItem) => {
    setUsageDocument(document);
    setUsageData(null);
    setUsageLoading(true);
    try {
      const response = await api.get<DocumentUsageResponse>(
        `/v1/documents/${document.id}/usages?limit=100`
      );
      if (!alive.current) return;
      setUsageData(response.data);
    } catch (error) {
      if (!alive.current) return;
      console.error('Document usages load failed', error);
      toast.error(t('documents.usagesLoadFailed'));
      setUsageDocument(null);
    } finally {
      if (alive.current) setUsageLoading(false);
    }
  };

  const handleDelete = async (document: DocumentCatalogItem) => {
    const ok = await confirm({
      title: t('dialogs.confirmDeleteDocument'),
      message: document.title,
      variant: 'danger',
      confirmLabel: t('dialogs.delete'),
    });
    if (!ok) return;
    setDeletingId(document.id);
    try {
      await api.delete(`/v1/documents/${document.id}`);
      setDocuments((items) => items.filter((item) => item.id !== document.id));
      toast.success(t('documents.deleteStarted'), { description: document.title });
    } catch (error) {
      const detail = (error as any)?.response?.data?.details
        ?? (error as any)?.response?.data?.detail;
      if (detail?.code === 'document_in_use') {
        await openUsages(document);
      }
      toast.error(t('documents.deleteFailed'), {
        description: documentDeleteError(
          error,
          (count) => tp('common.counts.object', count)
        ),
        duration: 7000,
      });
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <WorkspacePage id="documents">
      <WorkspacePageHeader title={t('documents.title')} icon={<FolderOpen />} description={<><p>{t('documents.subtitle')}</p><p className="mt-2">{m.sourceIntro}</p></>} actions={
        <div className="flex flex-wrap gap-2">
          {youtubeEnabled && (
            <button
              type="button"
              onClick={() => setShowYoutubeImport(true)}
              className="inline-flex min-h-10 items-center justify-center gap-2 rounded-lg border border-border bg-card px-4 py-2 text-sm font-medium text-foreground transition-colors hover:bg-muted"
            >
              <Film className="h-4 w-4" aria-hidden="true" />
              {t('documents.youtubeImport')}
            </button>
          )}
          <button
            ref={uploadTriggerRef}
            type="button"
            onClick={() => openUpload()}
            className="inline-flex min-h-11 items-center justify-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground transition-colors hover:bg-primary/90"
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
            {t('documents.upload')}
          </button>
        </div>
      } />

      {uploading && uploadStartedAt && (
        <AsyncOperationStatus
          operation={{
            status: 'running',
            message: selectedFile?.name,
            created_at: uploadStartedAt,
            updated_at: uploadStartedAt,
          }}
          title={t('documents.uploading')}
          labels={{
            queued: t('asyncOperation.queued'),
            running: t('asyncOperation.running'),
            completed: t('asyncOperation.completed'),
            failed: t('asyncOperation.failed'),
            cancelled: t('asyncOperation.cancelled'),
            interrupted: t('asyncOperation.interrupted'),
            stalled: t('asyncOperation.stalled'),
          }}
        />
      )}

      {indexingRows.map((item) => (
        <OperationStatusWatcher
          key={item.index.job_id}
          jobId={item.index.job_id!}
          preferStream
          pollMs={10000}
          onStatus={(job) => {
            if (!isOperationActive(job)) refreshIndex(item.id, job.id);
          }}
          onUnavailable={() => refreshIndex(item.id, item.index.job_id!)}
        />
      ))}
      {backgroundOperation?.watching && (
        <OperationStatusWatcher
          key={backgroundOperation.jobId + ':' + backgroundOperation.observation}
          jobId={backgroundOperation.jobId}
          preferStream={backgroundOperation.streaming}
          pollMs={5000}
          onStatus={(job) => updateBackgroundOperation(backgroundOperation, job)}
          onUnavailable={() => {
            setBackgroundOperation((current) => current?.jobId === backgroundOperation.jobId
              ? { ...current, watching: false } : current);
            toast.error(t('documents.backgroundJobFailed'));
            refreshIndex(backgroundOperation.document.id, backgroundOperation.jobId);
          }}
        />
      )}
      {backgroundOperation && (
        <AsyncOperationStatus
          operation={displayedBackgroundJob || backgroundOperation.job}
          stalledAfterMs={300_000}
          title={`${t('documents.reindex')}: ${backgroundOperation.document.title}`}
          labels={{
            queued: t('asyncOperation.queued'),
            running: t('asyncOperation.running'),
            completed: t('asyncOperation.completed'),
            failed: t('asyncOperation.failed'),
            cancelled: t('asyncOperation.cancelled'),
            interrupted: t('asyncOperation.interrupted'),
            stalled: t('asyncOperation.stalled'),
          }}
          retryLabel={
            sourceBlobMissing
              ? t('documents.uploadNewVersion')
              : resolveAsyncOperationState(backgroundOperation.job) === 'stalled'
              ? t('asyncOperation.checkAgain')
              : t('asyncOperation.retry')
          }
          retryIcon={sourceBlobMissing ? 'upload' : 'retry'}
          onRetry={
            sourceBlobMissing
              ? () => openUpload(backgroundOperation.document)
              : retryBackgroundOperation
          }
        />
      )}

      <WorkspacePanel padded={false} aria-label={t('documents.libraryViews')}>
      <WorkspaceToolbar className="rounded-b-none border-0 border-b p-4 sm:p-5">
      <div className="flex w-full flex-wrap gap-1" role="group" aria-label={t('documents.libraryViews')}>
        {([
          ['active', t('documents.activeDocuments')],
          ['delete_failed', t('documents.requiresAttention')],
          ['deletion_pending', t('documents.deletingDocuments')],
        ] as Array<[DocumentLifecycleStatus, string]>).map(([value, label]) => (
          <button
            key={value}
            type="button"
            aria-pressed={lifecycleFilter === value}
            onClick={() => setLifecycleFilter(value)}
            className={`min-h-11 rounded-lg px-3 py-2 text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
              lifecycleFilter === value
                ? 'bg-primary text-primary-foreground'
                : 'text-muted-foreground hover:bg-muted hover:text-foreground'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {documentId && <button type="button" onClick={clearDocumentFocus}
        className="w-fit rounded-lg border border-border px-3 py-2 text-sm text-primary hover:bg-muted">
        {t('documents.clearFilters')}
      </button>}
      <div className="grid w-full min-w-0 gap-3 md:grid-cols-2 xl:grid-cols-[minmax(240px,1fr)_minmax(160px,220px)_minmax(160px,220px)]">
        <label className="relative min-w-0 md:col-span-2 xl:col-span-1">
          <span className="sr-only">{t('documents.search')}</span>
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder={t('documents.searchPlaceholder')}
            className="h-10 w-full rounded-lg border border-border bg-background pl-9 pr-3 text-sm outline-none transition-colors focus:border-primary"
          />
        </label>
        <select
          value={categoryFilter}
          onChange={(event) => setCategoryFilter(event.target.value as 'all' | DocumentCategory)}
          className="h-10 rounded-lg border border-border bg-background px-3 text-sm outline-none focus:border-primary"
          aria-label={t('documents.category')}
        >
          <option value="all">{t('documents.allCategories')}</option>
          <option value="general">{t('documents.categoryGeneral')}</option>
          <option value="job_instruction">{t('documents.categoryInstruction')}</option>
        </select>
        <select
          value={statusFilter}
          onChange={(event) => setStatusFilter(event.target.value as 'all' | DocumentIndexStatus)}
          className="h-10 rounded-lg border border-border bg-background px-3 text-sm outline-none focus:border-primary"
          aria-label={t('documents.indexStatus')}
        >
          <option value="all">{t('documents.allStatuses')}</option>
          <option value="ready">{t('documents.statusReady')}</option>
          <option value="partial">{t('documents.statusPartial')}</option>
          <option value="processing">{t('documents.statusProcessing')}</option>
          <option value="failed">{t('documents.statusFailed')}</option>
        </select>
      </div>
      </WorkspaceToolbar>

      {loading ? (
        <div className="flex min-h-48 items-center justify-center" aria-label={t('common.loading')}>
          <Loader2 className="h-7 w-7 animate-spin text-primary" />
        </div>
      ) : loadError ? (
        <div className="flex min-h-48 flex-col items-center justify-center gap-3 border border-destructive/30 bg-destructive/5 p-6 text-center">
          <AlertCircle className="h-7 w-7 text-destructive" />
          <p className="text-sm text-destructive">{loadError}</p>
          <button
            type="button"
            onClick={() => void fetchDocuments()}
            className="inline-flex items-center gap-2 rounded-lg border border-border px-3 py-2 text-sm hover:bg-muted"
          >
            <RefreshCw className="h-4 w-4" />
            {t('documents.retry')}
          </button>
        </div>
      ) : documents.length === 0 ? (
        <div className="flex min-h-48 flex-col items-center justify-center gap-2 border border-dashed border-border p-6 text-center">
          <FolderOpen className="h-10 w-10 text-muted-foreground" />
          <p className="text-sm font-medium text-foreground">{emptyTitle}</p>
          <p className="text-xs text-muted-foreground">{emptyHint}</p>
          {(hasCatalogFilters || lifecycleFilter !== 'active') && (
            <button type="button" className="mt-2 rounded-lg border border-border px-3 py-2 text-sm hover:bg-muted"
              onClick={() => {
                if (documentId) clearDocumentFocus();
                const url = new URL(window.location.href);
                for (const key of ['q', 'category', 'status', 'lifecycle']) url.searchParams.delete(key);
                window.history.replaceState(window.history.state, '', url);
                setSearch('');
                setCategoryFilter('all');
                setStatusFilter('all');
                setLifecycleFilter('active');
              }}>
              {t('documents.clearFilters')}
            </button>
          )}
        </div>
      ) : (
        <div className="overflow-hidden rounded-b-2xl bg-card">
          <div className="hidden grid-cols-[minmax(240px,1fr)_145px_145px_90px_105px_168px] gap-3 border-b border-border bg-muted/40 px-4 py-2 text-xs font-semibold text-muted-foreground 2xl:grid">
            <span>{t('documents.name')}</span>
            <span>{t('documents.category')}</span>
            <span>{t('documents.indexStatus')}</span>
            <span>{t('documents.version')}</span>
            <span>{t('documents.usedIn')}</span>
            <span className="text-right">{t('documents.actions')}</span>
          </div>
          {documents.map((document) => (
            <DocumentRow
              catalogReturn={catalogReturn}
              key={document.id}
              document={document}
              deleting={deletingId === document.id}
              reindexing={reindexingId === document.id}
              downloading={downloadingId === document.id}
              onDelete={() => void handleDelete(document)}
              onDownload={() => void handleDownload(document)}
              onReindex={() => void handleReindex(document)}
              onUploadVersion={() => openUpload(document)}
              onOpenUsages={() => void openUsages(document)}
              onInspect={() => setSourceInspection({ scope: inspectionScope, documentId: document.id })}
              formatSize={formatSize}
              t={t}
            />
          ))}
        </div>
      )}

      {hasMore && !loading && !loadError && (
        <div className="flex justify-center border-t border-border p-4">
          <button
            type="button"
            disabled={loadingMore}
            onClick={() => void fetchDocuments(true, nextCursor)}
            className="inline-flex min-h-10 items-center gap-2 rounded-lg border border-border px-4 py-2 text-sm font-medium hover:bg-muted disabled:opacity-50"
          >
            {loadingMore && <Loader2 className="h-4 w-4 animate-spin" />}
            {t('documents.loadMore')}
          </button>
        </div>
      )}
      </WorkspacePanel>

      {user?.role === 'methodologist' && <div className="min-w-0 border-t border-border pt-6" data-workspace-secondary="source-actuality"><SourceActualityPanel userId={user.user_id} isImpersonating={Boolean(user.impersonated_by)} catalogDocuments={documents} /></div>}

      {showYoutubeImport && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-black/40" aria-hidden="true" />
          <section className="relative z-10 w-full max-w-lg rounded-lg bg-card p-5 shadow-card-lg" role="dialog" aria-modal="true" aria-labelledby="youtube-import-title">
            <h2 id="youtube-import-title" className="font-display text-lg font-bold">{t('documents.youtubeImportTitle')}</h2>
            <p className="mt-1 text-sm text-muted-foreground">{t('documents.youtubeImportHint')}</p>
            <div className="mt-4 grid gap-3">
              <label className="grid gap-1 text-sm">
                <span className="font-medium">{t('documents.youtubeUrl')}</span>
                <input
                  type="url"
                  value={youtubeUrl}
                  disabled={youtubeImporting}
                  onChange={(event) => setYoutubeUrl(event.target.value)}
                  placeholder="https://www.youtube.com/watch?v=..."
                  className="h-10 rounded-lg border border-border bg-background px-3 outline-none focus:border-primary disabled:opacity-60"
                />
              </label>
              <label className="grid gap-1 text-sm">
                <span className="font-medium">{t('documents.youtubeLanguage')}</span>
                <select
                  value={youtubeLanguage}
                  disabled={youtubeImporting}
                  onChange={(event) => setYoutubeLanguage(event.target.value as 'ru' | 'kk' | 'en')}
                  className="h-10 rounded-lg border border-border bg-background px-3 outline-none focus:border-primary disabled:opacity-60"
                >
                  <option value="ru">Русский</option>
                  <option value="kk">Қазақша</option>
                  <option value="en">English</option>
                </select>
              </label>
              <p className="rounded-lg border border-warning/40 bg-warning/10 p-3 text-xs text-muted-foreground">
                {t('documents.youtubeReviewWarning')}
              </p>
              {youtubeAnalysis && (
                <div className="rounded-xl border border-primary/20 bg-primary/5 p-4">
                  <div className="font-semibold text-foreground">{youtubeAnalysis.title}</div>
                  {youtubeAnalysis.channel && <div className="mt-0.5 text-xs text-muted-foreground">{youtubeAnalysis.channel}</div>}
                  <p className="mt-3 text-sm text-foreground">{youtubeAnalysis.summary}</p>
                  <div className="mt-3 flex flex-wrap gap-2 text-xs text-muted-foreground">
                    <span className="rounded-full border border-border bg-background px-2 py-1">{youtubeAnalysis.language.toUpperCase()}</span>
                    {youtubeAnalysis.duration_seconds != null && <span className="rounded-full border border-border bg-background px-2 py-1">{Math.max(1, Math.round(youtubeAnalysis.duration_seconds / 60))} мин.</span>}
                    <span className="rounded-full border border-border bg-background px-2 py-1">{t(`documents.youtubeFormat.${youtubeAnalysis.recommended_course_format}`)}</span>
                  </div>
                  {youtubeAnalysis.is_auto_generated && <p className="mt-3 text-xs text-warning">{t('documents.youtubeAutomaticCaptions')}</p>}
                </div>
              )}
            </div>
            <div className="mt-5 flex justify-end gap-2">
              <button type="button" disabled={youtubeImporting} onClick={() => { setShowYoutubeImport(false); setYoutubeAnalysis(null); setYoutubeAnalysisJobId(null); }} className="rounded-lg border border-border px-4 py-2 text-sm hover:bg-muted disabled:opacity-50">
                {t('common.cancel')}
              </button>
              {youtubeAnalysis ? (
                <>
                  <button type="button" disabled={youtubeImporting} onClick={() => void handleYoutubeConfirm('save_captions')} className="rounded-lg border border-border px-4 py-2 text-sm font-medium hover:bg-muted disabled:opacity-50">{t('documents.youtubeSaveCaptions')}</button>
                  <button type="button" disabled={youtubeImporting} onClick={() => void handleYoutubeConfirm('create_course')} className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90 disabled:opacity-50">{youtubeImporting && <Loader2 className="h-4 w-4 animate-spin" />}{t('documents.youtubeCreateCourse')}</button>
                </>
              ) : (
                <button type="button" disabled={!youtubeUrl.trim() || youtubeImporting} onClick={() => void handleYoutubeAnalyze()} className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90 disabled:opacity-50">
                  {youtubeImporting && <Loader2 className="h-4 w-4 animate-spin" />}
                  {youtubeImporting ? t('documents.youtubeAnalyzing') : t('documents.youtubeAnalyzeAction')}
                </button>
              )}
            </div>
          </section>
        </div>
      )}

      <Modal open={showUpload} onClose={resetUpload} initialFocusRef={chooseFileRef}
        title={versionSource ? t('documents.uploadVersionTitle') : t('documents.uploadTitle')}>
            {versionSource && (
              <p className="mt-1 text-sm text-muted-foreground">
                {t('documents.uploadVersionHint', {
                  title: versionSource.title,
                  version: versionSource.version + 1,
                })}
              </p>
            )}
            <button
              ref={chooseFileRef}
              type="button"
              onDragOver={(event) => { event.preventDefault(); setDragOver(true); }}
              onDragLeave={() => setDragOver(false)}
              onDrop={(event) => { event.preventDefault(); setDragOver(false); chooseFile(event.dataTransfer.files[0]); }}
              onClick={() => fileRef.current?.click()}
              className={`mt-4 w-full rounded-lg border-2 border-dashed p-6 text-center transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
                dragOver ? 'border-primary bg-primary/5' : 'border-border hover:bg-muted/40'
              }`}
            >
              {selectedFile ? (
                <>
                  <Upload className="mx-auto h-7 w-7 text-primary" aria-hidden="true" />
                  <span className="mt-2 block break-all text-sm font-medium">{selectedFile.name}</span>
                  <span className="mt-1 block text-xs text-muted-foreground">{formatSize(selectedFile.size)}</span>
                </>
              ) : (
                <>
                  <FolderOpen className="mx-auto h-8 w-8 text-muted-foreground" aria-hidden="true" />
                  <span className="mt-2 block text-sm text-muted-foreground">{t('documents.dragDropHint')}</span>
                  <span className="mt-1 block text-xs text-muted-foreground">{t('documents.allowedTypes')}</span>
                </>
              )}
              <span className="mt-2 block text-sm font-semibold text-primary">{t('documents.chooseFile')}</span>
            </button>
            <input ref={fileRef} type="file" className="hidden" accept={DOCUMENT_UPLOAD_ACCEPT}
              onChange={(event) => chooseFile(event.target.files?.[0])} />
            <div className="mt-4 grid gap-3">
              <label className="grid gap-1 text-sm">
                <span className="font-medium">{t('documents.name')}</span>
                <input value={title} onChange={(event) => setTitle(event.target.value)} className="h-10 rounded-lg border border-border bg-background px-3 outline-none focus:border-primary" />
              </label>
              <label className="grid gap-1 text-sm">
                <span className="font-medium">{t('documents.category')}</span>
                <select
                  value={category}
                  disabled={Boolean(versionSource)}
                  onChange={(event) => setCategory(event.target.value as DocumentCategory)}
                  className="h-10 rounded-lg border border-border bg-background px-3 outline-none focus:border-primary disabled:cursor-not-allowed disabled:opacity-60"
                >
                  <option value="general">{t('documents.categoryGeneral')}</option>
                  <option value="job_instruction">{t('documents.categoryInstruction')}</option>
                </select>
              </label>
              <label className="grid gap-1 text-sm">
                <span className="font-medium">{t('documents.description')}</span>
                <textarea value={description} onChange={(event) => setDescription(event.target.value)} rows={3} className="resize-none rounded-lg border border-border bg-background px-3 py-2 outline-none focus:border-primary" />
              </label>
            </div>
            {duplicateConflict && (
              <div className="mt-4 rounded-lg border border-warning/40 bg-warning/10 p-3 text-sm">
                <p className="font-semibold text-foreground">{t('documents.duplicateTitle')}</p>
                <p className="mt-1 text-muted-foreground">
                  {t('documents.duplicateHint', {
                    title: duplicateConflict.title,
                    version: duplicateConflict.version,
                  })}
                </p>
                <button
                  type="button"
                  onClick={() => {
                    const titleToFind = duplicateConflict.title;
                    resetUpload();
                    setLifecycleFilter('active');
                    setSearch(titleToFind);
                  }}
                  className="mt-2 rounded-lg border border-border bg-background px-3 py-2 text-sm font-medium hover:bg-muted"
                >
                  {t('documents.showExisting')}
                </button>
              </div>
            )}
            <div className="mt-5 flex justify-end gap-2">
              <button type="button" onClick={resetUpload} className="min-h-11 rounded-lg border border-border px-4 py-2 text-sm hover:bg-muted">
                {t('common.cancel')}
              </button>
              <button
                type="button"
                disabled={!selectedFile || uploading}
                onClick={() => void handleUpload()}
                className="inline-flex min-h-11 items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90 disabled:opacity-50"
              >
                {uploading && <Loader2 className="h-4 w-4 animate-spin" />}
                {uploading ? t('documents.uploading') : t('documents.upload')}
              </button>
            </div>
      </Modal>

      {inspectedDocument && <DocumentInspection
        document={inspectedDocument}
        lang={lang}
        downloading={downloadingId === inspectedDocument.id}
        onClose={() => setSourceInspection(null)}
        onDownload={() => void handleDownload(inspectedDocument)}
        onUsages={() => { setSourceInspection(null); void openUsages(inspectedDocument); }}
      />}

      {usageDocument && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <button
            type="button"
            className="absolute inset-0 bg-black/40"
            onClick={() => setUsageDocument(null)}
            aria-label={t('common.close')}
          />
          <section className="relative z-10 max-h-[85vh] w-full max-w-2xl overflow-auto rounded-lg bg-card p-5 shadow-card-lg" role="dialog" aria-modal="true">
            <div className="flex items-start justify-between gap-4">
              <div>
                <h2 className="font-display text-lg font-bold">{t('documents.usagesTitle')}</h2>
                <p className="mt-1 text-sm text-muted-foreground">{usageDocument.title}</p>
              </div>
              <button type="button" onClick={() => setUsageDocument(null)} className="rounded-lg border border-border px-3 py-2 text-sm hover:bg-muted">
                {t('common.close')}
              </button>
            </div>
            {usageLoading ? (
              <div className="flex min-h-32 items-center justify-center">
                <Loader2 className="h-6 w-6 animate-spin text-primary" />
              </div>
            ) : usageData?.items.length ? (
              <>
                <p className="mt-4 text-sm text-muted-foreground">
                  {t('documents.usagesDeleteHint', { count: usageData.summary.total })}
                </p>
                <div className="mt-3 divide-y divide-border overflow-hidden rounded-lg border border-border">
                  {usageData.items.map((usage) => (
                    <div key={`${usage.type}-${usage.id}`} className="flex items-center justify-between gap-3 px-4 py-3">
                      <div className="min-w-0">
                        <p className="truncate text-sm font-medium text-foreground">{usage.title}</p>
                        <p className="mt-0.5 text-xs text-muted-foreground">
                          {t(`documents.usageType.${usage.type}` as any)}
                          {usage.status ? ` · ${usage.status}` : ''}
                        </p>
                      </div>
                      <Link
                        href={usage.route}
                        className="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-primary hover:bg-primary/10"
                        title={t('documents.openUsage')}
                        aria-label={`${t('documents.openUsage')}: ${usage.title}`}
                      >
                        <ArrowRight className="h-4 w-4" />
                      </Link>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <p className="mt-5 text-sm text-muted-foreground">{t('documents.notUsed')}</p>
            )}
          </section>
        </div>
      )}
      {dialog}
    </WorkspacePage>
  );
}

function DocumentRow({
  document,
  catalogReturn,
  deleting,
  reindexing,
  downloading,
  onDelete,
  onDownload,
  onReindex,
  onUploadVersion,
  onOpenUsages,
  onInspect,
  formatSize,
  t,
}: {
  document: DocumentCatalogItem;
  catalogReturn: string | null;
  deleting: boolean;
  reindexing: boolean;
  downloading: boolean;
  onDelete: () => void;
  onDownload: () => void;
  onReindex: () => void;
  onUploadVersion: () => void;
  onOpenUsages: () => void;
  onInspect: () => void;
  formatSize: (value: number) => string;
  t: (key: any, params?: Record<string, string | number>) => string;
}) {
  const usage = document.usages_summary;
  const isActive = document.lifecycle_status === 'active';
  const { lang } = useT();
  return (
    <div className="grid min-w-0 grid-cols-2 gap-3 border-b border-border px-4 py-4 transition-colors last:border-b-0 hover:bg-muted/20 sm:px-5 2xl:grid-cols-[minmax(240px,1fr)_145px_145px_90px_105px_168px] 2xl:items-center">
      <div className="col-span-2 flex min-w-0 items-start gap-3 2xl:col-span-1">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-muted">
          {fileIcon(document.content_type)}
        </div>
        <div className="min-w-0">
          <button type="button" onClick={onInspect} className="max-w-full break-words text-left text-sm font-semibold text-primary hover:underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring">{document.title}</button>
          <p className="mt-0.5 truncate text-xs text-muted-foreground">{document.filename} · {formatSize(document.size)}</p>
          <p className="mt-1 truncate text-xs text-muted-foreground">
            {t('documents.addedByAt', {
              user: document.created_by || t('documents.systemImport'),
              date: formatDocumentDateTime(document.created_at),
            })}
          </p>
          {document.description && <p className="mt-1 line-clamp-1 text-xs text-muted-foreground">{document.description}</p>}
        </div>
      </div>
      <div className="text-sm text-foreground">
        <span className="mr-2 text-xs text-muted-foreground 2xl:hidden">{t('documents.category')}:</span>
        {document.category === 'job_instruction' ? t('documents.categoryInstruction') : t('documents.categoryGeneral')}
      </div>
      <div>
        <StatusBadge document={document} t={t} />
      </div>
      <div className="text-sm text-foreground">
        <span className="mr-2 text-xs text-muted-foreground 2xl:hidden">{t('documents.version')}:</span>
        <span>v{document.version}</span>
        {document.is_latest && (
          <span className="ml-2 rounded-full bg-primary/10 px-2 py-0.5 text-[11px] font-medium text-primary">
            {t('documents.latestVersion')}
          </span>
        )}
      </div>
      <div className="text-sm text-foreground">
        <span className="mr-2 text-xs text-muted-foreground 2xl:hidden">{t('documents.usedIn')}:</span>
        {usage?.total ? (
          <button type="button" onClick={onOpenUsages} className="text-primary underline-offset-2 hover:underline">
            {t('documents.usageCount', { count: usage.total })}
          </button>
        ) : t('documents.notUsed')}
      </div>
      <div className="col-span-2 flex flex-wrap items-center justify-end gap-1 border-t border-border/60 pt-2 2xl:col-span-1 2xl:border-0 2xl:pt-0">
        <button
          type="button"
          disabled={downloading}
          onClick={onDownload}
          className="inline-flex h-9 w-9 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-muted hover:text-foreground disabled:opacity-50"
          title={t('documents.download')}
          aria-label={`${t('documents.download')}: ${document.title}`}
        >
          {downloading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Download className="h-4 w-4" />}
        </button>
        {isActive && (
          <>
            <Link href={withWorkspaceReturn(sourceReviewHref(document.id), catalogReturn)} className="inline-flex min-h-9 items-center rounded-lg px-2 text-xs font-medium text-primary hover:bg-muted focus-visible:ring-2 focus-visible:ring-ring">
              {sourceReviewCopy(lang).short}
            </Link>
            {document.index.error_code !== 'source_blob_missing' && (
              <button
                type="button"
                disabled={reindexing || document.index.status === 'processing'}
                onClick={onReindex}
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-muted hover:text-foreground disabled:opacity-40"
                title={t('documents.reindex')}
                aria-label={`${t('documents.reindex')}: ${document.title}`}
              >
                {reindexing ? <Loader2 className="h-4 w-4 animate-spin" /> : <RotateCw className="h-4 w-4" />}
              </button>
            )}
            <button
              type="button"
              onClick={onUploadVersion}
              className={`inline-flex h-9 w-9 items-center justify-center rounded-lg transition-colors ${
                document.index.error_code === 'source_blob_missing'
                  ? 'bg-primary/10 text-primary hover:bg-primary/20'
                  : 'text-muted-foreground hover:bg-muted hover:text-foreground'
              }`}
              title={
                document.index.error_code === 'source_blob_missing'
                  ? t('documents.restoreSource')
                  : t('documents.uploadNewVersion')
              }
              aria-label={`${
                document.index.error_code === 'source_blob_missing'
                  ? t('documents.restoreSource')
                  : t('documents.uploadNewVersion')
              }: ${document.title}`}
            >
              <Upload className="h-4 w-4" />
            </button>
          </>
        )}
        <button
          type="button"
          disabled={deleting}
          onClick={onDelete}
          className="inline-flex h-9 w-9 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-destructive/10 hover:text-destructive disabled:opacity-50"
          title={
            document.lifecycle_status === 'delete_failed'
              ? t('documents.retryDelete')
              : document.lifecycle_status === 'deletion_pending'
                ? t('documents.retryCleanup')
                : t('dialogs.delete')
          }
          aria-label={`${
            document.lifecycle_status === 'delete_failed'
              ? t('documents.retryDelete')
              : document.lifecycle_status === 'deletion_pending'
                ? t('documents.retryCleanup')
                : t('dialogs.delete')
          }: ${document.title}`}
        >
          {deleting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Trash2 className="h-4 w-4" />}
        </button>
      </div>
    </div>
  );
}

function StatusBadge({ document, t }: { document: DocumentCatalogItem; t: (key: any) => string }) {
  if (document.lifecycle_status === 'deletion_pending') {
    return (
      <span className="inline-flex rounded-full border border-primary/30 bg-primary/10 px-2 py-1 text-xs font-medium text-primary">
        {t('documents.deletionPendingStatus')}
      </span>
    );
  }
  if (document.lifecycle_status === 'delete_failed') {
    return (
      <span
        className="inline-flex rounded-full border border-destructive/30 bg-destructive/10 px-2 py-1 text-xs font-medium text-destructive"
        title={document.deletion_error_message || undefined}
      >
        {t('documents.deletionFailedStatus')}
      </span>
    );
  }
  if (document.index.error_code === 'source_blob_missing') {
    return (
      <span
        className="inline-flex rounded-full border border-destructive/30 bg-destructive/10 px-2 py-1 text-xs font-medium text-destructive"
        title={t('documents.sourceMissingHint')}
      >
        {t('documents.sourceMissing')}
      </span>
    );
  }
  if (document.index.error_code === 'ocr_required') {
    return (
      <span
        className="inline-flex rounded-full border border-warning/40 bg-warning/10 px-2 py-1 text-xs font-medium text-warning"
        title={t('documents.ocrRequiredHint')}
      >
        {t('documents.ocrRequired')}
      </span>
    );
  }
  const config = {
    ready: ['bg-success/10 text-success border-success/30', t('documents.statusReady')],
    partial: ['bg-warning/10 text-warning border-warning/30', t('documents.statusPartial')],
    processing: ['bg-primary/10 text-primary border-primary/30', t('documents.statusProcessing')],
    failed: ['bg-destructive/10 text-destructive border-destructive/30', t('documents.statusFailed')],
  }[document.index.status];
  return (
    <span className={`inline-flex rounded-full border px-2 py-1 text-xs font-medium ${config[0]}`} title={document.index.status === 'failed' ? documentProcessingErrorMessage(document.index.error_code, document.index.message) : undefined}>
      {config[1]}
    </span>
  );
}

function formatSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function fileIcon(contentType: string) {
  if (contentType.includes('pdf')) return <FileText className="h-5 w-5 text-destructive" />;
  if (contentType.includes('word') || contentType.includes('document')) return <FileText className="h-5 w-5 text-primary" />;
  if (contentType.includes('image')) return <FileImage className="h-5 w-5 text-accent" />;
  if (contentType.includes('video')) return <Film className="h-5 w-5 text-warning" />;
  return <File className="h-5 w-5 text-muted-foreground" />;
}
