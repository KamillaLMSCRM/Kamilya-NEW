import { act, fireEvent, render, screen, within } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

const navigation = vi.hoisted(() => ({
  params: new URLSearchParams(),
  replace: vi.fn(),
  push: vi.fn(),
}));
const toast = vi.hoisted(() => ({ success: vi.fn(), error: vi.fn() }));
vi.mock('@/components/ui/Toast', () => ({ toast }));

vi.mock('next/navigation', () => ({
  useRouter: () => ({ replace: navigation.replace, push: navigation.push }),
  useSearchParams: () => navigation.params,
}));

vi.mock('@/lib/api', () => ({ api: { get: vi.fn() } }));

vi.mock('@/i18n/useT', () => {
  // Match useT's stable useCallback identity; creating t on every render
  // repeatedly invalidates the journal's fetch effect and starves timers.
  const t = (key: string) => ({
      'trainingLog.badge.deadlineActive': 'On track',
      'trainingLog.badge.deadlineOverdue': 'Overdue',
      'trainingLog.badge.completedOnTime': 'Completed on time',
      'trainingLog.badge.completedLate': 'Completed late',
      'trainingLog.badge.certificateActive': 'Certificate active',
      'trainingLog.badge.certificateExpiring': 'Certificate expiring',
      'trainingLog.badge.certificateExpired': 'Certificate expired',
      'trainingLog.badge.certificateRevoked': 'Certificate revoked',
      'trainingLog.table.certificateValidUntil': 'Valid until',
    }[key] ?? key);
  return { useT: () => ({ lang: 'en', t }) };
});

import AdminTrainingLogPage from '@/app/admin/training-log/page';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/authStore';

const apiMock = vi.mocked(api);

function trainingLogRow(deadline: Record<string, unknown>) {
  return {
    user_id: 'user-1', full_name: 'Test learner', email: null, personnel_number: null,
    department_id: null, department_name: null, position_id: null, position_name: null,
    course_id: 'course-1', course_title: 'Deadline course', delivery_type: 'native',
    enrollment_status: 'in_progress', enrollment_source: 'manual', enrolled_at: null,
    completed_at: null, cycle_id: null, cycle_type: null, cycle_scheduled_for: null,
    enrollment_id: 'enrollment-1', latest_evidence_event_id: null, evidence_procedure_type: null,
    evidence_confirmation_status: 'not_required', evidence_state: 'incomplete', evidence_events: [],
    computed_status: 'in_progress', progress_percent: 50, best_score: null, quiz_attempts_count: 0,
    certificate_id: null, certificate_number: null, certificate_issued_at: null, kiosk_last_seen_at: null,
    ...deadline,
  };
}

function renderTrainingLog(deadline: Record<string, unknown>) {
  apiMock.get.mockImplementation(async (url: string) => {
    if (url.startsWith('/v1/courses')) return { data: [] } as never;
    if (url.includes('/summary')) return { data: { total: 1, assigned: 0, in_progress: 1, completed: 0, overdue: 0 } } as never;
    if (url.startsWith('/v1/admin/training-log?')) return { data: { items: [trainingLogRow(deadline)], total: 1, limit: 100, offset: 0 } } as never;
    throw new Error(`Unexpected GET ${url}`);
  });
  render(<AdminTrainingLogPage />);
}

beforeEach(() => {
  vi.clearAllMocks();
  navigation.params = new URLSearchParams();
  useAuthStore.setState({
    accessToken: 'test-token', initialized: true,
    user: {
      user_id: 'methodologist-1', tenant_id: 'tenant-1', tenant: { id: 'tenant-1', name: 'Test tenant' },
      telegram_id: '', role: 'methodologist', roles: ['methodologist'], full_name: 'Methodologist',
      email: 'methodologist@example.test',
    },
  });
});

describe('training log deadline presentation', () => {
  it('opens the exact employee and enrollment, and returns to the original journal page and filters', async () => {
    const employeeId = '026c6936-5f78-46dd-99a5-95bb7b3ac9c0';
    const enrollmentId = '9502cc8a-5fc8-4f9b-b547-2d79e05e1ddb';
    const oldEnrollmentId = '2828b30f-b11e-4665-9ee1-f0fdd4e9bbc1';
    navigation.params = new URLSearchParams('status=completed&history=true&journal_page=2');
    const selected = trainingLogRow({
      user_id: employeeId, enrollment_id: enrollmentId, full_name: 'Test learner',
      progress_percent: 100, certificate_number: 'CURRENT-CERTIFICATE',
      certificate_id: 'c379c480-fd84-44c9-85f5-08a15aa2f77c', certificate_status: 'active',
    });
    const previous = { ...selected, enrollment_id: oldEnrollmentId, certificate_number: 'PREVIOUS-CERTIFICATE' };
    apiMock.get.mockImplementation(async (url: string) => {
      if (url.startsWith('/v1/courses')) return { data: [] } as never;
      if (url.includes('/summary')) return { data: { total: 101 } } as never;
      if (url.includes('/learning-actions/') && url.endsWith('/open')) return { data: [] } as never;
      return { data: { items: [previous, selected], total: 101, limit: 100, offset: 100 } } as never;
    });
    const view = render(<AdminTrainingLogPage />);
    const link = await screen.findByRole('link', { name: 'Test learner' });
    const params = new URLSearchParams(link.getAttribute('href')!.split('?')[1]);
    expect(params.get('journal_page')).toBe('2');
    expect(params.get('employee_card')).toBe(employeeId);
    // Compact journal initially selects the first (historical) row.
    expect(params.get('card_enrollment')).toBe(oldEnrollmentId);
    params.set('card_enrollment', enrollmentId);
    navigation.params = params;
    view.rerender(<AdminTrainingLogPage />);
    const dialog = await screen.findByRole('dialog', { name: 'Employee record' });
    expect(await within(dialog).findByText('CURRENT-CERTIFICATE')).toBeInTheDocument();
    expect(within(dialog).queryByText('PREVIOUS-CERTIFICATE')).not.toBeInTheDocument();
    expect(apiMock.get).toHaveBeenCalledWith(expect.stringContaining('enrollment_id=' + enrollmentId), expect.anything());
    expect(apiMock.get).toHaveBeenCalledWith(expect.stringContaining('offset=100'));
    fireEvent.click(within(dialog).getByRole('button', { name: 'Back to training log' }));
    expect(navigation.replace).toHaveBeenCalledWith('/training-log?status=completed&history=true&journal_page=2', { scroll: false });
  });

  it.each(['resolve', 'reject'] as const)('suppresses old exports and feedback after unmount (%s)', async (outcome) => {
    let resolve!: (value: unknown) => void;
    let reject!: (reason: Error) => void;
    apiMock.get.mockImplementation((url: string) => {
      if (url.includes('format=csv')) return new Promise((yes, no) => { resolve = yes; reject = no; }) as never;
      if (url.startsWith('/v1/courses')) return Promise.resolve({ data: [] }) as never;
      if (url.includes('/summary')) return Promise.resolve({ data: { total: 1 } }) as never;
      return Promise.resolve({ data: { items: [trainingLogRow({})], total: 1, limit: 100, offset: 0 } }) as never;
    });
    const createUrl = vi.fn().mockReturnValue('blob:old-export');
    Object.defineProperty(URL, 'createObjectURL', { configurable: true, value: createUrl });
    Object.defineProperty(URL, 'revokeObjectURL', { configurable: true, value: vi.fn() });
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
    const view = render(<AdminTrainingLogPage />);
    await screen.findAllByText('Deadline course');
    fireEvent.click(screen.getByRole('button', { name: 'trainingLog.export.csv' }));
    view.unmount();
    await act(async () => { if (outcome === 'resolve') resolve({ data: new Blob(['old-report']) }); else reject(new Error('old error')); });
    expect(createUrl).not.toHaveBeenCalled();
    expect(click).not.toHaveBeenCalled();
    expect(toast.success).not.toHaveBeenCalled();
    expect(toast.error).not.toHaveBeenCalled();
    click.mockRestore();
  });
  it('keeps course titles read-only for an active admin, even with a secondary methodologist role', async () => {
    const user = useAuthStore.getState().user!;
    useAuthStore.setState({ user: { ...user, role: 'admin', roles: ['admin', 'methodologist'] } });
    renderTrainingLog({});

    expect(await screen.findAllByText('Deadline course')).toHaveLength(2);
    expect(screen.queryAllByRole('button', { name: 'Deadline course' })).toHaveLength(0);
    expect(navigation.push).not.toHaveBeenCalled();
  });

  it('preserves the course preview action for an active methodologist in both layouts', async () => {
    renderTrainingLog({});
    await screen.findAllByText('Deadline course');

    fireEvent.click(screen.getByRole('button', { name: 'Deadline course' }));
    fireEvent.click(screen.getByRole('button', { name: /Полная таблица|Full table/ }));
    const courseButtons = screen.getAllByRole('button', { name: 'Deadline course' });
    expect(courseButtons).toHaveLength(2);
    fireEvent.click(courseButtons[0]);
    expect(navigation.push).toHaveBeenCalledTimes(2);
    expect(navigation.push).toHaveBeenNthCalledWith(1, '/courses/course-1');
    expect(navigation.push).toHaveBeenNthCalledWith(2, '/courses/course-1');
  });

  it('restores a dashboard status filter from the URL and exposes a safe return link', async () => {
    navigation.params = new URLSearchParams('status=overdue&return_to=%2Fdashboard');
    renderTrainingLog({ cycle_due_at: '2026-09-10T00:00:00Z', deadline_status: 'overdue' });

    expect(await screen.findByRole('link', { name: 'trainingLog.returnToDashboard' })).toHaveAttribute('href', '/dashboard');
    expect(screen.getByLabelText('trainingLog.filter.status.label')).toHaveValue('overdue');
    expect(apiMock.get).toHaveBeenCalledWith(expect.stringContaining('status=overdue'));

    fireEvent.change(screen.getByLabelText('trainingLog.filter.status.label'), { target: { value: 'assigned' } });
    expect(navigation.push).toHaveBeenCalledWith(
      '/training-log?status=assigned&return_to=%2Fdashboard',
      { scroll: false },
    );
  });

  it.each([
    ['legacy missing fields', {}],
    ['a missing status', { cycle_due_at: '2026-09-10T00:00:00Z' }],
    ['a null deadline', { cycle_due_at: null, deadline_status: 'active' }],
    ['an unknown status', { cycle_due_at: '2026-09-10T00:00:00Z', deadline_status: 'future_status' }],
  ])('does not show a misleading active badge for %s', async (_scenario, deadline) => {
    renderTrainingLog(deadline);
    await screen.findAllByText('Deadline course');
    expect(screen.queryByText('On track')).not.toBeInTheDocument();
  });

  it('renders the overdue deadline state', async () => {
    renderTrainingLog({ cycle_due_at: '2026-09-10T00:00:00Z', deadline_status: 'overdue' });
    expect(await screen.findAllByText('Overdue')).toHaveLength(1);
  });

  it('renders the completed-late deadline state', async () => {
    renderTrainingLog({ cycle_due_at: '2026-09-10T00:00:00Z', deadline_status: 'completed_late' });
    expect(await screen.findAllByText('Completed late')).toHaveLength(1);
  });

  it('renders the active deadline state only with a complete valid deadline', async () => {
    renderTrainingLog({ cycle_due_at: '2026-09-10T00:00:00Z', deadline_status: 'active' });
    expect(await screen.findAllByText('On track')).toHaveLength(1);
  });

  it('prefers the explicit assignment deadline and operational state', async () => {
    renderTrainingLog({
      cycle_due_at: '2026-09-10T00:00:00Z',
      deadline_status: 'active',
      assignment_due_at: '2026-09-08T00:00:00Z',
      deadline_state: 'overdue',
    });
    expect(await screen.findAllByText('Overdue')).toHaveLength(1);
    expect(screen.queryByText('On track')).not.toBeInTheDocument();
  });

  it('shows certificate expiry and status without conflating it with evidence', async () => {
    renderTrainingLog({
      certificate_id: 'certificate-1',
      certificate_number: 'KML-2026-1',
      certificate_expires_at: '2026-10-01T00:00:00Z',
      certificate_status: 'expiring',
    });
    expect(await screen.findAllByText('Certificate expiring')).toHaveLength(1);
    expect(screen.getAllByText(/Valid until/)).toHaveLength(1);
  });
});
