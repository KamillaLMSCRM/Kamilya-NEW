'use client';

import { useEffect, useRef, useState, type FormEvent } from 'react';
import { isAxiosError } from 'axios';
import { Button } from '@/components/ui';
import { useT } from '@/i18n/useT';
import { getLearningActionCopy } from './copy';
import type { LearningActionResolution } from './types';

type Props = {
  submit: (resolution: LearningActionResolution, note: string | null) => Promise<unknown>;
  onCancel: () => void;
  onClosed: (resolution: LearningActionResolution) => void;
};

export function CloseLearningActionForm({ submit, onCancel, onClosed }: Props) {
  const { lang } = useT();
  const m = getLearningActionCopy(lang);
  const input = useRef<HTMLSelectElement>(null);
  const pending = useRef(false);
  const [resolution, setResolution] = useState<LearningActionResolution>('observed');
  const [note, setNote] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string>();
  const needsNote = resolution !== 'observed' && !note.trim();

  useEffect(() => { input.current?.focus(); }, []);

  const save = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (pending.current || needsNote) return;
    pending.current = true;
    setSaving(true);
    setError(undefined);
    try {
      await submit(resolution, note.trim() || null);
    } catch (failure) {
      const payload = isAxiosError<{ detail?: { code?: string }; details?: { code?: string } }>(failure)
        ? failure.response?.data : undefined;
      const code = payload?.details?.code ?? payload?.detail?.code;
      const message = code === 'learning_action_outcome_unavailable' ? m.observedUnavailable
        : code === 'learning_action_already_closed' ? m.alreadyClosed
        : m.mutationError;
      setError(message);
      return;
    } finally {
      pending.current = false;
      setSaving(false);
    }
    onClosed(resolution);
  };

  return <form className="space-y-3 rounded-lg border border-border bg-muted/30 p-3" onSubmit={save} aria-label={m.close}>
    <label className="grid gap-1 text-sm">
      <span>{m.resolution}</span>
      <select ref={input} className="min-h-11 rounded-md border bg-background px-3"
        value={resolution} aria-label={m.resolution} disabled={saving}
        onChange={(event) => setResolution(event.target.value as LearningActionResolution)}>
        <option value="observed">{m.observed}</option>
        <option value="manual">{m.manual}</option>
        <option value="cancelled">{m.cancelledResolution}</option>
      </select>
    </label>
    <label className="grid gap-1 text-sm">
      <span>{m.resolutionNote}</span>
      <textarea aria-label={m.resolutionNote} className="min-h-20 rounded-md border bg-background p-3"
        placeholder={m.resolutionNotePlaceholder} value={note} maxLength={4000} disabled={saving}
        required={resolution !== 'observed'} onChange={(event) => setNote(event.target.value)} />
    </label>
    {needsNote && <p className="text-sm text-muted-foreground">{m.noteRequired}</p>}
    {error && <p role="alert" className="text-sm text-destructive">{error}</p>}
    <div className="flex flex-wrap gap-2">
      <Button type="submit" disabled={saving || needsNote}>{m.confirmClose}</Button>
      <Button type="button" variant="outline" disabled={saving} onClick={onCancel}>{m.cancel}</Button>
    </div>
  </form>;
}
