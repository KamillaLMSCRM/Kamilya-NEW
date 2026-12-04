import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

const { get, actor } = vi.hoisted(() => ({
  get: vi.fn(),
  actor: { tenant_id: 'tenant-a', user_id: 'methodologist-a', role: 'methodologist' },
}));

vi.mock('@/store/authStore', () => ({ useAuthStore: () => ({ user: actor, sessionEpoch: 0 }) }));
vi.mock('@/i18n/useT', () => ({ useT: () => ({ lang: 'ru', t: (key: string) => key }) }));
vi.mock('@/lib/api', () => ({ api: { get } }));

import GenerationJobsPage from '@/app/ai/jobs/page';

const first = '/v1/ai/job-activity?view=all';
const search = '/v1/ai/job-activity?view=attention&q=rules';
const second = search + '&cursor=c2';
const historySection = () => screen.getByRole('navigation', { name: 'Страницы заданий' });

describe('generation history position', () => {
  beforeEach(() => {
    sessionStorage.clear();
    Object.assign(actor, { tenant_id: 'tenant-a', user_id: 'methodologist-a' });
    get.mockReset();
    get.mockImplementation(async (url: string) => ({
      data: { jobs: [], stream_available: false, next_cursor: url === search ? 'c2' : null },
    }));
  });

  it('restores the applied search, filter and cursor before any history request on return', async () => {
    const firstVisit = render(<GenerationJobsPage />);
    await waitFor(() => expect(get).toHaveBeenLastCalledWith(first, expect.anything()));
    fireEvent.click(screen.getByRole('button', { name: 'Требует внимания' }));
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'rules' } });
    fireEvent.click(screen.getByRole('button', { name: 'Найти', exact: true }));
    fireEvent.click(await screen.findByRole('button', { name: 'Дальше', exact: true }));
    await waitFor(() => expect(get).toHaveBeenLastCalledWith(second, expect.anything()));
    firstVisit.unmount();
    get.mockClear();

    render(<GenerationJobsPage />);
    await waitFor(() => expect(get).toHaveBeenCalledTimes(1));
    expect(get).toHaveBeenLastCalledWith(second, expect.anything());
    expect(screen.getByRole('searchbox')).toHaveValue('rules');
    expect(screen.getByRole('button', { name: 'Требует внимания' })).toHaveAttribute('aria-pressed', 'true');
    expect(historySection()).toHaveTextContent('Страница 2');
    fireEvent.click(screen.getByRole('button', { name: 'Назад', exact: true }));
    await waitFor(() => expect(get).toHaveBeenLastCalledWith(search, expect.anything()));
    expect(historySection()).toHaveTextContent('Страница 1');
  });

  it.each(['actor', 'tenant'])('does not restore another %s position in the same tab', async changedScope => {
    sessionStorage.setItem('ai-job-history:' + JSON.stringify(['tenant-a', 'methodologist-a', 'methodologist']),
      JSON.stringify({ filter: 'attention', search: 'rules', cursors: ['c2'] }));
    if (changedScope === 'actor') actor.user_id = 'methodologist-b';
    if (changedScope === 'tenant') actor.tenant_id = 'tenant-b';
    render(<GenerationJobsPage />);
    await waitFor(() => expect(get).toHaveBeenLastCalledWith(first, expect.anything()));
    expect(screen.getByRole('searchbox')).toHaveValue('');
    expect(screen.getByRole('button', { name: 'Все', exact: true })).toHaveAttribute('aria-pressed', 'true');
  });
});
