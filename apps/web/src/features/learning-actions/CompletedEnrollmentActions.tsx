'use client';

import { useEffect, useRef, useState } from 'react';
import { Button } from '@/components/ui';
import { useT } from '@/i18n/useT';
import { getCompletedEnrollmentActions } from './api';
import { getLearningActionCopy } from './copy';
import type { CompletedEnrollmentActionsPage } from './types';

export function CompletedEnrollmentActions({ enrollmentId, refresh }: { enrollmentId: string; refresh: number }) {
  const { t, lang } = useT();
  const actionCopy = getLearningActionCopy(lang);
  const details = useRef<HTMLDetailsElement>(null);
  const summary = useRef<HTMLElement>(null);
  const [page, setPage] = useState<CompletedEnrollmentActionsPage>();
  const [request, setRequest] = useState<{ cursor: string | null }>();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);

  const load = (cursor: string | null) => {
    setLoading(true);
    setError(false);
    setRequest({ cursor });
  };

  useEffect(() => {
    if (!refresh || !details.current) return;
    setLoading(true);
    setError(false);
    setPage(undefined);
    setRequest({ cursor: null });
    details.current.open = true;
    summary.current?.focus();
  }, [refresh]);

  useEffect(() => {
    if (!request) return;
    const controller = new AbortController();
    void getCompletedEnrollmentActions(enrollmentId, request.cursor, controller.signal)
      .then((next) => {
        if (controller.signal.aborted) return;
        setPage((current) => request.cursor && current
          ? { items: [...current.items, ...next.items], next_cursor: next.next_cursor }
          : next);
      })
      .catch(() => { if (!controller.signal.aborted) setError(true); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [enrollmentId, request]);

  return <details ref={details} className="space-y-2 border-t border-border pt-3" onToggle={(event) => {
    if (event.currentTarget.open && !request) load(null);
  }}>
    <summary ref={summary} className="min-h-11 cursor-pointer py-3 text-sm font-semibold text-primary">
      {t('trainingLog.completedActions.title')}
    </summary>
    {page?.items.length ? <ul className="space-y-2">
      {page.items.map((action) => <li key={action.id} className="space-y-1 rounded-lg border border-border p-3 text-sm">
        <div className="flex flex-wrap items-baseline justify-between gap-x-3">
          <span className="font-medium">{actionCopy[action.action_type]}</span>
          <time className="text-muted-foreground" dateTime={action.closed_at}>
            {t(action.resolution === 'cancelled' ? 'trainingLog.completedActions.cancelledOn' : 'trainingLog.completedActions.closedOn',
              { date: new Date(action.closed_at).toLocaleDateString(lang) })}
          </time>
        </div>
        <p className="text-muted-foreground">
          {action.resolution === 'cancelled' ? actionCopy.cancelledResolution : actionCopy[action.resolution]}
        </p>
        {action.resolution_note && <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">{action.resolution_note}</p>}
      </li>)}
    </ul> : page && <p className="text-sm text-muted-foreground">{t('trainingLog.completedActions.empty')}</p>}
    {loading && <p role="status" className="text-sm text-muted-foreground">{t('common.loading')}</p>}
    {error ? <div role="status" className="flex flex-wrap items-center gap-2 text-sm">
      <p>{t('trainingLog.completedActions.error')}</p>
      <Button type="button" variant="outline" onClick={() => load(request?.cursor ?? null)}>{t('common.retry')}</Button>
    </div> : page?.next_cursor && !loading && (
      <Button type="button" variant="outline" onClick={() => load(page.next_cursor)}>{t('trainingLog.completedActions.more')}</Button>
    )}
  </details>;
}
