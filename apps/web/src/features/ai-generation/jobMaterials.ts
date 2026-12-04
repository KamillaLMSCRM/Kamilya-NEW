import { api } from '@/lib/api';
import type { SourceReviewStatus } from '@/features/source-editorial-review/contract';

export interface JobMaterial {
  document_id: string | null;
  title: string | null;
  index_status: string | null;
  review_status: SourceReviewStatus | null;
}

export interface JobMaterials {
  items: JobMaterial[];
  review_required: boolean;
  needs_new_approval: boolean;
}

export const jobMaterialsHref = (jobId: string) => '/ai/jobs/' + encodeURIComponent(jobId) + '/materials';

export async function loadJobMaterials(jobId: string, signal: AbortSignal): Promise<JobMaterials> {
  const { data } = await api.get<JobMaterials>('/v1' + jobMaterialsHref(jobId), { signal });
  return data;
}
