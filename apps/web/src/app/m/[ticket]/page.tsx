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

import { phoneTargetStatus, ticketPath } from '@/features/proctoring/api';
import { MediaCapture, type CaptureDependencies } from '@/features/proctoring/capture/MediaCapture';

type PhoneState = 'starting' | 'preparing' | 'recording' | 'failed';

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
    let polling: ReturnType<typeof setInterval> | null = null;
    let ticket = linkTicket;

    const post = async (path: string, body: unknown) => {
      const response = await fetch(`${base}${ticketPath(ticket, path)}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      if (!response.ok) {
        throw Object.assign(new Error('media_api'), { status: response.status });
      }
      return response.json();
    };

    const deps: CaptureDependencies = {
      presign: (indexes) => post('/segments/presign', { role: 'side', generation: 1, indexes }),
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
      confirm: (payload) => post('/segments/confirm', payload),
      now: () => Date.now(),
      sleep: (ms) =>
        new Promise((resolve) => {
          setTimeout(resolve, ms);
        }),
      sha256: sha256Of,
    };

    const startCapture = (stream: MediaStream) => {
      captureRef.current?.stop().catch(() => undefined);
      const capture = new MediaCapture({ role: 'side', generation: 1, target: {}, deps });
      capture.start(stream);
      captureRef.current = capture;
    };

    void (async () => {
      try {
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
        startCapture(stream);
        setState('preparing');

        polling = setInterval(() => {
          void (async () => {
            try {
              const status = await phoneTargetStatus(
                (input, init) => fetch(input, init),
                base,
                ticket,
              );
              if (!status.session_id || !status.ticket || status.ticket === ticket) return;
              ticket = status.ticket;
              startCapture(stream);
              setState('recording');
            } catch {
              // A failed poll must not stop the camera; the next tick retries.
            }
          })();
        }, 3000);
      } catch {
        if (!cancelled) setState('failed');
      }
    })();

    return () => {
      cancelled = true;
      if (polling) clearInterval(polling);
      void captureRef.current?.stop().catch(() => undefined);
      streamRef.current?.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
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
        {state === 'failed' ? 'Не удалось включить камеру. Разрешите доступ и обновите страницу.' : null}
      </p>
    </main>
  );
}
