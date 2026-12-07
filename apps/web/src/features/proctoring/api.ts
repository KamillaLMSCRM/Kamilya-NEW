/**
 * Media API client for proctoring capture.
 *
 * The browser uploads segments straight to object storage with the presigned
 * URL; this client only asks for links, confirms what the server stored and
 * reports technical events. Nothing here carries video bytes through the API.
 */

export type CameraRole = 'front' | 'side';

export interface PresignedSegment {
  index: number;
  key: string;
  url: string;
}

export interface PresignResponse {
  segments: PresignedSegment[];
  expires_in: number;
}

export interface ConfirmPayload {
  role: CameraRole;
  generation: number;
  index: number;
  size: number;
  sha256: string;
  capture_started_at: string;
  duration_ms: number;
  session_id?: string;
  preparation_id?: string;
}

export interface ConfirmResponse {
  accepted: boolean;
  code: string | null;
  gap: boolean;
}

export interface TechnicalEvent {
  role?: CameraRole;
  event_type: string;
  source: 'server' | 'browser' | 'analyzer';
  started_at: string;
  ended_at?: string;
  detector_version?: string;
  payload?: Record<string, unknown>;
}

export interface MediaTarget {
  session_id?: string;
  preparation_id?: string;
}

export class MediaApiError extends Error {
  constructor(
    readonly code: string,
    readonly status: number,
  ) {
    super(code);
    this.name = 'MediaApiError';
  }
}

type Fetcher = typeof fetch;

async function call<T>(
  fetcher: Fetcher,
  base: string,
  path: string,
  body?: unknown,
  init: RequestInit = {},
): Promise<T> {
  const response = await fetcher(`${base}${path}`, {
    ...init,
    method: init.method ?? 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(init.headers ?? {}),
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) {
    const detail = await response
      .json()
      .then((value: { detail?: unknown }) => (typeof value.detail === 'string' ? value.detail : ''))
      .catch(() => '');
    throw new MediaApiError(detail || `http_${response.status}`, response.status);
  }
  return (await response.json()) as T;
}

export function presignSegments(
  fetcher: Fetcher,
  base: string,
  target: MediaTarget,
  role: CameraRole,
  generation: number,
  indexes: number[],
): Promise<PresignResponse> {
  return call<PresignResponse>(fetcher, base, '/media/segments/presign', {
    ...target,
    role,
    generation,
    indexes,
  });
}

export function confirmSegment(
  fetcher: Fetcher,
  base: string,
  payload: ConfirmPayload,
): Promise<ConfirmResponse> {
  return call<ConfirmResponse>(fetcher, base, '/media/segments/confirm', payload);
}

export function reportEvent(
  fetcher: Fetcher,
  base: string,
  target: MediaTarget,
  event: TechnicalEvent,
): Promise<{ accepted: boolean }> {
  return call(fetcher, base, '/media/events', { ...target, ...event });
}

export function finalizeSession(
  fetcher: Fetcher,
  base: string,
  sessionId: string,
): Promise<{ state: string; upload_window_ends_at: string }> {
  return call(fetcher, base, `/media/sessions/${sessionId}/finalize`, undefined);
}

/** Phone routes use the ticket in the path instead of an authenticated session. */
export function ticketPath(ticket: string, suffix: string): string {
  return `/media/t/${encodeURIComponent(ticket)}${suffix}`;
}

export interface QuizProctoringStatus {
  enabled: boolean;
  reason: string | null;
  policy_id: string | null;
  mode: string | null;
  camera_roles: string[];
  retention_days: number | null;
  preparation_id: string | null;
  session_id: string | null;
  session_state: string | null;
}

export interface CreatedPreparation {
  id: string;
  state: string;
  expires_at: string;
  roles: CameraRole[];
}

export interface PreparationStatus {
  id: string;
  state: string;
  ready: boolean;
  roles: Array<{ role: CameraRole; delivered: boolean }>;
}

export interface StartedSession {
  id: string;
  state: string;
  started_at: string;
  deadline_at: string;
  quiz_id: string;
}

export function fetchQuizProctoring(
  fetcher: Fetcher,
  base: string,
  quizId: string,
): Promise<QuizProctoringStatus> {
  return call<QuizProctoringStatus>(fetcher, base, `/media/quizzes/${quizId}/status`, undefined, {
    method: 'GET',
  });
}

export function createPreparation(
  fetcher: Fetcher,
  base: string,
  payload: { quiz_id: string; policy_id: string; enrollment_id?: string; assignment_id?: string },
): Promise<CreatedPreparation> {
  return call<CreatedPreparation>(fetcher, base, '/media/preparations', payload);
}

export function fetchPreparationStatus(
  fetcher: Fetcher,
  base: string,
  preparationId: string,
): Promise<PreparationStatus> {
  return call<PreparationStatus>(
    fetcher,
    base,
    `/media/preparations/${preparationId}`,
    undefined,
    { method: 'GET' },
  );
}

export function startSession(
  fetcher: Fetcher,
  base: string,
  payload: { preparation_id: string; duration_minutes: number },
): Promise<StartedSession> {
  return call<StartedSession>(fetcher, base, '/media/sessions', payload);
}

export interface ReviewQueueItem {
  session_id: string;
  quiz_id: string;
  quiz_title: string | null;
  student_name: string | null;
  state: string;
  started_at: string;
  finalized_at: string | null;
  gap_seconds: number;
}

export interface PlaybackItem {
  role: string;
  state: string;
  timeline: Record<string, unknown>;
  segments: Array<{ index: number; url: string; duration_ms: number; capture_started_at: string }>;
  assembled_url: string | null;
}

export function fetchReviewQueue(
  fetcher: Fetcher,
  base: string,
  limit = 50,
): Promise<ReviewQueueItem[]> {
  return call<ReviewQueueItem[]>(fetcher, base, `/media/review/queue?limit=${limit}`, undefined, {
    method: 'GET',
  });
}

export function fetchPlayback(
  fetcher: Fetcher,
  base: string,
  sessionId: string,
  role: CameraRole,
): Promise<PlaybackItem> {
  return call<PlaybackItem>(
    fetcher,
    base,
    `/media/sessions/${sessionId}/playback?role=${role}`,
    undefined,
    { method: 'GET' },
  );
}

export function decideReview(
  fetcher: Fetcher,
  base: string,
  sessionId: string,
  decision: 'confirmed' | 'rejected' | 'technical_failure',
  reason?: string,
): Promise<{ session_id: string; decision: string; state: string; created_at: string }> {
  return call(fetcher, base, `/media/sessions/${sessionId}/review`, {
    decision,
    ...(reason ? { reason } : {}),
  });
}

export function issuePreparationTicket(
  fetcher: Fetcher,
  base: string,
  preparationId: string,
  role: CameraRole = 'side',
): Promise<{ ticket: string; role: string; generation: number; expires_at: string; prefix: string }> {
  return call(fetcher, base, `/media/preparations/${preparationId}/tickets?role=${role}`);
}

export function phoneTargetStatus(
  fetcher: Fetcher,
  base: string,
  ticket: string,
): Promise<{ session_id: string | null; role: string; ticket: string | null; generation: number; state: string }> {
  return call(fetcher, base, `/media/t/${encodeURIComponent(ticket)}/status`, undefined, {
    method: 'GET',
  });
}

export function issueSessionTicket(
  fetcher: Fetcher,
  base: string,
  sessionId: string,
  role: CameraRole,
): Promise<{ ticket: string; generation: number }> {
  return call(fetcher, base, `/media/sessions/${sessionId}/tickets?role=${role}`);
}

export interface QuizPolicy {
  quiz_id: string;
  version: number;
  mode: string;
  retention_days: number;
  notification_version: string;
  camera_roles: string[];
}

export function fetchQuizPolicy(
  fetcher: Fetcher,
  base: string,
  quizId: string,
): Promise<QuizPolicy | null> {
  return call<QuizPolicy | null>(fetcher, base, `/media/quizzes/${quizId}/policy`, undefined, {
    method: 'GET',
  });
}

export function saveQuizPolicy(
  fetcher: Fetcher,
  base: string,
  quizId: string,
  payload: { mode: string; retention_days: number; notification_version: string },
): Promise<QuizPolicy> {
  return call<QuizPolicy>(fetcher, base, `/media/quizzes/${quizId}/policy`, payload, {
    method: 'PUT',
  });
}
