import { useEffect, useRef } from 'react';
import { api } from '@/lib/api';
import type { AIGenerationJob } from '@/lib/aiGenerationJobs';
import { readJobStatusStream } from './jobStatusStream';

export function isOperationActive(job: AIGenerationJob): boolean {
  return job.status === 'pending' || job.status === 'running';
}

function waitForPoll(delay: number, signal: AbortSignal): Promise<void> {
  return new Promise((resolve) => {
    if (signal.aborted) {
      resolve();
      return;
    }
    const finish = () => {
      window.clearTimeout(timer);
      signal.removeEventListener('abort', finish);
      resolve();
    };
    const timer = window.setTimeout(finish, delay);
    signal.addEventListener('abort', finish, { once: true });
  });
}

interface OperationWatchOptions {
  jobId: string;
  preferStream?: boolean;
  pollMs: number;
  onStatus: (job: AIGenerationJob) => void;
  onUnavailable: () => void;
}

export async function watchOperationStatus(
  { jobId, preferStream, pollMs, onStatus, onUnavailable }: OperationWatchOptions,
  signal: AbortSignal,
): Promise<void> {
  const observe = (job: AIGenerationJob) => {
    if (signal.aborted) return false;
    onStatus(job);
    return isOperationActive(job);
  };
  const path = '/v1/ai/jobs/' + encodeURIComponent(jobId);
  let negotiate = preferStream === undefined;
  let openStream = preferStream === true;
  while (!signal.aborted) {
    if (openStream) {
      let completed = false;
      try {
        await readJobStatusStream(jobId, signal, (job) => {
          completed = !observe(job);
          return !completed;
        });
      } catch {
        // An unavailable or interrupted stream falls back to the same job.
      }
      if (completed || signal.aborted) return;
      openStream = false;
    }
    let delay = pollMs;
    try {
      const { data } = await api.get<AIGenerationJob>(path, { signal });
      if (!observe(data)) return;
      if (negotiate && data.status_stream_available) {
        negotiate = false;
        openStream = true;
        continue;
      }
      negotiate = false;
    } catch (error) {
      if (signal.aborted) return;
      const response = (error as { response?: { status?: number; headers?: Record<string, string> } }).response;
      if (response?.status === 401 || response?.status === 403 || response?.status === 404) {
        onUnavailable();
        return;
      }
      if (response?.status === 429) {
        const seconds = Number(response.headers?.['retry-after']);
        delay = Number.isFinite(seconds) && seconds > 0 ? Math.max(pollMs, seconds * 1000) : 15000;
      }
    }
    await waitForPoll(delay, signal);
  }
}

export function OperationStatusWatcher({
  jobId, preferStream, pollMs, onStatus, onUnavailable,
}: OperationWatchOptions) {
  const handlers = useRef({ onStatus, onUnavailable });
  handlers.current = { onStatus, onUnavailable };
  useEffect(() => {
    const controller = new AbortController();
    void watchOperationStatus({
      jobId, preferStream, pollMs,
      onStatus: (job) => handlers.current.onStatus(job),
      onUnavailable: () => handlers.current.onUnavailable(),
    }, controller.signal);
    return () => controller.abort();
  }, [jobId, preferStream, pollMs]);
  return null;
}

// Leave space for ordinary requests and other status panels on HTTP/1.1 ingress.
export const DOCUMENT_INDEX_STREAM_LIMIT = 2;
