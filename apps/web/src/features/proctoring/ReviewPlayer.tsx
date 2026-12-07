'use client';

/**
 * Review player for a proctored attempt.
 *
 * Two tracks share one clock: seeking one seeks the other, and a recording gap
 * is shown as a gap rather than as a silent jump. When assembly has not
 * finished, the player says so instead of rendering an empty <video>.
 */

import { useCallback, useMemo, useRef, useState } from 'react';

import { useT } from '@/i18n/useT';

export interface PlaybackGap {
  from: string;
  to: string;
  duration_ms: number;
  reason: string;
}

export interface PlaybackTrack {
  role: 'front' | 'side';
  state: string;
  assembled_url: string | null;
  segments: Array<{ index: number; url: string; duration_ms: number; capture_started_at: string }>;
  timeline: {
    media_duration_ms: number;
    gaps: PlaybackGap[];
    complete: boolean;
    segments: Array<{
      index: number;
      capture_started_at: string;
      duration_ms: number;
      media_start_ms: number | null;
      state: string;
    }>;
  };
}

export interface ReviewEvent {
  id: string;
  at: string;
  label: string;
}

export interface ReviewPlayerProps {
  tracks: PlaybackTrack[];
  events?: ReviewEvent[];
}

function formatOffset(ms: number): string {
  const total = Math.max(0, Math.floor(ms / 1000));
  const minutes = Math.floor(total / 60);
  const seconds = total % 60;
  return `${minutes}:${String(seconds).padStart(2, '0')}`;
}

export function ReviewPlayer({ tracks, events = [] }: ReviewPlayerProps) {
  const { t } = useT();
  const frontRef = useRef<HTMLVideoElement | null>(null);
  const sideRef = useRef<HTMLVideoElement | null>(null);
  const [duration, setDuration] = useState(0);
  const [current, setCurrent] = useState(0);
  const [activeEvent, setActiveEvent] = useState<string | null>(null);

  const ordered = useMemo(
    () => [...tracks].sort((a, b) => (a.role === 'front' ? -1 : 1) - (b.role === 'front' ? -1 : 1)),
    [tracks],
  );
  const gaps = useMemo(() => tracks.flatMap((track) => track.timeline.gaps), [tracks]);
  const playable = ordered.filter((track) => Boolean(track.assembled_url));
  const collecting = tracks.length > 0 && playable.length === 0;

  const seekTo = useCallback(
    (seconds: number) => {
      const target = Math.max(0, Math.min(seconds, duration || seconds));
      for (const ref of [frontRef, sideRef]) {
        const element = ref.current;
        if (element) element.currentTime = target;
      }
      setCurrent(target);
    },
    [duration],
  );

  const sync = useCallback((source: HTMLVideoElement) => {
    setCurrent(source.currentTime);
    for (const ref of [frontRef, sideRef]) {
      const element = ref.current;
      if (element && element !== source && Math.abs(element.currentTime - source.currentTime) > 0.35) {
        element.currentTime = source.currentTime;
      }
    }
  }, []);

  /**
   * Wall-clock moment to media offset, using the timeline the server built.
   * Returns null when the moment falls inside a recording gap.
   */
  const resolveMediaSeconds = useCallback(
    (at: string): number | null => {
      const target = Date.parse(at);
      if (Number.isNaN(target)) return null;
      let best: { start: number; media: number; duration: number } | null = null;
      for (const track of tracks) {
        for (const segment of track.timeline.segments ?? []) {
          if (segment.media_start_ms === null) continue;
          const start = Date.parse(segment.capture_started_at);
          if (Number.isNaN(start) || start > target) continue;
          if (!best || start > best.start) {
            best = { start, media: segment.media_start_ms, duration: segment.duration_ms };
          }
        }
      }
      if (!best) return null;
      const offset = target - best.start;
      if (offset > best.duration) return null;
      return (best.media + offset) / 1000;
    },
    [tracks],
  );

  if (collecting) {
    return (
      <section className="rounded-2xl border border-border bg-card p-6" aria-live="polite">
        <h2 className="text-lg font-semibold">{t('proctoringPlayer.title')}</h2>
        <p className="mt-2 text-sm text-muted-foreground">{t('proctoringPlayer.collecting')}</p>
      </section>
    );
  }

  return (
    <section className="grid gap-4 rounded-2xl border border-border bg-card p-5">
      <header className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-lg font-semibold">{t('proctoringPlayer.title')}</h2>
        {gaps.length > 0 ? (
          <span className="text-xs font-medium text-muted-foreground">
            {t('proctoringPlayer.gap')}: {gaps.length}
          </span>
        ) : null}
      </header>

      <div className="grid gap-3 lg:grid-cols-2">
        {ordered.map((track) => (
          <figure key={track.role} className="grid gap-2">
            <figcaption className="text-xs font-medium text-muted-foreground">
              {track.role === 'front' ? t('proctoringPlayer.front') : t('proctoringPlayer.side')}
            </figcaption>
            {track.assembled_url ? (
              <video
                ref={track.role === 'front' ? frontRef : sideRef}
                src={track.assembled_url}
                controls
                muted
                playsInline
                preload="metadata"
                className="w-full rounded-lg border border-border bg-black"
                onLoadedMetadata={(event) => setDuration(event.currentTarget.duration || 0)}
                onTimeUpdate={(event) => sync(event.currentTarget)}
              />
            ) : (
              <div className="grid min-h-40 place-items-center rounded-lg border border-dashed border-border text-sm text-muted-foreground">
                {t('proctoringPlayer.collecting')}
              </div>
            )}
          </figure>
        ))}
      </div>

      <label className="grid gap-1 text-xs text-muted-foreground">
        <span>{formatOffset(current * 1000)}</span>
        <input
          type="range"
          min={0}
          max={duration || 0}
          step={0.5}
          value={Math.min(current, duration || 0)}
          onChange={(event) => seekTo(Number(event.target.value))}
          aria-label={t('proctoringPlayer.jump')}
        />
      </label>

      {gaps.length > 0 ? (
        <ul className="grid gap-2">
          {gaps.map((gap) => (
            <li
              key={`${gap.from}-${gap.to}`}
              className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border px-3 py-2 text-sm"
            >
              <span>
                {t('proctoringPlayer.gap')} · {Math.round(gap.duration_ms / 1000)} s
              </span>
              <span className="text-xs text-muted-foreground">{gap.reason}</span>
            </li>
          ))}
        </ul>
      ) : null}

      <div className="grid gap-2">
        <h3 className="text-sm font-semibold">{t('proctoringPlayer.events')}</h3>
        {events.length === 0 ? (
          <p className="text-sm text-muted-foreground">{t('proctoringPlayer.noEvents')}</p>
        ) : (
          <ul className="grid gap-1">
            {events.map((item) => (
              <li key={item.id}>
                <button
                  type="button"
                  className="w-full rounded-md px-2 py-1 text-left text-sm hover:bg-muted"
                  onClick={() => {
                    setActiveEvent(item.id);
                    const seconds = resolveMediaSeconds(item.at);
                    if (seconds !== null) seekTo(seconds);
                  }}
                  aria-pressed={activeEvent === item.id}
                >
                  {item.label}
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
