'use client';

import { useEffect, useRef, useState } from 'react';
import { Button } from '@/components/ui';
import { toast } from '@/components/ui/Toast';
import { useLanguageStore } from '@/store/languageStore';
import { useAuthStore } from '@/store/authStore';
import { practiceObservationsApi, type ChecklistItem, type ChecklistResult, type Observation, type ObserverOption } from './api';

const labels = {
  ru: {
    title: 'Практическое наблюдение', learner: 'Сотрудник', observer: 'Наблюдатель', checklist: 'Критерий',
    add: 'Добавить критерий', remove: 'Удалить критерий', use: 'Взять шаги из курса', create: 'Назначить наблюдение',
    assigned: 'Назначенные наблюдения', submit: 'Отправить результат', met: 'Выполнено', repeat: 'Требуется повтор',
    note: 'Комментарий', pending: 'Ожидает наблюдателя', empty: 'Наблюдений по этому назначению пока нет.',
    load: 'Не удалось загрузить наблюдения.', createError: 'Не удалось назначить наблюдение.',
    submitError: 'Не удалось сохранить результат. Проверьте статус наблюдения.',
    done: 'Результат сохранён.', created: 'Наблюдение назначено.', retry: 'Повторить загрузку',
  },
  kk: {
    title: 'Практикалық бақылау', learner: 'Қызметкер', observer: 'Бақылаушы', checklist: 'Өлшем',
    add: 'Өлшем қосу', remove: 'Өлшемді жою', use: 'Курс қадамдарын алу', create: 'Бақылауды тағайындау',
    assigned: 'Тағайындалған бақылаулар', submit: 'Нәтижені жіберу', met: 'Орындалды', repeat: 'Қайталау қажет',
    note: 'Түсініктеме', pending: 'Бақылаушыны күтуде', empty: 'Бұл тағайындау бойынша бақылаулар әлі жоқ.',
    load: 'Бақылаулар жүктелмеді.', createError: 'Бақылау тағайындалмады.',
    submitError: 'Нәтиже сақталмады. Бақылау күйін тексеріңіз.',
    done: 'Нәтиже сақталды.', created: 'Бақылау тағайындалды.', retry: 'Қайта жүктеу',
  },
  en: {
    title: 'Practical observation', learner: 'Employee', observer: 'Observer', checklist: 'Criterion',
    add: 'Add criterion', remove: 'Remove criterion', use: 'Use course steps', create: 'Assign observation',
    assigned: 'Assigned observations', submit: 'Submit result', met: 'Met', repeat: 'Needs another try',
    note: 'Comment', pending: 'Awaiting observer', empty: 'No observations on this assignment yet.',
    load: 'Could not load observations.', createError: 'Could not assign the observation.',
    submitError: 'Could not save the result. Check the observation status.',
    done: 'Result saved.', created: 'Observation assigned.', retry: 'Retry loading',
  },
};

type Copy = typeof labels.en;
type EnrollmentObservations = { observers: ObserverOption[]; suggestions: ChecklistItem[]; items: Observation[] };

export function usePracticeCopy() {
  return labels[useLanguageStore((state) => state.lang)];
}

function useObservationSession() {
  return useAuthStore((state) => state.user
    ? [state.user.tenant_id, state.user.user_id, state.sessionEpoch].join('/') : '');
}

function ObservationEvidence({ item, copy, lang }: { item: Observation; copy: Copy; lang: string }) {
  const outcomes = new Map(item.results?.map((result) => [result.key, result.status]));
  return (
    <article className="space-y-2 rounded-lg border border-border p-3 text-sm">
      <h4 className="break-words font-medium">{item.title}</h4>
      <p>{copy.learner} · {item.learner_name ?? '—'}</p>
      <p>{copy.observer} · {item.observer_name ?? '—'}</p>
      {item.submitted_at ? <>
        <time dateTime={item.submitted_at}>{new Date(item.submitted_at).toLocaleString(lang)}</time>
        <dl className="space-y-1">
          {item.checklist.map((criterion) => (
            <div key={criterion.key} className="flex flex-wrap justify-between gap-2">
              <dt className="break-words">{criterion.label}</dt>
              <dd>{outcomes.get(criterion.key) === 'met' ? copy.met : copy.repeat}</dd>
            </div>
          ))}
        </dl>
        {item.note && <p className="whitespace-pre-wrap break-words">{item.note}</p>}
      </> : <p>{copy.pending}</p>}
    </article>
  );
}

export function EmployeePracticeObservations({ enrollmentId, canAssign }: { enrollmentId: string; canAssign: boolean }) {
  const copy = usePracticeCopy();
  const lang = useLanguageStore((state) => state.lang);
  const session = useObservationSession();
  const scope = session + '/' + enrollmentId;
  const scopeRef = useRef(scope);
  scopeRef.current = scope;
  const createPending = useRef(false);
  const [result, setResult] = useState<{ scope: string; value: EnrollmentObservations | null }>();
  const [refresh, setRefresh] = useState(0);
  const [creating, setCreating] = useState(false);
  const [observerId, setObserverId] = useState('');
  const [title, setTitle] = useState(copy.title);
  const [checklist, setChecklist] = useState<ChecklistItem[]>([{ key: 'criterion-1', label: '' }]);
  const current = result?.scope === scope ? result.value : undefined;

  useEffect(() => {
    let mounted = true;
    if (session) {
      practiceObservationsApi.forEnrollment(enrollmentId)
        .then(({ data }) => { if (mounted) setResult({ scope, value: data }); })
        .catch(() => { if (mounted) setResult({ scope, value: null }); });
    }
    return () => { mounted = false; };
  }, [enrollmentId, refresh, scope, session]);

  async function create() {
    if (!canAssign || !observerId || !title.trim() || checklist.some((item) => !item.label.trim()) || createPending.current) return;
    createPending.current = true;
    setCreating(true);
    try {
      await practiceObservationsApi.create(enrollmentId, {
        observer_id: observerId, title: title.trim(),
        checklist: checklist.map((item) => ({ ...item, label: item.label.trim() })),
      });
      if (scopeRef.current === scope) {
        setRefresh((value) => value + 1);
        setObserverId('');
        setChecklist([{ key: 'criterion-1', label: '' }]);
        toast.success(copy.created);
      }
    } catch {
      if (scopeRef.current === scope) toast.error(copy.createError);
    } finally {
      createPending.current = false;
      if (scopeRef.current === scope) setCreating(false);
    }
  }

  if (current === null) {
    return <p role="alert" className="p-2 text-sm">{copy.load}{' '}
      <button type="button" className="underline" onClick={() => setRefresh((value) => value + 1)}>{copy.retry}</button>
    </p>;
  }
  if (!current) return null;
  return (
    <div className="space-y-3 pt-3">
      {canAssign && <div className="space-y-3">
        <div className="grid gap-2 sm:grid-cols-2">
          <select aria-label={copy.observer} className="min-h-11 rounded border bg-background px-3" value={observerId}
            onChange={(event) => setObserverId(event.target.value)}>
            <option value="">{copy.observer}</option>
            {current.observers.map((observer) => <option key={observer.id} value={observer.id}>{observer.full_name}</option>)}
          </select>
          <input aria-label={copy.title} maxLength={300} className="min-h-11 rounded border bg-background px-3" value={title}
            onChange={(event) => setTitle(event.target.value)} />
        </div>
        {checklist.map((item, index) => <div key={item.key} className="flex flex-wrap gap-2">
          <input aria-label={copy.checklist + ' ' + (index + 1)} maxLength={500}
            className="min-h-11 min-w-0 flex-1 rounded border bg-background px-3"
            value={item.label} onChange={(event) => setChecklist((items) => items.map((entry) => entry.key === item.key
              ? { ...entry, label: event.target.value } : entry))} />
          {checklist.length > 1 && <Button type="button" variant="outline" onClick={() => setChecklist((items) => items.filter((entry) => entry.key !== item.key))}>
            {copy.remove}
          </Button>}
        </div>)}
        <div className="flex flex-wrap gap-2">
          {current.suggestions.length > 0 && <Button type="button" variant="outline" onClick={() => setChecklist(current.suggestions)}>{copy.use}</Button>}
          <Button type="button" variant="outline" disabled={checklist.length >= 30}
            onClick={() => setChecklist((items) => [...items, { key: 'criterion-' + crypto.randomUUID(), label: '' }])}>{copy.add}</Button>
          <Button type="button" disabled={creating || !observerId || !title.trim() || checklist.some((item) => !item.label.trim())}
            onClick={() => void create()}>{copy.create}</Button>
        </div>
      </div>}
      {current.items.length === 0 && !canAssign && <p className="text-sm text-muted-foreground">{copy.empty}</p>}
      {current.items.map((item) => <ObservationEvidence key={item.id} item={item} copy={copy} lang={lang} />)}
    </div>
  );
}

function ObserverForm({ item, copy, finish }: { item: Observation; copy: Copy; finish: (result: Observation) => void }) {
  const [answers, setAnswers] = useState<Record<string, ChecklistResult['status']>>({});
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const complete = item.checklist.every((criterion) => answers[criterion.key]);

  async function submit() {
    if (!complete || pending.current) return;
    pending.current = true;
    setBusy(true);
    try {
      const { data } = await practiceObservationsApi.submit(item.id, {
        results: item.checklist.map((criterion) => ({ key: criterion.key, status: answers[criterion.key] })), note,
      });
      finish(data);
    } catch {
      toast.error(copy.submitError);
    } finally {
      pending.current = false;
      setBusy(false);
    }
  }

  return (
    <article className="space-y-3 rounded-lg border border-border p-4">
      <h3 className="break-words font-medium">{item.title}</h3>
      <p className="text-sm">{copy.learner} · {item.learner_name ?? '—'}</p>
      {item.checklist.map((criterion) => (
        <fieldset key={criterion.key} className="space-y-2">
          <legend className="break-words text-sm">{criterion.label}</legend>
          <div className="flex flex-wrap gap-2">
            <Button type="button" aria-pressed={answers[criterion.key] === 'met'} variant="outline"
              onClick={() => setAnswers((previous) => ({ ...previous, [criterion.key]: 'met' }))}>{copy.met}</Button>
            <Button type="button" aria-pressed={answers[criterion.key] === 'needs_repeat'} variant="outline"
              onClick={() => setAnswers((previous) => ({ ...previous, [criterion.key]: 'needs_repeat' }))}>{copy.repeat}</Button>
          </div>
        </fieldset>
      ))}
      <textarea aria-label={copy.note} maxLength={2000} className="min-h-20 w-full rounded border bg-background p-3"
        placeholder={copy.note} value={note} onChange={(event) => setNote(event.target.value)} />
      <Button type="button" disabled={busy || !complete} onClick={() => void submit()}>{copy.submit}</Button>
    </article>
  );
}

export function AssignedPracticeObservations() {
  const session = useObservationSession();
  const sessionRef = useRef(session);
  sessionRef.current = session;
  const copy = usePracticeCopy();
  const lang = useLanguageStore((state) => state.lang);
  const [result, setResult] = useState<{ session: string; items: Observation[] }>();
  useEffect(() => {
    let mounted = true;
    if (session) {
      practiceObservationsApi.mine().then(({ data }) => {
        if (mounted) setResult({ session, items: data });
      }).catch(() => {});
    }
    return () => { mounted = false; };
  }, [session]);
  const items = result?.session === session ? result.items : [];
  if (items.length === 0) return null;
  return (
    <section className="space-y-4">
      <h2 className="text-lg font-semibold">{copy.assigned}</h2>
      {items.map((item) => item.submitted_at
        ? <ObservationEvidence key={item.id} item={item} copy={copy} lang={lang} />
        : <ObserverForm key={session + '/' + item.id} item={item} copy={copy} finish={(observation) => {
          if (sessionRef.current !== session) return;
          setResult({ session, items: items.map((original) => original.id === observation.id ? observation : original) });
          toast.success(copy.done);
        }} />
      )}
    </section>
  );
}
