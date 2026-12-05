import { isCourseLanguage, type CourseLanguage } from '@/features/course-authoring/courseLanguages';
import { browserWorkspaceKey, readWorkspaceValue } from '@/lib/browserWorkspaceStorage';

export const MAX_SELECTED_DOCUMENTS = 5;
export const preparationHref = '/ai/generate?new=1';
export const courseFormats = ['automatic', 'brief', 'standard', 'detailed'] as const;

export type CoursePreparation = {
  documentIds: string[];
  reviewRevisions: Record<string, number>;
  targetAudience: string;
  courseIntent: string;
  numModules: number;
  courseFormat: typeof courseFormats[number];
  manualModules: boolean;
  language: CourseLanguage;
  languages: CourseLanguage[];
  sourceStrategy: 'single_topic' | 'intentional_combination';
  combinationGoal: string;
};

export const defaultPreparation: CoursePreparation = {
  documentIds: [], reviewRevisions: {}, targetAudience: '', courseIntent: '', numModules: 3,
  courseFormat: 'automatic', manualModules: false, language: 'ru', languages: ['ru', 'kk'],
  sourceStrategy: 'single_topic', combinationGoal: '',
};

export function preparationKey(
  actor: Parameters<typeof browserWorkspaceKey>[1], context = '',
): string | null {
  return browserWorkspaceKey('course-preparation', actor, context);
}

export function readPreparation(key: string | null): CoursePreparation | null {
  const saved = readWorkspaceValue(key) as Partial<CoursePreparation> | null;
  if (!saved || !Array.isArray(saved.documentIds) || !saved.documentIds.every(id => typeof id === 'string')) return null;
  if (!Array.isArray(saved.languages) || !saved.languages.length || !saved.languages.every(isCourseLanguage)
    || !isCourseLanguage(saved.language) || !saved.languages.includes(saved.language)
    || !saved.courseFormat || !courseFormats.includes(saved.courseFormat)
    || typeof saved.targetAudience !== 'string' || typeof saved.courseIntent !== 'string'
    || typeof saved.combinationGoal !== 'string' || typeof saved.manualModules !== 'boolean'
    || typeof saved.numModules !== 'number' || !Number.isInteger(saved.numModules)
    || (saved.sourceStrategy !== 'single_topic' && saved.sourceStrategy !== 'intentional_combination')) return null;
  const documentIds = [...new Set(saved.documentIds)].slice(0, MAX_SELECTED_DOCUMENTS);
  return {
    ...defaultPreparation,
    ...saved,
    documentIds,
    reviewRevisions: Object.fromEntries(documentIds.flatMap(id => {
      const revision = saved.reviewRevisions?.[id];
      return typeof revision === 'number' && Number.isSafeInteger(revision) ? [[id, revision]] : [];
    })),
  };
}

export function hasPreparation(value: CoursePreparation): boolean {
  return value.documentIds.length > 0 || Boolean(value.courseIntent.trim() || value.targetAudience.trim()
    || value.combinationGoal.trim()) || value.courseFormat !== defaultPreparation.courseFormat
    || value.manualModules || value.sourceStrategy !== defaultPreparation.sourceStrategy
    || value.language !== defaultPreparation.language || value.languages.join() !== defaultPreparation.languages.join();
}

export const preparationCopy = {
  ru: {
    continue: 'Продолжить подготовку',
    restored: 'Подготовка восстановлена',
    reset: 'Очистить подготовку',
    changed: 'После сохранения подготовки редакция одного или нескольких источников изменилась. Ниже показан актуальный статус согласования.',
    keepAvailable: 'Продолжить с доступными документами',
  },
  kk: {
    continue: 'Дайындықты жалғастыру',
    restored: 'Дайындық қалпына келтірілді',
    reset: 'Дайындықты тазарту',
    changed: 'Дайындық сақталғаннан бері бір немесе бірнеше дереккөздің редакциясы өзгерді. Төменде келісудің өзекті күйі көрсетілген.',
    keepAvailable: 'Қолжетімді құжаттармен жалғастыру',
  },
  en: {
    continue: 'Continue preparing the course',
    restored: 'Course preparation restored',
    reset: 'Clear preparation',
    changed: 'One or more source revisions changed since preparation was saved. See the current review status below.',
    keepAvailable: 'Continue with available documents',
  },
};
