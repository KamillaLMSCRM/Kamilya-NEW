import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createElement } from 'react';
import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import AdminDashboardPage from '@/app/admin/page';
import { getNavigationRoutes } from '@/lib/routeRegistry';
import { useAuthStore } from '@/store/authStore';

vi.mock('@/components/admin/OnboardingChecklist', () => ({ OnboardingChecklist: () => null }));

const source = readFileSync(resolve(process.cwd(), 'src/app/admin/page.tsx'), 'utf8');

describe('tenant admin dashboard role contract', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('distinguishes a failed preview from an empty team and can retry', async () => {
    const request = vi.fn()
      .mockResolvedValueOnce({ ok: false, status: 503 })
      .mockResolvedValueOnce({ ok: true, json: async () => ({ users: [] }) });
    vi.stubGlobal('fetch', request);
    useAuthStore.setState({ accessToken: 'team-preview-token' });
    render(createElement(AdminDashboardPage));

    expect(await screen.findByRole('alert')).toHaveTextContent('Не удалось загрузить системную команду.');
    expect(screen.queryByText('В системной команде пока нет пользователей.')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Повторить' }));
    expect(await screen.findByText('В системной команде пока нет пользователей.')).toBeInTheDocument();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(request).toHaveBeenCalledTimes(2);
  });
  it('does not request or render learning-management dashboard data', () => {
    expect(source).not.toContain('/v1/admin/stats');
    expect(source).toContain('OnboardingChecklist');
    expect(source).not.toContain('/staff?tab=');
    expect(source).not.toContain('/courses');
    expect(source).not.toContain('/assignments');
    expect(source).not.toContain('/training-log');
  });

  it('loads only the system-team preview and avoids a duplicate trial request', () => {
    expect(source).toContain('/v1/users?per_page=5');
    expect(source).not.toContain('/v1/admin/trial-usage');
    expect(source).not.toContain('include_students=true');
  });

  it('does not expose the all-user export as a system-team export', () => {
    expect(source).not.toContain('/v1/admin/export/users');
    expect(source).not.toContain('handleExport');
  });

  it('derives administrative quick actions from the shared registry', () => {
    const hrefs = getNavigationRoutes('admin', 'sidebar').map(({ href }) => href);
    expect(hrefs).toEqual([
      '/admin',
      '/admin/team',
      '/admin/kiosks',
      '/settings',
      '/admin/settings/integrations',
      '/admin/settings/ai',
      '/admin/certificates/settings',
      '/admin/training-evidence/settings',
      '/admin/audit',
      '/mandatory-training',
      '/training-log',
    ]);
    expect(source).toContain("getNavigationRoutes(role, 'sidebar')");
  });

  it.each(['ru', 'en', 'kk'])('localizes the system-team dashboard in %s', (locale) => {
    const messages = JSON.parse(
      readFileSync(resolve(process.cwd(), `src/i18n/locales/${locale}.json`), 'utf8'),
    );
    expect(messages.admin.systemTeam).toBeTruthy();
    expect(messages.admin.quickActions).toBeTruthy();
    expect(messages.admin.viewSystemTeam).toBeTruthy();
  });
});
