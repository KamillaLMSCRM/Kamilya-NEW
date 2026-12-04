import { readStatusEventStream } from '@/lib/statusEventStream';
import type { AIGenerationJob } from '@/lib/aiGenerationJobs';

export function readJobStatusStream(
  jobId: string,
  signal: AbortSignal,
  onStatus: (job: AIGenerationJob) => boolean,
): Promise<void> {
  return readStatusEventStream('/v1/ai/jobs/' + encodeURIComponent(jobId) + '/events', signal, (payload) => {
    const job = payload as AIGenerationJob | null;
    if (job?.id !== jobId || typeof job.status !== 'string') throw new Error('job_status_identity_mismatch');
    return job;
  }, onStatus);
}
