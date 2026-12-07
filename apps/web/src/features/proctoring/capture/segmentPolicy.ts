/**
 * Capture policy: pure decisions around segment size, retries and gaps.
 *
 * Kept separate from MediaRecorder so the rules can be tested without a camera
 * and reviewed without reading browser plumbing.
 */

export const SEGMENT_TARGET_MS = 8_000;
export const MAX_SEGMENT_BYTES = 8 * 1024 * 1024;
export const MAX_BUFFER_BYTES = 100 * 1024 * 1024;
export const UPLOAD_WINDOW_MS = 120_000;
export const MAX_UPLOAD_ATTEMPTS = 5;
/** Two neighbours further apart than this are not one continuous capture. */
export const CAPTURE_TOLERANCE_MS = 2_000;

export interface PendingSegment {
  index: number;
  bytes: number;
  startedAt: number;
  durationMs: number;
}

export function isSegmentTooLarge(bytes: number): boolean {
  return bytes > MAX_SEGMENT_BYTES;
}

export function bufferOverflow(bufferedBytes: number): boolean {
  return bufferedBytes > MAX_BUFFER_BYTES;
}

/** Exponential backoff with a cap; `attempt` starts at 1. */
export function backoffMs(attempt: number, base = 500, cap = 8_000): number {
  const normalized = Math.max(1, Math.floor(attempt));
  return Math.min(cap, base * 2 ** (normalized - 1));
}

/**
 * Retry network failures, throttling and server errors. A 4xx (except 408/429)
 * means the request itself is wrong — repeating it will not help.
 */
export function shouldRetry(status: number, attempts: number): boolean {
  if (attempts >= MAX_UPLOAD_ATTEMPTS) return false;
  if (status <= 0) return true;
  if (status === 408 || status === 429) return true;
  return status >= 500;
}

/** A hole in the recording: missing time between two captured segments. */
export function isGap(previousEndedAt: number, nextStartedAt: number): boolean {
  return nextStartedAt - previousEndedAt > CAPTURE_TOLERANCE_MS;
}

export function gapDurationMs(previousEndedAt: number, nextStartedAt: number): number {
  return Math.max(0, nextStartedAt - previousEndedAt);
}

/**
 * When the local buffer is full the oldest unsent segment is dropped, and the
 * gap must be reported rather than silently closing the hole.
 */
export function dropOldest(
  queue: PendingSegment[],
  bufferedBytes: number,
): { queue: PendingSegment[]; dropped: PendingSegment | null } {
  if (!bufferOverflow(bufferedBytes) || queue.length === 0) {
    return { queue, dropped: null };
  }
  const [dropped, ...rest] = queue;
  return { queue: rest, dropped };
}

/** Confirmation is idempotent: the same bytes must return the same result. */
export function isRetrySafe(previousChecksum: string, nextChecksum: string): boolean {
  return previousChecksum === nextChecksum;
}

export function sha256Hex(buffer: ArrayBuffer): Promise<string> {
  return crypto.subtle.digest('SHA-256', buffer).then((digest) =>
    Array.from(new Uint8Array(digest))
      .map((byte) => byte.toString(16).padStart(2, '0'))
      .join(''),
  );
}

export function formatIndex(index: number): string {
  return String(index).padStart(6, '0');
}
