import { afterEach, describe, expect, it, vi } from 'vitest';
import { readJobStatusStream } from '@/features/ai-generation/jobStatusStream';

const { get } = vi.hoisted(() => ({ get: vi.fn() }));
vi.mock('@/lib/api', () => ({ api: { get } }));

function response(...chunks: string[]) {
  const body = new ReadableStream<Uint8Array>({
    start(controller) {
      for (const chunk of chunks) controller.enqueue(new TextEncoder().encode(chunk));
      controller.close();
    },
  });
  get.mockResolvedValue({ headers: { 'content-type': 'text/event-stream' }, data: body });
}

afterEach(() => get.mockReset());

describe('generation job status stream', () => {
  it('combines HTTP chunks, ignores heartbeats and stops at the final state', async () => {
    response(': heartbeat\n\nda', 'ta: {"id":"job","status":"pending","queue_position":2}\n\n',
      'data: {"id":"job","status":"completed","course_id":"result"}\n\n',
      'data: {"id":"job","status":"running"}\n\n');
    const received: string[] = [];
    await readJobStatusStream('job', new AbortController().signal, (job) => {
      received.push(job.status);
      return job.status !== 'completed';
    });
    expect(get).toHaveBeenCalledWith('/v1/ai/jobs/job/events', expect.objectContaining({
      adapter: 'fetch', responseType: 'stream',
    }));
    expect(received).toEqual(['pending', 'completed']);
  });

  it('rejects an update for a different job before changing the screen', async () => {
    response('data: {"id":"another","status":"completed"}\n\n');
    const onStatus = vi.fn();
    await expect(readJobStatusStream('job', new AbortController().signal, onStatus))
      .rejects.toThrow('job_status_identity_mismatch');
    expect(onStatus).not.toHaveBeenCalled();
  });
});
