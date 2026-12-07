'use client';

/**
 * Recording policy for one quiz.
 *
 * A policy is an immutable snapshot: saving inserts a new version, so attempts
 * that already started keep the conditions they began under.
 */

import { useCallback, useEffect, useState } from 'react';
import { useParams } from 'next/navigation';

import { Button } from '@/components/ui';
import { fetchQuizPolicy, saveQuizPolicy, type QuizPolicy } from '@/features/proctoring/api';
import { useAuthStore } from '@/store/authStore';

const MODES = [
  { value: 'none', label: 'Без записи' },
  { value: 'camera', label: 'Одна камера (компьютер или телефон)' },
  { value: 'dual', label: 'Компьютер и телефон' },
];

export default function ProctoringSettingsPage() {
  const params = useParams();
  const quizId = String(params?.quizId ?? '');
  const token = useAuthStore((state) => state.accessToken);
  const base = `${process.env.NEXT_PUBLIC_API_URL}/v1`;

  const [policy, setPolicy] = useState<QuizPolicy | null>(null);
  const [mode, setMode] = useState('camera');
  const [retention, setRetention] = useState(30);
  const [notification, setNotification] = useState('v1');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetcher = useCallback<typeof fetch>(
    (input, init) =>
      fetch(input, {
        ...init,
        headers: {
          ...(init?.headers ?? {}),
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
      }),
    [token],
  );

  useEffect(() => {
    if (!token || !quizId) return;
    void (async () => {
      try {
        const loaded = await fetchQuizPolicy(fetcher, base, quizId);
        setPolicy(loaded);
        if (loaded) {
          setMode(loaded.mode);
          setRetention(loaded.retention_days);
          setNotification(loaded.notification_version);
        }
      } catch {
        setError('load');
      }
    })();
  }, [base, fetcher, quizId, token]);

  const save = async () => {
    setBusy(true);
    setError(null);
    try {
      const saved = await saveQuizPolicy(fetcher, base, quizId, {
        mode,
        retention_days: retention,
        notification_version: notification,
      });
      setPolicy(saved);
    } catch {
      setError('save');
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="mx-auto grid max-w-xl gap-4 p-4">
      <h1 className="text-lg font-semibold">Запись и проверка</h1>
      <p className="text-sm text-muted-foreground">
        Действующая версия: {policy ? policy.version : 'нет политики'}
      </p>

      <label className="grid gap-1 text-sm">
        <span>Режим</span>
        <select
          className="rounded-lg border border-border bg-card px-3 py-2"
          value={mode}
          onChange={(event) => setMode(event.target.value)}
        >
          {MODES.map((item) => (
            <option key={item.value} value={item.value}>
              {item.label}
            </option>
          ))}
        </select>
      </label>

      <label className="grid gap-1 text-sm">
        <span>Срок хранения записи, дней</span>
        <input
          type="number"
          min={1}
          max={3650}
          className="rounded-lg border border-border bg-card px-3 py-2"
          value={retention}
          onChange={(event) => setRetention(Number(event.target.value))}
        />
      </label>

      <label className="grid gap-1 text-sm">
        <span>Версия текста уведомления</span>
        <input
          className="rounded-lg border border-border bg-card px-3 py-2"
          value={notification}
          onChange={(event) => setNotification(event.target.value)}
        />
      </label>

      <div className="flex items-center gap-3">
        <Button onClick={() => void save()} disabled={busy || !token}>
          Сохранить новую версию
        </Button>
        {error ? <span className="text-sm text-destructive">Не сохранилось</span> : null}
      </div>

      <p className="text-xs text-muted-foreground">
        Сохранение создаёт новую версию. Начатые попытки продолжают по прежним условиям.
      </p>
    </main>
  );
}
