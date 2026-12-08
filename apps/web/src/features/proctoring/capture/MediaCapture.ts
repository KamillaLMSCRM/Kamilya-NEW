/**
 * Segment capture driver.
 *
 * MediaRecorder produces chunks whose boundaries are not guaranteed, so this
 * driver owns numbering and timing, uploads each chunk straight to storage with
 * a presigned URL, and only frees it after the server confirms the bytes.
 * Failures are retried; a full buffer drops the oldest segment and reports a
 * gap instead of pretending the recording is continuous.
 */

import type { CameraRole, ConfirmPayload, ConfirmResponse, MediaTarget, PresignResponse } from '../api';
import {
  CAPTURE_TOLERANCE_MS,
  MAX_UPLOAD_ATTEMPTS,
  SEGMENT_TARGET_MS,
  backoffMs,
  bufferOverflow,
  dropOldest,
  formatIndex,
  shouldRetry,
  type PendingSegment,
} from './segmentPolicy';

export interface CaptureDependencies {
  presign(indexes: number[]): Promise<PresignResponse>;
  upload(url: string, blob: Blob): Promise<void>;
  confirm(payload: ConfirmPayload): Promise<ConfirmResponse>;
  reportGap?(fromMs: number, toMs: number): void;
  now(): number;
  sleep(ms: number): Promise<void>;
  sha256(blob: Blob): Promise<string>;
  recorderFactory?(stream: MediaStream): MediaRecorder;
}

export interface CaptureOptions {
  role: CameraRole;
  generation: number;
  target: MediaTarget;
  deps: CaptureDependencies;
  onStatus?(status: CaptureStatus): void;
}

export type CaptureState = 'idle' | 'recording' | 'uploading' | 'stopped' | 'failed';

export interface CaptureStatus {
  state: CaptureState;
  bufferedBytes: number;
  pending: number;
  lastIndex: number;
  gap: boolean;
}

const MIME_CANDIDATES = [
  'video/webm;codecs=vp9',
  'video/webm;codecs=vp8',
  'video/webm',
  'video/mp4;codecs=avc1',
  'video/mp4',
];

export function pickMimeType(): string | undefined {
  if (typeof MediaRecorder === 'undefined') return 'video/webm';
  // Safari records mp4 and rejects a webm mimeType outright, so the fallback is
  // "no option at all" rather than a guess that throws on construction.
  return MIME_CANDIDATES.find((type) => MediaRecorder.isTypeSupported(type));
}

export class MediaCapture {
  private recorder: MediaRecorder | null = null;
  private queue: PendingSegment[] = [];
  private blobs = new Map<number, Blob>();
  private nextIndex = 0;
  private lastChunkAt = 0;
  private drainPromise: Promise<void> | null = null;
  private stopped = false;
  private recorderStopped: Promise<void> | null = null;
  private gap = false;
  private state: CaptureState = 'idle';

  constructor(private readonly options: CaptureOptions) {}

  get status(): CaptureStatus {
    return {
      state: this.state,
      bufferedBytes: this.queue.reduce((total, item) => total + item.bytes, 0),
      pending: this.queue.length,
      lastIndex: this.nextIndex - 1,
      gap: this.gap,
    };
  }

  start(stream: MediaStream): void {
    const factory =
      this.options.deps.recorderFactory ??
      ((media) => {
        const mimeType = pickMimeType();
        return mimeType
          ? new MediaRecorder(media, { mimeType })
          : new MediaRecorder(media);
      });
    const recorder = factory(stream);
    this.recorder = recorder;
    this.recorderStopped = null;
    this.stopped = false;
    this.lastChunkAt = this.options.deps.now();
    recorder.ondataavailable = (event: BlobEvent) => {
      if (event.data && event.data.size > 0) this.enqueue(event.data);
    };
    recorder.onerror = () => this.setState('failed');
    recorder.start(SEGMENT_TARGET_MS);
    this.setState('recording');
  }

  private setState(state: CaptureState): void {
    this.state = state;
    this.options.onStatus?.(this.status);
  }

  private enqueue(blob: Blob): void {
    const endedAt = this.options.deps.now();
    const startedAt = this.lastChunkAt || endedAt;
    const delta = Math.max(1, endedAt - startedAt);
    if (this.nextIndex > 0 && delta > SEGMENT_TARGET_MS + CAPTURE_TOLERANCE_MS) {
      this.gap = true;
      this.options.deps.reportGap?.(startedAt, endedAt);
    }
    const segment: PendingSegment = {
      index: this.nextIndex++,
      bytes: blob.size,
      startedAt,
      durationMs: delta,
    };
    this.lastChunkAt = endedAt;
    this.blobs.set(segment.index, blob);
    this.queue.push(segment);

    const buffered = this.queue.reduce((total, item) => total + item.bytes, 0);
    const dropped = dropOldest(this.queue, buffered);
    if (dropped.dropped) {
      this.queue = dropped.queue;
      this.blobs.delete(dropped.dropped.index);
      this.gap = true;
      this.options.deps.reportGap?.(
        dropped.dropped.startedAt,
        dropped.dropped.startedAt + dropped.dropped.durationMs,
      );
    }
    void this.drain();
  }

  private async drain(): Promise<void> {
    if (this.drainPromise) return this.drainPromise;
    this.drainPromise = this.runDrain().finally(() => {
      this.drainPromise = null;
    });
    return this.drainPromise;
  }

  private async runDrain(): Promise<void> {
    this.setState('uploading');
    try {
      while (this.queue.length > 0) {
        const segment = this.queue[0];
        const blob = this.blobs.get(segment.index);
        if (!blob) {
          this.queue.shift();
          continue;
        }
        const uploaded = await this.uploadOne(segment, blob).catch(() => false);
        this.queue = this.queue.filter((item) => item.index !== segment.index);
        if (this.blobs.delete(segment.index) && !uploaded) {
          this.gap = true;
          this.options.deps.reportGap?.(segment.startedAt, segment.startedAt + segment.durationMs);
        }
        this.options.onStatus?.(this.status);
      }
    } finally {
      if (!this.stopped) this.setState(this.recorder ? 'recording' : 'idle');
    }
  }

  private async uploadOne(segment: PendingSegment, blob: Blob): Promise<boolean> {
    const { deps, role, generation, target } = this.options;
    const checksum = await deps.sha256(blob);
    for (let attempt = 1; attempt <= MAX_UPLOAD_ATTEMPTS; attempt += 1) {
      try {
        const presigned = await deps.presign([segment.index]);
        const item = presigned.segments.find((entry) => entry.index === segment.index);
        if (!item) return false;
        await deps.upload(item.url, blob);
        const result = await deps.confirm({
          role,
          generation,
          index: segment.index,
          size: blob.size,
          sha256: checksum,
          capture_started_at: new Date(segment.startedAt).toISOString(),
          duration_ms: segment.durationMs,
          ...target,
        });
        return result.accepted;
      } catch (error) {
        const status = error instanceof Error && 'status' in error ? Number((error as { status: unknown }).status) : -1;
        if (!shouldRetry(status, attempt)) return false;
        await deps.sleep(backoffMs(attempt));
      }
    }
    return false;
  }

  stopRecording(): Promise<void> {
    this.stopped = true;
    if (this.recorderStopped) return this.recorderStopped;
    const recorder = this.recorder;
    if (!recorder || recorder.state === 'inactive') return Promise.resolve();

    this.recorderStopped = new Promise<void>((resolve, reject) => {
      const timer = setTimeout(resolve, 1500);
      recorder.addEventListener('stop', () => {
        clearTimeout(timer);
        resolve();
      }, { once: true });
      try {
        recorder.stop();
      } catch (error) {
        clearTimeout(timer);
        reject(error);
      }
    });
    return this.recorderStopped;
  }

  async stop(): Promise<void> {
    await this.stopRecording();
    await this.drain();
    this.setState('stopped');
  }

  /** Human-facing label used by the status strip and by diagnostics. */
  describe(): string {
    const status = this.status;
    return `${status.state}:${formatIndex(Math.max(0, status.lastIndex))}:${status.pending}`;
  }

  /** True when the buffer grew past its limit at any point. */
  hasGap(): boolean {
    return this.gap;
  }

  static bufferIsFull(bytes: number): boolean {
    return bufferOverflow(bytes);
  }
}
