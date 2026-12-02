'use client';

import { useEffect, useRef, useState, type FormEvent } from 'react';
import { isAxiosError } from 'axios';
import { Button } from '@/components/ui';
import { useT } from '@/i18n/useT';
import { getLearningActionCopy } from './copy';
import { LEARNING_ACTION_TYPES, type LearningActionDraft, type LearningActionType, type LearningIssueType } from './types';

export function LearningActionPlanForm({ issueType, activeTypes, submit, onCancel, onSaved }: {
  issueType?: LearningIssueType;
  activeTypes: readonly LearningActionType[];
  submit: (draft: LearningActionDraft) => Promise<unknown>;
  onCancel: () => void;
  onSaved: () => void;
}) {
  const { lang } = useT();
  const m = getLearningActionCopy(lang);
  const available = LEARNING_ACTION_TYPES.filter((type) => !activeTypes.includes(type));
  const [actionType, setActionType] = useState<LearningActionType | undefined>(available[0]);
  const [dueAt, setDueAt] = useState('');
  const [comment, setComment] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string>();
  const input = useRef<HTMLSelectElement>(null);
  const pending = useRef(false);
  useEffect(() => { input.current?.focus(); }, []);

  const save = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (pending.current || !actionType || !available.includes(actionType)) return;
    pending.current = true;
    setSaving(true);
    setError(undefined);
    try {
      await submit({
        action_type: actionType,
        due_at: dueAt ? new Date(dueAt + 'T23:59:59').toISOString() : null,
        comment: comment.trim() || null,
      });
    } catch (failure) {
      const payload = isAxiosError<{ detail?: { code?: string }; details?: { code?: string } }>(failure)
        ? failure.response?.data : undefined;
      const code = payload?.details?.code ?? payload?.detail?.code;
      setError(code === 'learning_action_issue_changed' ? m.planChanged
        : code === 'learning_action_duplicate' ? m.planDuplicate : m.mutationError);
      return;
    } finally {
      pending.current = false;
      setSaving(false);
    }
    onSaved();
  };

  return <form className="space-y-3 rounded-lg border border-border bg-muted/30 p-3" onSubmit={save} aria-label={m.create}>
    {issueType && <dl className="flex flex-wrap gap-x-2">
      <dt className="text-muted-foreground">{m.planIssue}</dt><dd className="font-medium">{m[issueType]}</dd>
    </dl>}
    <p className="text-sm text-muted-foreground">{m.ownerSelf}</p>
    <p className="text-sm text-muted-foreground">{m.planOnly}</p>
    {available.length ? <>
      <label className="grid gap-1 text-sm">
        {m.actionType}
        <select ref={input} className="min-h-11 rounded-md border bg-background px-3" value={actionType}
          disabled={saving} onChange={(event) => setActionType(event.target.value as LearningActionType)}>
          {LEARNING_ACTION_TYPES.map((type) => <option key={type} value={type} disabled={activeTypes.includes(type)}>{m[type]}</option>)}
        </select>
      </label>
      <label className="grid gap-1 text-sm">
        {m.dueAt}
        <input type="date" className="min-h-11 rounded-md border bg-background px-3" value={dueAt}
          disabled={saving} onChange={(event) => setDueAt(event.target.value)} />
      </label>
      <label className="grid gap-1 text-sm">
        {m.comment}
        <textarea className="min-h-20 rounded-md border bg-background p-3" value={comment}
          disabled={saving} maxLength={4000} placeholder={m.commentPlaceholder} onChange={(event) => setComment(event.target.value)} />
      </label>
    </> : <p role="status">{m.planAllOpen}</p>}
    {error && <p role="alert" className="text-sm text-destructive">{error}</p>}
    <div className="flex flex-wrap gap-2">
      {available.length > 0 && <Button type="submit" disabled={saving}>{m.save}</Button>}
      <Button type="button" variant="outline" disabled={saving} onClick={onCancel}>{m.cancel}</Button>
    </div>
  </form>;
}
