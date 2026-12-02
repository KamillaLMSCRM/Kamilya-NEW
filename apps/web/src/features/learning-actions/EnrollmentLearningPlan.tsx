'use client';

import { useEffect, useState } from 'react';
import { Button } from '@/components/ui';
import { useT } from '@/i18n/useT';
import { createEnrollmentLearningPlan, getEnrollmentLearningPlan } from './api';
import { getLearningActionCopy } from './copy';
import { LearningActionPlanForm } from './LearningActionPlanForm';
import type { EnrollmentLearningPlan as Plan } from './types';

export function EnrollmentLearningPlan({ enrollmentId, onCancel, onSaved }: {
  enrollmentId: string;
  onCancel: () => void;
  onSaved: () => void;
}) {
  const { lang, t } = useT();
  const m = getLearningActionCopy(lang);
  const [plan, setPlan] = useState<Plan>();
  const [failed, setFailed] = useState(false);
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    void getEnrollmentLearningPlan(enrollmentId, controller.signal).then((data) => {
      if (!controller.signal.aborted) setPlan(data);
    }).catch(() => {
      if (!controller.signal.aborted) setFailed(true);
    });
    return () => controller.abort();
  }, [enrollmentId, retry]);

  const issue = plan?.issue_type;
  if (issue) return <LearningActionPlanForm
    issueType={issue}
    activeTypes={plan.active_action_types}
    submit={(draft) => createEnrollmentLearningPlan(enrollmentId, issue, draft)}
    onCancel={onCancel}
    onSaved={onSaved}
  />;
  return <div className="space-y-2 rounded-lg border border-border p-3">
    <p role={failed ? 'alert' : 'status'}>{failed ? m.planUnavailable : plan ? m.planNoIssue : m.loading}</p>
    <div className="flex flex-wrap gap-2">
      {failed && <Button type="button" variant="outline" onClick={() => {
        setFailed(false);
        setRetry((value) => value + 1);
      }}>{t('common.retry')}</Button>}
      <Button type="button" variant="outline" onClick={onCancel}>{m.cancel}</Button>
    </div>
  </div>;
}
