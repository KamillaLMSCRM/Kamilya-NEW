'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { courseEditorHref } from '@/lib/courseJourneyLinks';
import { useT } from '@/i18n/useT';
import { useAuthStore } from '@/store/authStore';
import { api } from '@/lib/api';
import { readStatusEventStream } from '@/lib/statusEventStream';
import { getCourseCatalogCopy } from '@/features/course-catalog/copy';
import { jobMaterialsHref } from '@/features/ai-generation/jobMaterials';
import { sourceReviewHref } from '@/features/source-editorial-review/contract';
import { LoadError } from '@/components/ui/LoadError';
import { WorkspacePage } from '@/features/workspace-design';
import { labels } from './copy';

type Copy = typeof labels[keyof typeof labels];
type Filter = keyof Copy['filters'];
type HistoryPosition = {
  filter: Filter;
  search: string;
  cursors: string[];
};
type Job = {
  id: string;
  kind: keyof Copy['kind'];
  status: string;
  stage: string | null;
  progress: number;
  created_at: string | null;
  title: string | null;
  source_title: string | null;
  source_id: string | null;
  source_review_available: boolean;
  lesson_id: string | null;
  course_title: string | null;
  course_id: string | null;
  reason: keyof Copy['reasons'] | null;
  resume_available: boolean;
  review_source_id: string | null;
};
type Activity = { jobs: Job[]; stream_available: boolean; next_cursor: string | null };

const PATH = '/v1/ai/job-activity';
const POLL_MS = 5000;
const RECONNECT_MS = 30000;
const SEARCH_LIMIT = 160;
const FIRST_PAGE: HistoryPosition = { filter: 'all', search: '', cursors: [] };
const stages: Record<string, keyof Copy['stages']> = {
  queued: 'queued', document_processing: 'documents', extraction: 'documents',
  source_processing: 'documents', ingestion: 'documents', architect: 'architect', evidence_plan: 'architect',
  content_generation: 'content', realization: 'content', lesson_cycle: 'content',
  quality: 'quality', quality_check: 'quality', assessment: 'assessment',
  saving: 'saving', indexing: 'embedding', embedding: 'embedding',
};

function group(status: string): Exclude<Filter, 'all'> {
  if (status === 'pending' || status === 'running') return 'active';
  if (['completed', 'cancelled', 'abandoned'].includes(status)) return 'done';
  return 'attention';
}

function nextAction(job: Job): { label: keyof Copy['actions']; href: string } | null {
  const source = job.source_id && encodeURIComponent(job.source_id);
  const course = job.course_id && '/courses/' + encodeURIComponent(job.course_id) + '/edit';
  if (job.kind === 'course_generation') {
    const editor = job.course_id && courseEditorHref(job.course_id, { generationJob: job.id });
    if (job.status === 'completed' && editor) return { label: 'course', href: editor };
    if (job.reason === 'assessment_draft_review' && editor) return { label: 'reviewDraft', href: editor };
    if (job.reason === 'assessment_draft_unavailable') return { label: 'materials', href: jobMaterialsHref(job.id) };
    if (job.review_source_id) return { label: 'review', href: sourceReviewHref(job.review_source_id) };
    if (job.reason === 'source_reference_review_required') return { label: 'materials', href: jobMaterialsHref(job.id) };
    const href = '/ai/generate?job_id=' + encodeURIComponent(job.id);
    if (job.resume_available) return { label: 'continueJob', href };
    if (job.status === 'reconciliation_required' || job.status === 'interrupted') return { label: 'checkStatus', href };
    return { label: group(job.status) === 'active' ? 'progress' : 'checkJob', href };
  }
  if (job.kind === 'document_reindex' && source) {
    if (job.status === 'completed' && job.source_review_available) {
      return { label: 'review', href: sourceReviewHref(source) };
    }
    return { label: 'document', href: '/documents?document_id=' + source };
  }
  if (course && job.status === 'completed' && job.lesson_id) {
    return { label: 'lesson', href: course + '?lessonId=' + encodeURIComponent(job.lesson_id) };
  }
  return course ? { label: 'course', href: course } : null;
}

function parseActivity(payload: unknown): Activity {
  const snapshot = payload as Activity | null;
  if (!snapshot || typeof snapshot.stream_available !== 'boolean' || !Array.isArray(snapshot.jobs)
    || (snapshot.next_cursor !== null && (typeof snapshot.next_cursor !== 'string' || snapshot.next_cursor.length > 400))
    || snapshot.jobs.length > 20 || snapshot.jobs.some(job => !job || typeof job.id !== 'string'
      || !Object.hasOwn(labels.ru.kind, job.kind) || typeof job.status !== 'string')) {
    throw new Error('job_activity_snapshot_invalid');
  }
  return snapshot;
}

function readHistoryPosition(storageKey: string): HistoryPosition {
  try {
    const value = JSON.parse(window.sessionStorage.getItem(storageKey) ?? 'null') as HistoryPosition | null;
    if (value && Object.hasOwn(labels.ru.filters, value.filter)
      && typeof value.search === 'string' && value.search.length <= SEARCH_LIMIT
      && Array.isArray(value.cursors)
      && value.cursors.every(cursor => typeof cursor === 'string' && /^[A-Za-z0-9_-]{1,400}$/.test(cursor))) {
      return value;
    }
  } catch {
    // The list can still be used when session storage is unavailable.
  }
  return FIRST_PAGE;
}

export default function GenerationJobsPage() {
  const { user, sessionEpoch } = useAuthStore();
  if (!user || !['methodologist', 'superadmin'].includes(user.role)) return null;
  const scope = JSON.stringify([user.tenant_id, user.user_id, user.role]);
  return <GenerationJobs key={JSON.stringify([scope, sessionEpoch])} storageKey={'ai-job-history:' + scope} />;
}

function GenerationJobs({ storageKey }: { storageKey: string }) {
  const { lang, t } = useT();
  const copy = labels[lang] ?? labels.ru;
  const catalog = getCourseCatalogCopy(lang);
  const [searchInput, setSearchInput] = useState('');
  const [position, setPosition] = useState<HistoryPosition | null>(null);
  const [request, setRequest] = useState(0);
  const [response, setResponse] = useState<{ query: string; snapshot?: Activity; failed: boolean }>();
  const { filter, search, cursors } = position ?? FIRST_PAGE;
  const query = new URLSearchParams({ view: filter });
  if (search) query.set('q', search);
  const cursor = cursors[cursors.length - 1];
  if (cursor) query.set('cursor', cursor);
  const queryKey = position ? query.toString() : null;
  const currentResponse = response?.query === queryKey ? response : undefined;
  const jobs = currentResponse?.snapshot?.jobs;
  const nextCursor = currentResponse?.snapshot?.next_cursor;
  const failed = currentResponse?.failed;

  useEffect(() => {
    const saved = readHistoryPosition(storageKey);
    setPosition(saved);
    setSearchInput(saved.search);
  }, [storageKey]);

  useEffect(() => {
    if (queryKey === null) return;
    const requestedQuery = queryKey;
    const controller = new AbortController();
    const { signal } = controller;
    let timer: number | undefined;
    let reconnectAt = 0;
    const suffix = '?' + requestedQuery;
    const apply = (snapshot: Activity) => {
      if (signal.aborted) return false;
      setResponse({ query: requestedQuery, snapshot, failed: false });
      return true;
    };

    async function update() {
      try {
        const { data } = await api.get<Activity>(PATH + suffix, { signal });
        const current = parseActivity(data);
        if (!apply(current)) return;
        if (current.stream_available && Date.now() >= reconnectAt) {
          try {
            await readStatusEventStream(PATH + '/events' + suffix, signal, parseActivity, apply);
          } catch {
            // Resume with the same read endpoint if the stream is interrupted.
          }
          if (signal.aborted) return;
          reconnectAt = Date.now() + RECONNECT_MS;
          timer = window.setTimeout(update, 0);
          return;
        }
      } catch {
        if (!signal.aborted) setResponse(previous => ({
          query: requestedQuery, snapshot: previous?.query === requestedQuery ? previous.snapshot : undefined, failed: true,
        }));
      }
      if (!signal.aborted) timer = window.setTimeout(update, POLL_MS);
    }

    void update();
    return () => { controller.abort(); window.clearTimeout(timer); };
  }, [queryKey, request]);

  const date = new Intl.DateTimeFormat(lang, { dateStyle: 'medium', timeStyle: 'short' });
  const retry = () => setRequest(value => value + 1);
  function navigate(next: HistoryPosition) {
    setPosition(next);
    try {
      window.sessionStorage.setItem(storageKey, JSON.stringify(next));
    } catch {
      // Keep the current page usable when persistence is blocked.
    }
  }
  function applySearch(value: string) {
    navigate({ filter, search: value.trim().slice(0, SEARCH_LIMIT), cursors: [] });
  }
  return <WorkspacePage id="ai-generation-jobs" className="mx-auto max-w-5xl" title={catalog.generationJobs} actions={
    <Link className="rounded-xl bg-primary px-4 py-2 text-primary-foreground" href="/ai/generate?new=1">{catalog.createFromDocuments}</Link>
  }>
    <form className="flex flex-wrap items-end gap-2" onSubmit={event => {
      event.preventDefault();
      applySearch(searchInput);
    }}>
      <label className="flex min-w-0 flex-1 flex-col gap-1 text-sm">
        {copy.searchLabel}
        <input className="min-h-10 rounded-lg border border-border bg-card px-3"
          type="search" value={searchInput} maxLength={SEARCH_LIMIT} onChange={event => setSearchInput(event.target.value)}
          placeholder={copy.searchHint} />
      </label>
      <button type="submit" className="min-h-10 rounded-lg border border-border bg-card px-3 text-sm hover:bg-muted">
        {copy.searchButton}
      </button>
      {search && <button type="button" className="min-h-10 rounded-lg px-3 text-sm text-primary hover:bg-muted"
        onClick={() => { setSearchInput(''); applySearch(''); }}>{copy.resetSearch}</button>}
    </form>
    <div role="group" aria-label={catalog.generationJobs} className="flex flex-wrap gap-2">
      {(Object.keys(copy.filters) as Filter[]).map(value => <button
        type="button" key={value} aria-pressed={filter === value}
        onClick={() => navigate({ filter: value, search, cursors: [] })}
        className={'min-h-10 rounded-lg border px-3 py-1.5 text-sm focus-visible:ring-2 focus-visible:ring-ring '
          + (filter === value ? 'border-primary bg-primary text-primary-foreground' : 'border-border bg-card hover:bg-muted')}
      >{copy.filters[value]}</button>)}
    </div>
    {failed && !jobs && <LoadError title={t('common.loadFailed')} retryLabel={t('common.retry')} onRetry={retry} />}
    {!jobs && !failed && <p role="status">{t('common.loading')}</p>}
    {jobs && <>
      {failed && <p role="status" className="rounded-xl border border-border bg-muted p-3 text-sm">{copy.stale}</p>}
      {!jobs.length ? <p className="rounded-xl border border-border bg-card p-5">
          {filter !== 'all' || search || cursor ? copy.noMatches : copy.empty}
        </p>
        : <ul className="divide-y divide-border rounded-xl border border-border bg-card">
          {jobs.map(job => <JobRow key={job.id} job={job} copy={copy} date={date} />)}
        </ul>}
    </>}
    {(cursors.length > 0 || nextCursor) && <nav aria-label={copy.pagesLabel} className="flex items-center gap-3 text-sm">
      <button type="button" disabled={cursors.length === 0}
        className="rounded-lg border border-border bg-card px-3 py-2 disabled:opacity-50"
        onClick={() => navigate({ filter, search, cursors: cursors.slice(0, -1) })}
      >{copy.previous}</button>
      <span>{copy.page} {cursors.length + 1}</span>
      <button type="button" disabled={!nextCursor}
        className="rounded-lg border border-border bg-card px-3 py-2 disabled:opacity-50"
        onClick={() => { if (nextCursor) navigate({ filter, search, cursors: [...cursors, nextCursor] }); }}
      >{copy.next}</button>
    </nav>}
  </WorkspacePage>;
}

function JobRow({ job, copy, date }: { job: Job; copy: Copy; date: Intl.DateTimeFormat }) {
  const status = Object.hasOwn(copy.status, job.status) ? copy.status[job.status as keyof Copy['status']] : copy.status.unknown;
  const kind = copy.kind[job.kind];
  const stage = job.stage && Object.hasOwn(stages, job.stage) ? copy.stages[stages[job.stage]] : null;
  const action = nextAction(job);
  const reason = job.reason && Object.hasOwn(copy.reasons, job.reason) ? copy.reasons[job.reason] : null;
  const context = [...new Set([job.course_title, job.source_title])].filter(value => value && value !== job.title);
  const active = group(job.status) === 'active';
  return <li className="grid min-w-0 gap-3 p-4 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-center">
    <div className="min-w-0 space-y-1">
      <p className="break-words font-semibold">{job.title || kind}</p>
      {context.length > 0 && <p className="break-words text-sm text-muted-foreground">{context.join(' · ')}</p>}
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-sm text-muted-foreground">
        {job.title && <span>{kind}</span>}
        <span className={'rounded-full px-2 py-0.5 text-xs font-medium '
          + (group(job.status) === 'attention' ? 'bg-destructive/10 text-destructive' : 'bg-muted text-foreground')}>{status}</span>
        {stage && !(job.stage === 'queued' && job.status === 'pending') && <span>{stage}</span>}
        {active && <span>{job.progress}%</span>}
      </div>
      {reason && <p className="text-sm">{reason}</p>}
      <p className="text-xs text-muted-foreground">
        {job.created_at && <><time dateTime={job.created_at}>{date.format(new Date(job.created_at))}</time> · </>}
        {job.id.slice(0, 8)}
      </p>
    </div>
    {action && <Link className="w-fit rounded-lg border border-border px-3 py-2 text-sm font-medium text-primary hover:bg-muted"
      href={action.href}>{copy.actions[action.label]}</Link>}
  </li>;
}
