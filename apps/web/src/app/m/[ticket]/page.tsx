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

type PhoneState = 'starting' | 'preparing' | 'recording' | 'connecting' | 'finished' | 'expired' | 'permission' | 'camera';

const phoneStatus: Record<PhoneState, { title: string; description?: string; className: string }> = {
  starting: { title: 'Включаем камеру', className: 'text-sky-300' },
  preparing: { title: 'Камера подключена', description: 'Ждём начала теста.', className: 'text-sky-300' },
  recording: { title: 'Идёт запись', description: 'Оставьте эту вкладку открытой и не блокируйте экран.', className: 'text-red-300' },
  connecting: { title: 'Восстанавливаем связь', description: 'Проверьте интернет и оставьте вкладку открытой.', className: 'text-amber-300' },
  finished: { title: 'Запись завершена', description: 'Камера отключена. Эту вкладку можно закрыть.', className: 'text-emerald-300' },
  expired: { title: 'Ссылка больше не действует', description: 'Если тест продолжается, отсканируйте новый QR-код на компьютере.', className: 'text-amber-300' },
  permission: { title: 'Нужен доступ к камере', description: 'Разрешите камеру для этого сайта и нажмите «Подключить камеру».', className: 'text-amber-300' },
  camera: { title: 'Камера временно недоступна', description: 'Закройте другие окна, которые используют камеру, и попробуйте ещё раз.', className: 'text-amber-300' },
};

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
  const retryRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    if (!linkTicket) return;
    const base = `${process.env.NEXT_PUBLIC_API_URL}/v1`;
    let cancelled = false;
    let polling: ReturnType<typeof setTimeout> | null = null;
    let ticket = linkTicket;
    let captureTicket: string | null = null;
    let pending = false;
    let finished = false;
    let needsCameraAction = false;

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

    const releaseCamera = async () => {
      const capture = captureRef.current;
      const stream = streamRef.current;
      captureRef.current = null;
      streamRef.current = null;
      await capture?.stopRecording().catch(() => undefined);
      stream?.getTracks().forEach((track) => track.stop());
      if (videoRef.current?.srcObject === stream) videoRef.current.srcObject = null;
      void capture?.stop().catch(() => undefined);
    };

    const check = async (requestCamera: boolean) => {
      if (cancelled || finished || pending) return;
      pending = true;
      if (polling) clearTimeout(polling);
      try {
        const status = await phoneTargetStatus(fetch, base, ticket);
        if (cancelled) return;
        if (status.state !== 'preparing' && status.state !== 'active') {
          finished = true;
          await releaseCamera();
          if (!cancelled) setState('finished');
          return;
        }
        ticket = status.ticket ?? ticket;
        let stream = streamRef.current;
        const originalStream = stream;
        const cameraLive = stream?.getVideoTracks().some((track) => track.readyState === 'live');
        if (!cameraLive && requestCamera && document.visibilityState === 'visible') {
          await captureRef.current?.stopRecording().catch(() => undefined);
          stream?.getTracks().forEach((track) => track.stop());
          try {
            stream = await navigator.mediaDevices.getUserMedia({
              video: { facingMode: 'environment' },
              audio: false,
            });
          } catch (error) {
            needsCameraAction = true;
            if (!cancelled) setState(error instanceof Error && error.name === 'NotAllowedError' ? 'permission' : 'camera');
            return;
          }
          if (cancelled) {
            stream.getTracks().forEach((track) => track.stop());
            return;
          }
          needsCameraAction = false;
          streamRef.current = stream;
          if (videoRef.current) videoRef.current.srcObject = stream;
        }
        if (!stream?.getVideoTracks().some((track) => track.readyState === 'live')) {
          if (!needsCameraAction && document.visibilityState === 'visible') setState('camera');
          return;
        }

        if (captureTicket !== ticket || !captureRef.current) {
          void captureRef.current?.stop().catch(() => undefined);
          captureRef.current = new MediaCapture({
            role: 'side', generation: status.generation, target: {}, deps: captureDeps(ticket, status.generation),
          });
          captureTicket = ticket;
          captureRef.current.start(stream);
        } else if (stream !== originalStream) {
          // Keep the counter and buffered chunks when Android returns the camera
          // to this page within the same pairing.
          captureRef.current.start(stream);
        }
        setState(status.state === 'active' ? 'recording' : 'preparing');
      } catch (error) {
        if (cancelled) return;
        if (error instanceof MediaApiError && [401, 403, 404].includes(error.status)) {
          finished = true;
          await releaseCamera();
          if (!cancelled) setState('expired');
        } else {
          setState('connecting');
        }
      } finally {
        pending = false;
        if (!cancelled && !finished) polling = setTimeout(() => void check(!needsCameraAction), 3000);
      }
    };

    const onReturn = () => {
      if (document.visibilityState === 'visible') void check(!needsCameraAction);
    };
    retryRef.current = () => {
      needsCameraAction = false;
      void check(true);
    };
    document.addEventListener('visibilitychange', onReturn);
    window.addEventListener('online', onReturn);
    void check(true);
    return () => {
      cancelled = true;
      retryRef.current = null;
      document.removeEventListener('visibilitychange', onReturn);
      window.removeEventListener('online', onReturn);
      if (polling) clearTimeout(polling);
      void releaseCamera();
    };
  }, [linkTicket]);

  const display = phoneStatus[state];
  return (
    <main className="flex min-h-dvh flex-col gap-3 bg-black p-3 text-white">
      <div className="rounded-xl border border-white/20 bg-neutral-900 p-4" role="status">
        <h1 className={`text-2xl font-semibold ${display.className}`}>{display.title}</h1>
        {display.description ? <p className="mt-1 text-base">{display.description}</p> : null}
      </div>
      {state === 'camera' || state === 'permission' ? (
        <button className="rounded-lg bg-white px-4 py-3 font-semibold text-black" onClick={() => retryRef.current?.()}>
          Подключить камеру
        </button>
      ) : null}
      <video
        ref={videoRef}
        autoPlay
        muted
        playsInline
        hidden={state === 'finished' || state === 'expired'}
        className="min-h-0 w-full rounded-xl bg-black object-contain"
      />
    </main>
  );
}
