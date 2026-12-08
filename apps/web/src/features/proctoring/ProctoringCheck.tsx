'use client';

/**
 * Visible state of the equipment check.
 *
 * It never renders on quizzes without proctoring, so a tenant with the switch
 * off sees exactly the page it had before. Each phase says what is true now and
 * what is missing, instead of a generic spinner.
 */

import { CheckCircle2, Loader2, Video } from 'lucide-react';
import Image from 'next/image';
import QRCode from 'qrcode';
import { useEffect, useState } from 'react';

import { Button } from '@/components/ui';
import { useT } from '@/i18n/useT';
import type { ProctoringController } from './useQuizProctoring';

function PhonePairing({ url }: { url: string }) {
  const { t } = useT();
  const [image, setImage] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    void QRCode.toDataURL(url, { width: 640, margin: 4 })
      .then((dataUrl) => {
        if (!cancelled) setImage(dataUrl);
      })
      .catch(() => {
        // The link remains available even if the browser cannot render the QR code.
      });
    return () => {
      cancelled = true;
    };
  }, [url]);

  return (
    <div className="mt-3 grid justify-items-start gap-2 rounded-xl border border-border p-3">
      <p className="text-sm">{t('proctoringCheck.phone')}</p>
      {image ? (
        <Image
          src={image}
          alt={t('proctoringCheck.phoneQr')}
          width={448}
          height={448}
          className="h-auto w-full max-w-[28rem]"
          unoptimized
        />
      ) : null}
      <a className="text-sm underline" href={url} target="_blank" rel="noreferrer">
        {t('proctoringCheck.phoneLink')}
      </a>
    </div>
  );
}

export function ProctoringCheck({ controller }: { controller: ProctoringController }) {
  const { t } = useT();
  const { phase, detail, phoneUrl, startCheck, replacePhone, status } = controller;

  if (phase === 'off' || phase === 'loading') return null;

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

      {phoneUrl ? <PhonePairing key={phoneUrl} url={phoneUrl} /> : null}

      {phase === 'failed' && detail ? (
        <p className="mt-2 text-sm text-destructive">{t('proctoringCheck.failed')}</p>
      ) : null}
      {phase === 'recording' && detail === 'phone_connection_failed' ? (
        <p className="mt-2 text-sm text-destructive">{t('proctoringCheck.replacePhoneFailed')}</p>
      ) : null}
    </section>
  );
}
