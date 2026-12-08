'use client';

/**
 * Equipment check and recording for one quiz attempt.
 *
 * The server owns the state machine; this hook only follows it: create the
 * preparation context, record a short trial segment from the front camera,
 * wait until every required camera has delivered, then start the session and
 * keep recording until the attempt is submitted.
 */

import { useCallback, useEffect, useRef, useState } from 'react';

import {
  confirmSegment,
  createPreparation,
  issuePreparationTicket,
  issueSessionTicket,
  fetchPreparationStatus,
  fetchQuizProctoring,
  finalizeSession,
  presignSegments,
  startSession,
  type CameraRole,
  type MediaTarget,
  type QuizProctoringStatus,
} from './api';
import { MediaCapture, type CaptureDependencies } from './capture/MediaCapture';
import { SEGMENT_TARGET_MS } from './capture/segmentPolicy';

export type ProctoringPhase =
  | 'off'
  | 'loading'
  | 'needs-camera'
  | 'checking'
  | 'waiting-phone'
  | 'recording'
  | 'failed';

export interface ProctoringController {
  phase: ProctoringPhase;
  status: QuizProctoringStatus | null;
  detail: string | null;
  missingRoles: CameraRole[];
  phoneUrl: string | null;
  startCheck: () => Promise<void>;
  replacePhone: () => Promise<void>;
  finish: () => Promise<void> | undefined;
}

interface Options {
  quizId: string;
  enrollmentId: string | null;
  apiBase: string;
  token: string | null;
  durationMinutes: number;
}

const TRIAL_MS = SEGMENT_TARGET_MS + 500;
const POLL_MS = 2500;
const POLL_LIMIT = 120;

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => {
    setTimeout(resolve, ms);
  });
}

async function sha256Of(blob: Blob): Promise<string> {
  const digest = await crypto.subtle.digest('SHA-256', await blob.arrayBuffer());
  return Array.from(new Uint8Array(digest))
    .map((byte) => byte.toString(16).padStart(2, '0'))
    .join('');
}

export function useQuizProctoring(options: Options): ProctoringController {
  const { quizId, enrollmentId, apiBase, token, durationMinutes } = options;
  const hasToken = Boolean(token);
  const tokenRef = useRef(token);
  tokenRef.current = token;
  const [phase, setPhase] = useState<ProctoringPhase>('loading');
  const [status, setStatus] = useState<QuizProctoringStatus | null>(null);
  const [detail, setDetail] = useState<string | null>(null);
  const [missingRoles, setMissingRoles] = useState<CameraRole[]>([]);
  const [phoneUrl, setPhoneUrl] = useState<string | null>(null);

  const statusRef = useRef<QuizProctoringStatus | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const captureRef = useRef<MediaCapture | null>(null);
  const wakeLockRef = useRef<{ release: () => Promise<void> } | null>(null);
  const sessionRef = useRef<string | null>(null);
  const busyRef = useRef(false);

  const fetcher = useCallback<typeof fetch>(
    (input, init) =>
      fetch(input, {
        ...init,
        headers: {
          ...(init?.headers ?? {}),
          ...(tokenRef.current ? { Authorization: `Bearer ${tokenRef.current}` } : {}),
        },
      }),
    [],
  );

  const depsFor = useCallback(
    (role: CameraRole, generation: number, target: MediaTarget): CaptureDependencies => ({
      presign: (indexes) =>
        presignSegments(fetcher, apiBase, target, role, generation, indexes),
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
      confirm: (payload) => confirmSegment(fetcher, apiBase, payload),
      now: () => Date.now(),
      sleep: delay,
      sha256: sha256Of,
    }),
    [apiBase, fetcher],
  );

  useEffect(() => {
    if (!hasToken) {
      setPhase('off');
      return;
    }
    let cancelled = false;
    void (async () => {
      try {
        const loaded = await fetchQuizProctoring(fetcher, apiBase, quizId);
        if (cancelled) return;
        statusRef.current = loaded;
        setStatus(loaded);
        if (!loaded.enabled) {
          setPhase('off');
          return;
        }
        setPhase('needs-camera');
      } catch {
        if (!cancelled) setPhase('off');
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [apiBase, fetcher, hasToken, quizId]);

  const startCheck = useCallback(async () => {
    if (busyRef.current) return;
    busyRef.current = true;
    setDetail(null);
    setPhoneUrl(null);
    setPhase('checking');
    try {
      let loaded = statusRef.current;
      if (!loaded) {
        loaded = await fetchQuizProctoring(fetcher, apiBase, quizId);
        statusRef.current = loaded;
        setStatus(loaded);
      }
      if (!loaded.enabled || !loaded.policy_id) {
        setPhase('off');
        return;
      }

      if (loaded.session_id && loaded.session_state === 'active') {
        const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' }, audio: false });
        streamRef.current = stream;
        const binding = await issueSessionTicket(fetcher, apiBase, loaded.session_id, 'front');
        const target = { session_id: loaded.session_id };
        const capture = new MediaCapture({ role: 'front', generation: binding.generation,
          target, deps: depsFor('front', binding.generation, target) });
        capture.start(stream);
        captureRef.current = capture;
        sessionRef.current = loaded.session_id;
        setPhase('recording');
        return;
      }

      let preparationId = loaded.preparation_id;
      if (!preparationId) {
        const created = await createPreparation(fetcher, apiBase, {
          quiz_id: quizId,
          policy_id: loaded.policy_id,
          ...(enrollmentId ? { enrollment_id: enrollmentId } : {}),
        });
        preparationId = created.id;
        const next = { ...loaded, preparation_id: preparationId };
        statusRef.current = next;
        setStatus(next);
      }

      // Only a dual-camera policy needs the phone; a single-camera attempt on
      // the same device must not be sent a link to itself.
      if (loaded.camera_roles.includes('side')) {
        const phoneTicket = await issuePreparationTicket(fetcher, apiBase, preparationId);
        setPhoneUrl(window.location.origin + '/m/' + encodeURIComponent(phoneTicket.ticket));
      }

      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'user' },
        audio: false,
      });
      streamRef.current = stream;

      const trialTarget: MediaTarget = { preparation_id: preparationId };
      const trial = new MediaCapture({
        role: 'front',
        generation: 1,
        target: trialTarget,
        deps: depsFor('front', 1, trialTarget),
      });
      trial.start(stream);
      await delay(TRIAL_MS);
      await trial.stop();

      setPhase('waiting-phone');
      let ready = false;
      for (let attempt = 0; attempt < POLL_LIMIT; attempt += 1) {
        const preparation = await fetchPreparationStatus(fetcher, apiBase, preparationId);
        const missing = preparation.roles
          .filter((role) => !role.delivered)
          .map((role) => role.role);
        setMissingRoles(missing);
        if (preparation.ready) {
          ready = true;
          break;
        }
        await delay(POLL_MS);
      }
      if (!ready) throw new Error('proctoring_phone_missing');

      const session = await startSession(fetcher, apiBase, {
        preparation_id: preparationId,
        duration_minutes: Math.max(1, Math.min(Math.round(durationMinutes) || 60, 480)),
      });
      const binding = await issueSessionTicket(fetcher, apiBase, session.id, 'front');
      const sessionTarget: MediaTarget = { session_id: session.id };
      const capture = new MediaCapture({
        role: 'front',
        generation: binding.generation,
        target: sessionTarget,
        deps: depsFor('front', binding.generation, sessionTarget),
      });
      capture.start(stream);
      captureRef.current = capture;
      sessionRef.current = session.id;
      setPhoneUrl(null);
      if ('wakeLock' in navigator) {
        try {
          const manager = (navigator as unknown as { wakeLock: { request: (type: string) => Promise<{ release: () => Promise<void> }> } }).wakeLock;
          wakeLockRef.current = await manager.request('screen');
        } catch {
          // The screen lock is best effort; recording must not depend on it.
        }
      }
      setMissingRoles([]);
      setPhase('recording');
    } catch (error) {
      streamRef.current?.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
      const message =
        error instanceof Error
          ? error.name === 'NotAllowedError'
            ? 'camera_permission_denied'
            : error.message
          : 'proctoring_failed';
      setDetail(message);
      setPhoneUrl(null);
      setPhase('failed');
    } finally {
      busyRef.current = false;
    }
  }, [apiBase, depsFor, enrollmentId, fetcher, quizId, durationMinutes]);

  const finishRecording = useCallback(async () => {
    const capture = captureRef.current;
    captureRef.current = null;
    if (capture) {
      try {
        await capture.stop();
      } catch {
        // Stop is best effort: the server still has every confirmed segment.
      }
    }
    const sessionId = sessionRef.current;
    sessionRef.current = null;
    if (sessionId) {
      try {
        await finalizeSession(fetcher, apiBase, sessionId);
      } catch {
        // The deadline closes the session even if this call is lost.
      }
    }
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    await wakeLockRef.current?.release().catch(() => undefined);
    wakeLockRef.current = null;
    setPhoneUrl(null);
    setPhase('off');
  }, [apiBase, fetcher]);

  const finish = useCallback(() => {
    if (captureRef.current || sessionRef.current || streamRef.current || wakeLockRef.current) {
      return finishRecording();
    }
  }, [finishRecording]);

  const replacePhone = useCallback(async () => {
    const sessionId = sessionRef.current;
    if (!sessionId || busyRef.current) return;
    busyRef.current = true;
    setDetail(null);
    try {
      const binding = await issueSessionTicket(fetcher, apiBase, sessionId, 'side');
      setPhoneUrl(`${window.location.origin}/m/${encodeURIComponent(binding.ticket)}`);
    } catch {
      setDetail('phone_connection_failed');
    } finally {
      busyRef.current = false;
    }
  }, [apiBase, fetcher]);

  useEffect(
    () => () => {
      streamRef.current?.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    },
    [],
  );

  return { phase, status, detail, missingRoles, phoneUrl, startCheck, replacePhone, finish };
}
