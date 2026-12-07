'use client';

/**
 * Reviewer workspace: recordings that finished but have no decision yet.
 *
 * The reviewer sees both tracks on one clock, the gaps that were reported by the
 * client, and three decisions. A technical failure is the only one that opens a
 * retake; rejection completes the recording and marks the behaviour, not the
 * bytes.
 */

import Link from 'next/link';
import { useCallback, useEffect, useState } from 'react';

import { Button } from '@/components/ui';
import { ReviewPlayer, type PlaybackTrack } from '@/features/proctoring/ReviewPlayer';
import {
  decideReview,
  fetchPlayback,
  fetchReviewQueue,
  type PlaybackItem,
  type ReviewQueueItem,
} from '@/features/proctoring/api';
import { useT } from '@/i18n/useT';
import { useAuthStore } from '@/store/authStore';

const REVIEWER_ROLES = new Set(['methodologist', 'admin', 'superadmin']);

function toTrack(item: PlaybackItem): PlaybackTrack {
  const timeline = item.timeline as {
    media_duration_ms?: number;
    gaps?: PlaybackTrack['timeline']['gaps'];
    complete?: boolean;
    segments?: PlaybackTrack['timeline']['segments'];
  };
  return {
    role: item.role === 'side' ? 'side' : 'front',
    state: item.state,
    assembled_url: item.assembled_url,
    segments: item.segments,
    timeline: {
      media_duration_ms: timeline.media_duration_ms ?? 0,
      gaps: timeline.gaps ?? [],
      complete: Boolean(timeline.complete),
      segments: timeline.segments ?? [],
    },
  };
}

export default function ProctoringReviewPage() {
  const { t } = useT();
  const token = useAuthStore((state) => state.accessToken);
  const user = useAuthStore((state) => state.user);
  const base = `${process.env.NEXT_PUBLIC_API_URL}/v1`;

  const [queue, setQueue] = useState<ReviewQueueItem[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [tracks, setTracks] = useState<PlaybackTrack[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [reason, setReason] = useState('');
  const currentQuizId = queue.find((item) => item.session_id === selected)?.quiz_id ?? null;

  const fetcher = useCallback<typeof fetch>(
    (input, init) =>
      fetch(input, {
        ...init,
        headers: {
          ...(init?.headers ?? {}),
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
      }),
    [token],
  );

  const loadQueue = useCallback(async () => {
    if (!token) return;
    try {
      const items = await fetchReviewQueue(fetcher, base);
      setQueue(items);
      setSelected((current) =>
        current && items.some((item) => item.session_id === current)
          ? current
          : items[0]?.session_id ?? null,
      );
    } catch {
      setError('queue');
    }
  }, [base, fetcher, token]);

  useEffect(() => {
    void loadQueue();
  }, [loadQueue]);

  useEffect(() => {
    if (!token || !selected) {
      setTracks([]);
      return;
    }
    let cancelled = false;
    void (async () => {
      try {
        const front = await fetchPlayback(fetcher, base, selected, 'front');
        let side: PlaybackItem | null = null;
        try {
          side = await fetchPlayback(fetcher, base, selected, 'side');
        } catch {
          side = null;
        }
        if (cancelled) return;
        setTracks(
          [front, side]
            .filter((item): item is PlaybackItem => item !== null)
            .map(toTrack),
        );
      } catch {
        if (!cancelled) setTracks([]);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [base, fetcher, selected, token]);

  const decide = async (decision: 'confirmed' | 'rejected' | 'technical_failure') => {
    const comment = reason.trim();
    if (!selected || (decision !== 'confirmed' && comment.length < 3)) return;
    setBusy(true);
    setError(null);
    try {
      await decideReview(fetcher, base, selected, decision, comment || undefined);
      setReason('');
      setTracks([]);
      setSelected(null);
      await loadQueue();
    } catch {
      setError('decision');
    } finally {
      setBusy(false);
    }
  };

  if (!token) return null;
  if (user && !REVIEWER_ROLES.has(user.role)) {
    return <p className="p-4 text-sm text-muted-foreground">{t('proctoringReview.noAccess')}</p>;
  }

  return (
    <main className="mx-auto grid max-w-6xl gap-4 p-4 lg:grid-cols-[300px_1fr]">
      <aside className="grid gap-2 self-start rounded-2xl border border-border bg-card p-3">
        <h1 className="text-sm font-semibold">{t('proctoringReview.title')}</h1>
        {queue.length === 0 ? (
          <p className="text-sm text-muted-foreground">{t('proctoringReview.empty')}</p>
        ) : (
          <ul className="grid gap-1">
            {queue.map((item) => (
              <li key={item.session_id}>
                <button
                  type="button"
                  onClick={() => {
                    if (selected !== item.session_id) setReason('');
                    setSelected(item.session_id);
                  }}
                  aria-pressed={selected === item.session_id}
                  className={`w-full rounded-lg px-2 py-2 text-left text-sm ${
                    selected === item.session_id ? 'bg-muted font-medium' : 'hover:bg-muted/60'
                  }`}
                >
                  <span className="block">{item.student_name ?? item.session_id.slice(0, 8)}</span>
                  <span className="block text-xs text-muted-foreground">
                    {item.quiz_title ?? ''} · {new Date(item.started_at).toLocaleString()}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </aside>

      <section className="grid gap-3">
        {selected ? (
          <>
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-sm font-semibold">Запись попытки</h2>
              {currentQuizId ? (
                <Link className="text-sm underline" href={`/proctoring/settings/${currentQuizId}`}>
                  Настройки записи
                </Link>
              ) : null}
            </div>
            <ReviewPlayer tracks={tracks} />
            <label className="grid gap-1 text-sm">
              <span>{t('proctoringReview.reason')}</span>
              <textarea
                className="min-h-20 rounded-lg border border-border bg-background p-2"
                value={reason}
                onChange={(event) => setReason(event.target.value)}
                maxLength={1000}
                disabled={busy}
              />
              <span className="text-xs text-muted-foreground">{t('proctoringReview.reasonHint')}</span>
            </label>
            <div className="flex flex-wrap gap-2">
              <Button onClick={() => void decide('confirmed')} disabled={busy}>
                {t('proctoringReview.confirm')}
              </Button>
              <Button variant="outline" onClick={() => void decide('rejected')} disabled={busy || reason.trim().length < 3}>
                {t('proctoringReview.reject')}
              </Button>
              <Button
                variant="outline"
                onClick={() => void decide('technical_failure')}
                disabled={busy || reason.trim().length < 3}
              >
                {t('proctoringReview.technical')}
              </Button>
            </div>
            {error ? <p className="text-sm text-destructive">{t('proctoringReview.failed')}</p> : null}
          </>
        ) : (
          <p className="text-sm text-muted-foreground">{t('proctoringReview.select')}</p>
        )}
      </section>
    </main>
  );
}
