export type CourseJourney = { generationJob?: string | null; programGenerationJob?: string | null };

export function courseJourneyQuery(origin: CourseJourney): URLSearchParams {
  const params = new URLSearchParams();
  if (origin.programGenerationJob) params.set('programGenerationJob', origin.programGenerationJob);
  else if (origin.generationJob) params.set('generationJob', origin.generationJob);
  return params;
}

export function courseEditorHref(courseId: string, origin: CourseJourney = {}, section = ''): string {
  const query = courseJourneyQuery(origin).toString();
  return '/courses/' + encodeURIComponent(courseId) + '/edit' + (query ? '?' + query : '') + section;
}

export function courseAssignmentsHref(courseId: string, generationJob?: string | null): string {
  const params = new URLSearchParams({ courseId });
  if (generationJob) params.set('generationJob', generationJob);
  return '/assignments?' + params;
}

export function generationJobHref(jobId: string): string {
  return '/ai/generate?' + new URLSearchParams({ job_id: jobId });
}

export const journeyCopy = {
  ru: { course: 'К курсу', job: 'К заданию генерации' },
  kk: { course: 'Курсқа өту', job: 'Жасау тапсырмасына өту' },
  en: { course: 'Back to course', job: 'Back to generation job' },
};
