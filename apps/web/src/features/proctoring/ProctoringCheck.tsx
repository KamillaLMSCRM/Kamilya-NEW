'use client';

/**
 * Visible state of the equipment check.
 *
 * It never renders on quizzes without proctoring, so a tenant with the switch
 * off sees exactly the page it had before. Each phase says what is true now and
 * what is missing, instead of a generic spinner.
 */

import { CheckCircle2, Loader2, Smartphone, Video } from 'lucide-react';

import { Button } from '@/components/ui';
import { useT } from '@/i18n/useT';
import type { ProctoringController } from './useQuizProctoring';

export function ProctoringCheck({ controller }: { controller: ProctoringController }) {
  const { t } = useT();
  const { phase, detail, missingRoles, phoneUrl, startCheck, replacePhone, status } = controller;

  if (phase === 'off' || phase === 'loading') return null;

  const missingPhone = missingRoles.includes('side');

  return (
    <section
      className="rounded-2xl border border-border bg-card p-4"
      aria-live="polite"
      data-testid="proctoring-check"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-sm font-medium">
          {phase === 'recording' ? (
            <CheckCircle2 className="h-4 w-4 text-success" aria-hidden />
          ) : phase === 'checking' || phase === 'waiting-phone' ? (
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
          ) : (
            <Video className="h-4 w-4" aria-hidden />
          )}
          <span>{t(`proctoringCheck.${phase}`)}</span>
        </div>

        {phase === 'needs-camera' || phase === 'failed' ? (
          <Button size="sm" onClick={() => void startCheck()}>
            {t('proctoringCheck.start')}
          </Button>
        ) : null}
        {phase === 'recording' && status?.camera_roles.includes('side') ? (
          <Button size="sm" variant="outline" onClick={() => void replacePhone()}>
            {t('proctoringCheck.replacePhone')}
          </Button>
        ) : null}
      </div>

      {phase === 'waiting-phone' && missingPhone ? (
        <p className="mt-2 flex items-center gap-2 text-sm text-muted-foreground">
          <Smartphone className="h-4 w-4" aria-hidden />
          {t('proctoringCheck.phone')}
        </p>
      ) : null}

      {phoneUrl ? (
        <p className="mt-2 text-sm">
          <a className="break-all underline" href={phoneUrl}>
            {phoneUrl}
          </a>
        </p>
      ) : null}

      {phase === 'failed' && detail ? (
        <p className="mt-2 text-sm text-destructive">{t('proctoringCheck.failed')}</p>
      ) : null}
      {phase === 'recording' && detail === 'phone_connection_failed' ? (
        <p className="mt-2 text-sm text-destructive">{t('proctoringCheck.replacePhoneFailed')}</p>
      ) : null}
    </section>
  );
}
