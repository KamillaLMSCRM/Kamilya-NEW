import { describe, expect, it, vi } from 'vitest';

import { MediaCapture, type CaptureDependencies } from '@/features/proctoring/capture/MediaCapture';
import {
  MAX_BUFFER_BYTES,
  MAX_SEGMENT_BYTES,
  MAX_UPLOAD_ATTEMPTS,
  backoffMs,
  bufferOverflow,
  dropOldest,
  gapDurationMs,
  isGap,
  isRetrySafe,
  isSegmentTooLarge,
  shouldRetry,
} from '@/features/proctoring/capture/segmentPolicy';

describe('capture policy', () => {
  it('rejects a segment above the object limit', () => {
    expect(isSegmentTooLarge(MAX_SEGMENT_BYTES)).toBe(false);
    expect(isSegmentTooLarge(MAX_SEGMENT_BYTES + 1)).toBe(true);
  });

  it('treats the buffer limit as a boundary, not a target', () => {
    expect(bufferOverflow(MAX_BUFFER_BYTES)).toBe(false);
    expect(bufferOverflow(MAX_BUFFER_BYTES + 1)).toBe(true);
  });

  it('grows backoff and stops at the cap', () => {
    expect(backoffMs(1)).toBe(500);
    expect(backoffMs(2)).toBe(1000);
    expect(backoffMs(10)).toBe(8000);
  });

  it('retries transport and server errors but not a broken request', () => {
    expect(shouldRetry(-1, 1)).toBe(true);
    expect(shouldRetry(503, 1)).toBe(true);
    expect(shouldRetry(429, 1)).toBe(true);
    expect(shouldRetry(409, 1)).toBe(false);
    expect(shouldRetry(503, MAX_UPLOAD_ATTEMPTS)).toBe(false);
  });

  it('detects a gap only beyond the tolerance', () => {
    expect(isGap(1_000, 2_500)).toBe(false);
    expect(isGap(1_000, 5_000)).toBe(true);
    expect(gapDurationMs(1_000, 5_000)).toBe(4_000);
  });

  it('drops the oldest segment when the buffer overflows', () => {
    const queue = [
      { index: 0, bytes: MAX_BUFFER_BYTES, startedAt: 0, durationMs: 8000 },
      { index: 1, bytes: 1024, startedAt: 8000, durationMs: 8000 },
    ];
    const result = dropOldest(queue, MAX_BUFFER_BYTES + 1024);
    expect(result.dropped?.index).toBe(0);
    expect(result.queue).toHaveLength(1);
  });

  it('keeps the queue intact while it fits', () => {
    const queue = [{ index: 0, bytes: 1024, startedAt: 0, durationMs: 8000 }];
    expect(dropOldest(queue, 2048)).toEqual({ queue, dropped: null });
  });

  it('treats a repeated checksum as the same segment', () => {
    expect(isRetrySafe('abc', 'abc')).toBe(true);
    expect(isRetrySafe('abc', 'def')).toBe(false);
  });
});

interface FakeRecorder {
  state: 'recording' | 'inactive';
  ondataavailable: ((event: { data: Blob }) => void) | null;
  onerror: (() => void) | null;
  start: (timeslice?: number) => void;
  stop: () => void;
  addEventListener: (type: string, listener: () => void) => void;
}

function fakeRecorder(finalChunk?: Blob): FakeRecorder {
  let stopListener: (() => void) | undefined;
  return {
    state: 'inactive', ondataavailable: null, onerror: null,
    start() { this.state = 'recording'; },
    stop() {
      this.state = 'inactive';
      queueMicrotask(() => {
        if (finalChunk) this.ondataavailable?.({ data: finalChunk });
        stopListener?.();
      });
    },
    addEventListener(_type, listener) { stopListener = listener; },
  };
}

function fakeStream(): MediaStream {
  return {} as MediaStream;
}

function buildDeps(overrides: Partial<CaptureDependencies> = {}): CaptureDependencies {
  return {
    presign: vi.fn(async (indexes: number[]) => ({
      expires_in: 900,
      segments: indexes.map((index) => ({ index, key: `k/${index}`, url: `https://s/${index}` })),
    })),
    upload: vi.fn(async () => undefined),
    confirm: vi.fn(async () => ({ accepted: true, code: null, gap: false })),
    now: () => 0,
    sleep: vi.fn(async () => undefined),
    sha256: vi.fn(async () => 'a'.repeat(64)),
    ...overrides,
  };
}

describe('MediaCapture', () => {
  it('uploads and confirms a recorded chunk, then clears the queue', async () => {
    const deps = buildDeps();
    const recorder = fakeRecorder();
    const capture = new MediaCapture({
      role: 'front',
      generation: 1,
      target: { session_id: 's1' },
      deps: { ...deps, recorderFactory: () => recorder as unknown as MediaRecorder },
    });

    capture.start(fakeStream());
    recorder.ondataavailable?.({ data: new Blob(['segment']) });
    await capture.stop();

    expect(deps.presign).toHaveBeenCalled();
    expect(deps.upload).toHaveBeenCalledTimes(1);
    expect(deps.confirm).toHaveBeenCalledTimes(1);
    expect(capture.status.pending).toBe(0);
  });

  it('stops the recorder before a pending upload completes and preserves the index on resume', async () => {
    let releaseUpload!: () => void;
    const blocked = new Promise<void>((resolve) => { releaseUpload = resolve; });
    const deps = buildDeps({ upload: vi.fn().mockReturnValueOnce(blocked).mockResolvedValue(undefined) });
    const first = fakeRecorder(new Blob(['first']));
    const second = fakeRecorder(new Blob(['second']));
    const recorderFactory = vi.fn()
      .mockReturnValueOnce(first as unknown as MediaRecorder)
      .mockReturnValueOnce(second as unknown as MediaRecorder);
    const capture = new MediaCapture({ role: 'side', generation: 1, target: {}, deps: { ...deps, recorderFactory } });

    capture.start(fakeStream());
    await capture.stopRecording();
    expect(first.state).toBe('inactive');
    expect(capture.status.pending).toBe(1);
    capture.start(fakeStream());
    const ended = capture.stop();
    releaseUpload();
    await ended;
    expect(deps.presign).toHaveBeenNthCalledWith(1, [0]);
    expect(deps.presign).toHaveBeenNthCalledWith(2, [1]);
    expect(capture.status.pending).toBe(0);
  });

  it('retries a failed upload before giving up', async () => {
    const upload = vi
      .fn<(url: string, blob: Blob) => Promise<void>>()
      .mockRejectedValueOnce(Object.assign(new Error('offline'), { status: 503 }))
      .mockResolvedValue(undefined);
    const deps = buildDeps({ upload });
    const recorder = fakeRecorder();
    const capture = new MediaCapture({
      role: 'front',
      generation: 1,
      target: { session_id: 's1' },
      deps: { ...deps, recorderFactory: () => recorder as unknown as MediaRecorder },
    });

    capture.start(fakeStream());
    recorder.ondataavailable?.({ data: new Blob(['segment']) });
    await capture.stop();

    expect(upload).toHaveBeenCalledTimes(2);
    expect(deps.sleep).toHaveBeenCalled();
    expect(deps.confirm).toHaveBeenCalledTimes(1);
  });

  it('moves past a rejected chunk and waits for the final recorder event', async () => {
    const confirm = vi.fn<CaptureDependencies['confirm']>()
      .mockResolvedValueOnce({ accepted: false, code: 'segment_checksum_mismatch', gap: false })
      .mockResolvedValueOnce({ accepted: true, code: null, gap: false });
    const recorder = fakeRecorder(new Blob(['last segment']));
    const deps = buildDeps({ confirm, recorderFactory: () => recorder as unknown as MediaRecorder });
    const capture = new MediaCapture({ role: 'front', generation: 2, target: { session_id: 's1' }, deps });
    capture.start(fakeStream());
    recorder.ondataavailable?.({ data: new Blob(['first segment']) });

    await capture.stop();

    expect(confirm.mock.calls.map(([payload]) => payload.index)).toEqual([0, 1]);
    expect(capture.status).toMatchObject({ state: 'stopped', pending: 0, gap: true });
  });
});
