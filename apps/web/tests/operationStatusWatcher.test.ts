import { afterEach, describe, expect, it, vi } from 'vitest';
import type { AIGenerationJob } from '@/lib/aiGenerationJobs';
import { watchOperationStatus } from '@/features/ai-generation/operationStatusWatcher';

const { get, readStream } = vi.hoisted(() => ({ get: vi.fn(), readStream: vi.fn() }));
vi.mock('@/lib/api', () => ({ api: { get } }));
vi.mock('@/features/ai-generation/jobStatusStream', () => ({ readJobStatusStream: readStream }));

const active = { id: 'task-one', status: 'running', status_stream_available: true };
const done = { ...active, status: 'completed' };

afterEach(() => {
  vi.resetAllMocks();
  vi.useRealTimers();
});

describe('operation job tracking', () => {
  it('switches from an interrupted negotiated stream to the same job', async () => {
    get.mockResolvedValueOnce({ data: active }).mockResolvedValueOnce({ data: done });
    readStream.mockImplementationOnce(async (_jobId, _signal, onStatus) => {
      expect(onStatus({ ...active, progress: 80 })).toBe(true);
      throw new Error('connection dropped');
    });
    const signal = new AbortController().signal;
    const statuses: string[] = [];
    await watchOperationStatus({
      jobId: active.id, pollMs: 3000,
      onStatus: (job: AIGenerationJob) => statuses.push(job.status),
      onUnavailable: vi.fn(),
    }, signal);
    expect(statuses).toEqual(['running', 'running', 'completed']);
    expect(readStream).toHaveBeenCalledTimes(1);
    expect(get.mock.calls).toEqual(Array(2).fill(['/v1/ai/jobs/task-one', { signal }]));
  });

  it('uses polling alone on flag off and cancels sleeping requests on scope exit', async () => {
    vi.useFakeTimers();
    get.mockResolvedValue({ data: { ...active, status_stream_available: false } });
    const controller = new AbortController();
    const watch = watchOperationStatus({
      jobId: active.id, pollMs: 3000, onStatus: vi.fn(), onUnavailable: vi.fn(),
    }, controller.signal);
    await vi.advanceTimersByTimeAsync(3000);
    expect(get).toHaveBeenCalledTimes(2);
    controller.abort();
    await watch;
    await vi.advanceTimersByTimeAsync(3000);
    expect(get).toHaveBeenCalledTimes(2);
    expect(readStream).not.toHaveBeenCalled();
  });

  it('stops on an operation that needs reconciliation', async () => {
    get.mockResolvedValueOnce({ data: { ...active, status: 'reconciliation_required' } });
    const onStatus = vi.fn();
    await watchOperationStatus({
      jobId: active.id, pollMs: 3000, onStatus, onUnavailable: vi.fn(),
    }, new AbortController().signal);
    expect(onStatus).toHaveBeenCalledWith(expect.objectContaining({ status: 'reconciliation_required' }));
    expect(get).toHaveBeenCalledTimes(1);
    expect(readStream).not.toHaveBeenCalled();
  });
});
