import { api } from '@/lib/api';
import type { AIGenerationJob } from '@/lib/aiGenerationJobs';

export async function readJobStatusStream(
  jobId: string,
  signal: AbortSignal,
  onStatus: (job: AIGenerationJob) => boolean,
): Promise<void> {
  const connection = new AbortController();
  const abort = () => connection.abort();
  signal.addEventListener('abort', abort, { once: true });
  if (signal.aborted) abort();
  let timer = window.setTimeout(abort, 6000);
  let reader: ReadableStreamDefaultReader<Uint8Array> | undefined;
  try {
    const response = await api.get<ReadableStream<Uint8Array>>(
      `/v1/ai/jobs/${encodeURIComponent(jobId)}/events`,
      { adapter: 'fetch', responseType: 'stream', signal: connection.signal },
    );
    if (!String(response.headers['content-type']).startsWith('text/event-stream')) {
      throw new Error('job_status_stream_unavailable');
    }
    reader = response.data.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    while (!connection.signal.aborted) {
      const { value, done } = await reader.read();
      if (done) return;
      window.clearTimeout(timer);
      timer = window.setTimeout(abort, 18000);
      buffer += decoder.decode(value, { stream: true });
      const frames = buffer.split('\n\n');
      buffer = frames.pop() ?? '';
      if (buffer.length > 65536) throw new Error('job_status_frame_too_large');
      for (const frame of frames) {
        if (!frame.startsWith('data: ')) continue;
        if (frame.length > 65536) throw new Error('job_status_frame_too_large');
        const job = JSON.parse(frame.slice(6)) as AIGenerationJob;
        if (job.id !== jobId || typeof job.status !== 'string') throw new Error('job_status_identity_mismatch');
        if (connection.signal.aborted || !onStatus(job)) return;
      }
    }
  } finally {
    window.clearTimeout(timer);
    signal.removeEventListener('abort', abort);
    abort();
    if (reader) {
      await reader.cancel().catch(() => {});
      reader.releaseLock();
    }
  }
}
