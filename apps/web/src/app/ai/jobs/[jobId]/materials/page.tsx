'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { LoadError } from '@/components/ui/LoadError';
import { loadJobMaterials, type JobMaterials } from '@/features/ai-generation/jobMaterials';
import { sourceReviewHref } from '@/features/source-editorial-review/contract';
import { sourceReviewCopy } from '@/features/source-editorial-review/copy';
import { WorkspacePage } from '@/features/workspace-design';
import { useT } from '@/i18n/useT';
import { useAuthStore } from '@/store/authStore';
import { labels } from '../../copy';

const linkClass = 'inline-flex min-h-10 items-center rounded-lg border border-border px-3 py-2 text-sm font-medium text-primary hover:bg-muted';

export default function GenerationJobMaterialsPage() {
  const { jobId } = useParams<{ jobId: string }>();
  const { user, sessionEpoch } = useAuthStore();
  if (!jobId || !user || !['methodologist', 'superadmin'].includes(user.role)) return null;
  return <Materials key={JSON.stringify([jobId, user.tenant_id, user.user_id, sessionEpoch])} jobId={jobId} />;
}

function Materials({ jobId }: { jobId: string }) {
  const { lang, t } = useT();
  const history = labels[lang] ?? labels.ru;
  const copy = history.materials;
  const review = sourceReviewCopy(lang);
  const [materials, setMaterials] = useState<JobMaterials>();
  const [failed, setFailed] = useState(false);
  const [request, setRequest] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    void loadJobMaterials(jobId, controller.signal).then(result => {
      if (!controller.signal.aborted) {
        setMaterials(result);
        setFailed(false);
      }
    }).catch(() => {
      if (!controller.signal.aborted) setFailed(true);
    });
    return () => controller.abort();
  }, [jobId, request]);

  const items = materials?.items ?? [];
  const missing = items.some(item => !item.document_id);
  const pending = materials?.review_required && items.some(item => item.review_status !== 'approved');
  const ready = items.length > 0 && !missing && !pending && !materials?.needs_new_approval;
  const context = new URLSearchParams({ materials_job_id: jobId });
  const generationHref = '/ai/generate?' + new URLSearchParams({ new: '1', materials_job_id: jobId });

  return <WorkspacePage id="generation-job-materials" className="mx-auto max-w-3xl" title={copy.title} actions={
    <Link className={linkClass} href="/ai/jobs">{history.backToHistory}</Link>
  }>
    {failed && <LoadError title={t('common.loadFailed')} retryLabel={t('common.retry')} onRetry={() => {
      setFailed(false);
      setRequest(previous => previous + 1);
    }} />}
    {!failed && !materials && <p role="status">{t('common.loading')}</p>}
    {materials && <>
      {!items.length ? <p>{copy.empty}</p> : <ul className="divide-y divide-border rounded-xl border border-border bg-card">
        {items.map((item, index) => {
          const canReview = materials.review_required && (item.index_status === 'ready' || item.index_status === 'partial'
            || item.review_status === 'approved' || item.review_status === 'in_review');
          return <li className="flex flex-wrap items-center justify-between gap-3 p-4" key={index}>
            <div className="min-w-0 space-y-1">
              <p className="break-words font-semibold">{item.title || (item.document_id ? copy.document : copy.unavailable)}</p>
              {item.document_id && materials.review_required && item.review_status && (
                <p className="text-sm text-muted-foreground">{review.statusLabels[item.review_status]}</p>
              )}
            </div>
            {item.document_id && (canReview ? <Link className={linkClass} href={sourceReviewHref(item.document_id) + '?' + context}>
              {item.review_status === 'approved' ? review.viewProgress : review.short}
            </Link> : <Link className={linkClass} href={'/documents?' + new URLSearchParams({ document_id: item.document_id })}>
              {history.actions.document}
            </Link>)}
          </li>;
        })}
      </ul>}
      {missing && <p role="status" className="text-sm text-muted-foreground">{copy.incomplete}</p>}
      {!missing && pending && <p role="status" className="text-sm text-muted-foreground">{review.beforeGeneration}</p>}
      {materials.needs_new_approval && <p role="status" className="text-sm text-muted-foreground">{copy.updatedApproval}</p>}
      {ready && <Link className="inline-flex w-fit rounded-lg bg-primary px-4 py-2 font-medium text-primary-foreground" href={generationHref}>
        {copy.toGeneration}
      </Link>}
      {(missing || !items.length) && <Link className={linkClass + ' w-fit'} href="/documents">{history.actions.documents}</Link>}
    </>}
  </WorkspacePage>;
}
