'use client';

import { useEffect, useId, useRef, useState } from 'react';
import { Button } from '@/components/ui';
import { useT } from '@/i18n/useT';
import { closeEnrollmentAction, getOpenEnrollmentActions } from './api';
import { CloseLearningActionForm } from './CloseLearningActionForm';
import { CompletedEnrollmentActions } from './CompletedEnrollmentActions';
import { getLearningActionCopy } from './copy';
import type { LearningActionResolution, OpenEnrollmentAction } from './types';

export function EnrollmentActions({ enrollmentId, onActionClosed }: { enrollmentId: string; onActionClosed?: () => void }) {
  const { t, lang } = useT();
  const m = getLearningActionCopy(lang);
  const titleId = useId();
  const heading = useRef<HTMLHeadingElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const [actions, setActions] = useState<OpenEnrollmentAction[]>();
  const [retry, setRetry] = useState(0);
  const [error, setError] = useState(false);
  const [closingId, setClosingId] = useState<string>();
  const [completedRefresh, setCompletedRefresh] = useState(0);
  const [cancelled, setCancelled] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    void getOpenEnrollmentActions(enrollmentId, controller.signal).then((items) => {
      if (!controller.signal.aborted) setActions(items);
    }).catch(() => {
      if (!controller.signal.aborted) setError(true);
    });
    return () => controller.abort();
  }, [enrollmentId, retry]);

  const onClosed = (id: string, resolution: LearningActionResolution) => {
    setActions((items) => items?.filter((item) => item.id !== id));
    setClosingId(undefined);
    onActionClosed?.();
    if (resolution === 'cancelled') {
      setCancelled(true);
      heading.current?.focus();
    } else {
      setCompletedRefresh((revision) => revision + 1);
    }
  };

  return <>
    <section className="space-y-2 border-t border-border pt-3 text-sm" aria-labelledby={titleId}>
      <h5 ref={heading} id={titleId} tabIndex={-1} className="font-semibold">{t('trainingLog.openActions.title')}</h5>
      {cancelled && <p role="status" className="text-muted-foreground">{m.cancelledResolution}</p>}
      {error ? <div className="flex flex-wrap items-center gap-2">
        <p role="alert">{t('trainingLog.openActions.error')}</p>
        <Button type="button" variant="outline" onClick={() => {
          setError(false);
          setRetry((attempt) => attempt + 1);
        }}>{t('common.retry')}</Button>
      </div> : !actions ? <p role="status" className="text-muted-foreground">{t('common.loading')}</p>
        : actions.length === 0 ? <p className="text-muted-foreground">{t('trainingLog.openActions.empty')}</p>
        : <ul className="space-y-2">
          {actions.map((action) => <li key={action.id} className="space-y-2 rounded-lg border border-border p-3" data-open-action={action.id}>
            <p className="font-medium">{m[action.action_type]}</p>
            <p className="text-muted-foreground">{m[action.issue_type]}</p>
            <dl className="flex flex-wrap gap-x-4 gap-y-1 text-muted-foreground">
              <div className="flex flex-wrap gap-x-1">
                <dt>{t('trainingLog.openActions.owner')}</dt>
                <dd className="min-w-0 [overflow-wrap:anywhere]">{action.owner_name || t('trainingLog.openActions.unknownOwner')}</dd>
              </div>
              {action.due_at && <div className="flex flex-wrap gap-x-1">
                <dt>{m.dueAt}</dt>
                <dd><time dateTime={action.due_at}>{new Date(action.due_at).toLocaleDateString(lang)}</time></dd>
              </div>}
            </dl>
            {action.comment && <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">{action.comment}</p>}
            <Button ref={closingId === action.id ? trigger : undefined} type="button" size="sm" variant="outline"
              aria-expanded={closingId === action.id} disabled={Boolean(closingId && closingId !== action.id)}
              onClick={() => { setCancelled(false); setClosingId(action.id); }}>{m.close}</Button>
            {closingId === action.id && <CloseLearningActionForm
              submit={(resolution, note) => closeEnrollmentAction(enrollmentId, action.id, resolution, note)}
              onCancel={() => { trigger.current?.focus(); setClosingId(undefined); }}
              onClosed={(resolution) => onClosed(action.id, resolution)}
            />}
          </li>)}
        </ul>}
    </section>
    <CompletedEnrollmentActions enrollmentId={enrollmentId} refresh={completedRefresh} />
  </>;
}
