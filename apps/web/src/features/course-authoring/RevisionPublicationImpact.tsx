'use client';

import { useEffect, useState } from 'react';
import { useT } from '@/i18n/useT';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/authStore';
import { authorWorkspaceCopy } from './authorWorkspaceCopy';

type Impact = {
  course_title: string;
  draft_scope: 'full_course_revision' | 'changed_material_only';
  progression: Array<{ status: 'enrolled' | 'in_progress' | 'completed'; count: number }>;
};

export function RevisionPublicationImpact({ courseId }: { courseId: string }) {
  const { t, lang } = useT();
  const copy = authorWorkspaceCopy(lang);
  const actor = useAuthStore((state) => state.user);
  const session = useAuthStore((state) => state.sessionEpoch);
  const identity = `${actor?.tenant_id}/${actor?.user_id}/${session}/${courseId}`;
  const [request, setRequest] = useState<{ identity: string; data?: Impact; failed?: boolean }>();
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    let active = true;
    api.get<Impact>(`/v1/courses/${encodeURIComponent(courseId)}/revision-publication-impact`)
      .then(({ data }) => { if (active) setRequest({ identity, data }); })
      .catch(() => { if (active) setRequest({ identity, failed: true }); });
    return () => { active = false; };
  }, [courseId, identity, retry]);

  const current = request?.identity === identity ? request : undefined;
  return <section aria-labelledby="revision-impact-title" className="space-y-3 rounded-xl border border-border bg-card p-4 text-sm">
    <h2 id="revision-impact-title" className="font-semibold">{copy.publicationImpact}</h2>
    <p className="text-muted-foreground">{copy.revisionPublicationPolicy}</p>
    {!current && <p role="status">{t('common.loading')}</p>}
    {current?.failed && <p role="alert">{copy.unavailable}{' '}<button type="button" className="underline" onClick={() => { setRequest(undefined); setRetry((value) => value + 1); }}>{copy.retry}</button></p>}
    {current?.data && <>
      <p className="font-medium">{current.data.course_title} · {t(`documents.sourceActuality.draftScopes.${current.data.draft_scope}`)}</p>
      <dl className="grid grid-cols-3 gap-2">
        {current.data.progression.map(({ status, count }) => <div key={status} className="rounded-md bg-muted p-2">
          <dt className="text-muted-foreground">{t(`documents.sourceActuality.progression.${status}`)}</dt>
          <dd className="font-semibold">{count}</dd>
        </div>)}
      </dl>
    </>}
  </section>;
}
