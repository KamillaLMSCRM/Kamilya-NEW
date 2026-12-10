import Link from 'next/link';
import { labels } from '@/app/ai/jobs/copy';
import { jobMaterialsHref } from '@/features/ai-generation/jobMaterials';
import { WorkspacePanel } from '@/features/workspace-design';
import { useT } from '@/i18n/useT';
import type { AIGenerationJob } from '@/lib/aiGenerationJobs';

const copyByLanguage = {
  ru: {
    saved: 'Сохранённый этап', lastKnown: 'Последний известный этап',
    stages: { plan: 'Ответ по структуре курса', lesson: 'Ответ этапа подготовки уроков', review: 'Ответ этапа проверки', repair: 'Ответ этапа исправления' },
    resume: 'Продолжить с сохранённого места', replay: 'Продолжить с сохранённого ответа',
    check: 'Проверить статус',
    jobNumber: 'Задание',
    checkReason: 'Генерация приостановлена до сверки результата. Если статус сохраняется, передайте номер задания в поддержку.',
    replayReason: 'Доступен сохранённый ответ. Его можно использовать для продолжения задания.',
    resumeCheckReason: 'Система уточняет, принят ли запрос на продолжение.',
    interruptedReason: 'Создание курса приостановилось.',
  },
  kk: {
    saved: 'Сақталған кезең', lastKnown: 'Соңғы белгілі кезең',
    stages: { plan: 'Курс құрылымы бойынша жауап', lesson: 'Сабақ дайындау кезеңінің жауабы', review: 'Тексеру кезеңінің жауабы', repair: 'Түзету кезеңінің жауабы' },
    resume: 'Сақталған жерден жалғастыру', replay: 'Сақталған жауаптан жалғастыру',
    check: 'Күйін тексеру',
    jobNumber: 'Тапсырма',
    checkReason: 'Нәтиже тексерілгенше генерация тоқтатылды. Күйі өзгермесе, тапсырма нөмірін қолдау қызметіне жіберіңіз.',
    replayReason: 'Тапсырманы жалғастыру үшін сақталған жауапты пайдалануға болады.',
    resumeCheckReason: 'Жүйе жалғастыру сұрауының қабылданғанын тексеріп жатыр.',
    interruptedReason: 'Курсты жасау уақытша тоқтады.',
  },
  en: {
    saved: 'Saved stage', lastKnown: 'Last known stage',
    stages: { plan: 'Course outline response', lesson: 'Lesson preparation response', review: 'Review response', repair: 'Correction response' },
    resume: 'Continue from the saved stage', replay: 'Continue from saved response',
    check: 'Check status',
    jobNumber: 'Job',
    checkReason: 'Generation is paused while the result is verified. If this status persists, share the job ID with support.',
    replayReason: 'A saved response is available. You can use it to continue this job.',
    resumeCheckReason: 'The system is checking whether the resume request was accepted.',
    interruptedReason: 'Course generation paused.',
  },
} as const;

const primary = 'inline-flex min-h-10 items-center rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90';
const secondary = 'inline-flex min-h-10 items-center rounded-lg border border-border px-3 py-2 text-sm font-medium hover:bg-muted';

interface Props {
  job: AIGenerationJob;
  stageLabel?: string;
  draftId: string | null;
  checkingResume: boolean;
  onCheck: () => void;
  onResume: () => void;
  onOpenDraft: (id: string) => void;
  onNewCourse: () => void;
  onCancel: () => void;
}

export function GenerationRecoveryPanel({
  job, stageLabel, draftId, checkingResume, onCheck, onResume, onOpenDraft, onNewCourse, onCancel,
}: Props) {
  const { lang, t } = useT();
  const copy = copyByLanguage[lang] ?? copyByLanguage.ru;
  const history = labels[lang] ?? labels.ru;
  const unknown = checkingResume || job.status === 'reconciliation_required';
  const sourceHold = !unknown && job.errors?.includes('source_reference_review_required');
  const materials = !unknown && (job.assessment_draft_unavailable || sourceHold);
  const draft = !unknown && !materials ? draftId : null;
  const canReplay = unknown && !checkingResume && job.retained_response_replay_available === true;
  const canResume = !unknown && !materials && !draft && job.resume_available !== false;
  const savedStage = job.saved_generation_stage ? copy.stages[job.saved_generation_stage] : undefined;
  const pendingOutcome = job.errors?.includes('source_first_commit_pending_or_unknown');
  const explanation = checkingResume ? copy.resumeCheckReason
    : canReplay ? copy.replayReason
    : unknown ? (pendingOutcome ? copy.checkReason : job.message || copy.checkReason)
    : draft ? history.reasons.assessment_draft_review
    : job.assessment_draft_unavailable ? history.reasons.assessment_draft_unavailable
    : sourceHold ? history.reasons.source_reference_review_required
    : job.message || copy.interruptedReason;
  const title = unknown ? history.status.reconciliation_required
    : draft ? t('ai.assessmentNeedsReview') : history.status.interrupted;

  return <WorkspacePanel title={title}
    role={unknown ? 'alert' : 'status'} bodyClassName="space-y-3">
    <p className="text-sm">{explanation}</p>
    {unknown && pendingOutcome && <Link className="text-sm text-primary underline underline-offset-4"
      href={`/ai/generate?job_id=${encodeURIComponent(job.id)}`}>{copy.jobNumber} {job.id.slice(0, 8)}</Link>}
    {(savedStage || stageLabel) && <p className="text-sm text-muted-foreground">
      {savedStage ? copy.saved : copy.lastKnown} · {savedStage || stageLabel}
    </p>}
    <div className="flex flex-wrap gap-2">
      {draft ? <button type="button" className={primary} onClick={() => onOpenDraft(draft)}>{t('ai.openSavedDraft')}</button>
        : materials ? <Link className={primary} href={jobMaterialsHref(job.id)}>{history.actions.materials}</Link>
        : canReplay || canResume ? <button type="button" className={primary} onClick={onResume}>{canReplay ? copy.replay : savedStage ? copy.resume : t('asyncOperation.continue')}</button>
        : <button type="button" className={primary} onClick={onCheck}>{copy.check}</button>}
      {canReplay && <button type="button" className={secondary} onClick={onCheck}>{copy.check}</button>}
      {draft && <button type="button" className={secondary} onClick={onNewCourse}>{t('ai.newCourse')}</button>}
      {!unknown && !materials && !draft && !job.abandon_available && (
        <button type="button" className={secondary} onClick={onCancel}>{t('asyncOperation.cancel')}</button>
      )}
    </div>
  </WorkspacePanel>;
}
