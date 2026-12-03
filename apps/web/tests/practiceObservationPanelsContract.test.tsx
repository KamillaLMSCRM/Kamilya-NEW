import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { AssignedPracticeObservations, EmployeePracticeObservations } from '@/features/practice-observations/PracticeObservationPanels';
import { practiceObservationsApi, type Observation } from '@/features/practice-observations/api';

vi.mock('@/store/authStore', () => ({
  useAuthStore: (selector: (state: unknown) => unknown) => selector({ user: { user_id: 'observer', tenant_id: 'tenant' }, sessionEpoch: 1 }),
}));
vi.mock('@/features/practice-observations/api', () => ({
  practiceObservationsApi: { mine: vi.fn(), forEnrollment: vi.fn(), submit: vi.fn() },
}));

const pending: Observation = {
  id: 'observation', enrollment_id: 'first', learner_id: 'learner', observer_id: 'observer',
  learner_name: 'Тестовый сотрудник', observer_name: 'Тестовый наставник',
  title: 'Проверка процедуры', checklist: [{ key: 'step-1', label: 'Проверить документ' }], created_at: '2026-12-03T04:20:00Z',
};
const archived: Observation = { ...pending, submitted_at: '2026-12-03T04:30:00Z',
  results: [{ key: 'step-1', status: 'met' }], note: 'Результат записан на смене.' };

beforeEach(() => { vi.resetAllMocks(); });

describe('practice observation panels', () => {
  it('shows the observer, criterion, date and note in the exact assignment history', async () => {
    vi.mocked(practiceObservationsApi.forEnrollment).mockResolvedValue({ data: { observers: [], suggestions: [], items: [archived] } } as never);
    render(<EmployeePracticeObservations enrollmentId="first" canAssign={false} />);
    expect(await screen.findByText(/Тестовый наставник/)).toBeVisible();
    expect(screen.getByText('Выполнено')).toBeVisible();
    expect(screen.getByText(archived.note!)).toBeVisible();
    expect(screen.getByRole('time')).toHaveAttribute('datetime', archived.submitted_at);
    expect(practiceObservationsApi.forEnrollment).toHaveBeenCalledWith('first');
  });

  it('sends exact criterion values once and shows the submitted result', async () => {
    vi.mocked(practiceObservationsApi.mine).mockResolvedValue({ data: [pending] } as never);
    vi.mocked(practiceObservationsApi.submit).mockResolvedValue({ data: archived } as never);
    render(<AssignedPracticeObservations />);
    const send = await screen.findByRole('button', { name: 'Отправить результат' });
    expect(send).toBeDisabled();
    const met = screen.getByRole('button', { name: 'Выполнено' });
    fireEvent.click(met);
    expect(met).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(send);
    expect(await screen.findByText(archived.note!)).toBeVisible();
    expect(practiceObservationsApi.submit).toHaveBeenCalledWith(pending.id, { results: archived.results, note: '' });
    expect(screen.queryByRole('button', { name: 'Отправить результат' })).not.toBeInTheDocument();
  });

  it('leaves the observer homepage clear when there are no observations', async () => {
    vi.mocked(practiceObservationsApi.mine).mockResolvedValue({ data: [] } as never);
    render(<AssignedPracticeObservations />);
    await waitFor(() => expect(practiceObservationsApi.mine).toHaveBeenCalledOnce());
    expect(screen.queryByRole('heading', { name: 'Назначенные наблюдения' })).not.toBeInTheDocument();
  });
});
