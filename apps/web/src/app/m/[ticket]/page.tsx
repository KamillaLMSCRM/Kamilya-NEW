'use client';

/**
 * Phone camera for the attempt (G3).
 *
 * The link carries a preparation ticket: the phone records a trial segment so
 * the computer can see it works. When the attempt starts the server hands back
 * a session ticket and the phone switches to the recording, keeping the same
 * camera stream. No sound is captured.
 */

import { useParams } from 'next/navigation';
import { useEffect, useRef, useState } from 'react';

import { MediaApiError, phoneTargetStatus, ticketPath } from '@/features/proctoring/api';
import { MediaCapture, type CaptureDependencies } from '@/features/proctoring/capture/MediaCapture';

type PhoneState = 'starting' | 'preparing' | 'recording' | 'finished' | 'failed';

async function sha256Of(blob: Blob): Promise<string> {
  const digest = await crypto.subtle.digest('SHA-256', await blob.arrayBuffer());
  return Array.from(new Uint8Array(digest))
    .map((byte) => byte.toString(16).padStart(2, '0'))
    .join('');
}

export default function PhoneCapturePage() {
  const params = useParams();
  const linkTicket = String(params?.ticket ?? '');
  const [state, setState] = useState<PhoneState>('starting');
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const captureRef = useRef<MediaCapture | null>(null);

  useEffect(() => {
    if (!linkTicket) return;
    const base = `${process.env.NEXT_PUBLIC_API_URL}/v1`;
    let cancelled = false;
    let polling: ReturnType<typeof setTimeout> | null = null;
    let ticket = linkTicket;

    const post = async (captureTicket: string, path: string, body: unknown) => {
      const response = await fetch(`${base}${ticketPath(captureTicket, path)}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      if (!response.ok) {
        throw Object.assign(new Error('media_api'), { status: response.status });
      }
      return response.json();
    };

    const captureDeps = (captureTicket: string, generation: number): CaptureDependencies => ({
      presign: (indexes) => post(captureTicket, '/segments/presign', { role: 'side', generation, indexes }),
      upload: async (url, blob) => {
        const response = await fetch(url, {
          method: 'PUT',
          body: blob,
          headers: { 'Content-Type': blob.type || 'video/webm' },
        });
        if (!response.ok) {
          throw Object.assign(new Error('upload_failed'), { status: response.status });
        }
      },
      confirm: (payload) => post(captureTicket, '/segments/confirm', payload),
      now: () => Date.now(),
      sleep: (ms) =>
        new Promise((resolve) => {
          setTimeout(resolve, ms);
        }),
      sha256: sha256Of,
    });

    const startCapture = (stream: MediaStream, captureTicket: string, generation: number) => {
      void captureRef.current?.stop().catch(() => undefined);
      const capture = new MediaCapture({ role: 'side', generation, target: {}, deps: captureDeps(captureTicket, generation) });
      capture.start(stream);
      captureRef.current = capture;
    };

    const stopCapture = async () => {
      const capture = captureRef.current;
      const stream = streamRef.current;
      captureRef.current = null;
      streamRef.current = null;
      await capture?.stop().catch(() => undefined);
      stream?.getTracks().forEach((track) => track.stop());
    };

    const poll = async () => {
      try {
        const status = await phoneTargetStatus(fetch, base, ticket);
        if (cancelled) return;
        if (status.state !== 'preparing' && status.state !== 'active') {
          setState('finished');
          await stopCapture();
          return;
        }
        if (status.ticket && streamRef.current) {
          ticket = status.ticket;
          startCapture(streamRef.current, ticket, status.generation);
          setState('recording');
        }
      } catch (error) {
        if (error instanceof MediaApiError && [401, 403, 404].includes(error.status)) {
          if (!cancelled) setState('finished');
          await stopCapture();
          return;
        }
      }
      if (!cancelled) polling = setTimeout(() => void poll(), 3000);
    };

    void (async () => {
      try {
        const status = await phoneTargetStatus(fetch, base, ticket);
        if (cancelled) return;
        if (status.state !== 'active' && status.state !== 'preparing') {
          setState('finished');
          return;
        }
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: 'environment' },
          audio: false,
        });
        if (cancelled) {
          stream.getTracks().forEach((track) => track.stop());
          return;
        }
        streamRef.current = stream;
        if (videoRef.current) videoRef.current.srcObject = stream;
        ticket = status.ticket ?? ticket;
        startCapture(stream, ticket, status.generation);
        setState(status.state === 'active' ? 'recording' : 'preparing');
        polling = setTimeout(() => void poll(), 3000);
      } catch {
        if (!cancelled) setState('failed');
      }
    })();

    return () => {
      cancelled = true;
      if (polling) clearTimeout(polling);
      void stopCapture();
    };
  }, [linkTicket]);

  return (
    <main className="grid min-h-dvh gap-3 bg-black p-3 text-white">
      <video
        ref={videoRef}
        autoPlay
        muted
        playsInline
        className="w-full rounded-xl bg-black"
      />
      <p className="text-center text-sm" aria-live="polite">
        {state === 'starting' ? 'Включаем камеру…' : null}
        {state === 'preparing' ? 'Камера работает. Ждём начала теста.' : null}
        {state === 'recording' ? 'Идёт запись. Не блокируйте экран.' : null}
        {state === 'finished' ? 'Запись завершена или ссылка больше не действует.' : null}
        {state === 'failed' ? 'Не удалось включить камеру. Разрешите доступ и обновите страницу.' : null}
      </p>
    </main>
  );
}
