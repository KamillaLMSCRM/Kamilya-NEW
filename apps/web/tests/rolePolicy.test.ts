import { describe, expect, it } from 'vitest';
import {
  canAccessRoute,
  getAuthenticationEntry,
  getAuthRedirect,
  getLoginHref,
  getPostLoginDestination,
  getRoleHome,
  isNavigationItemActive,
} from '@/lib/rolePolicy';
import { withWorkspaceReturn, workspaceReturnHref } from '@/lib/workspaceReturn';

describe('role route policy', () => {
  it.each([
    ['admin', '/admin', true],
    ['admin', '/admin/team', true],
    ['admin', '/admin/training-log', true],
    ['admin', '/courses', false],
    ['admin', '/assignments', false],
    ['methodologist', '/courses', true],
    ['methodologist', '/courses/course-1/edit', true],
    ['methodologist', '/admin/staff', true],
    ['methodologist', '/invitations', true],
    ['methodologist', '/admin/invitations', true],
    ['methodologist', '/assignments', true],
    ['methodologist', '/candidate-assessments', true],
    ['methodologist', '/admin/training-log', true],
    ['methodologist', '/admin/team', false],
    ['admin', '/invitations', false],
    ['admin', '/candidate-assessments', false],
    ['student', '/student', true],
    ['student', '/my-courses', true],
    ['student', '/courses/course-1', true],
    ['student', '/courses/course-1/edit', false],
    ['student', '/courses', false],
    ['student', '/documents', false],
    ['student', '/admin/training-log', false],
    ['superadmin', '/admin/super/tenants', true],
    ['superadmin', '/admin/providers', true],
    ['superadmin', '/dashboard', false],
    ['superadmin', '/courses/course-1/edit', false],
    ['superadmin', '/admin/training-log', false],
  ] as const)('%s access to %s is %s', (role, route, expected) => {
    expect(canAccessRoute(role, route)).toBe(expected);
  });

  it('uses role-specific home routes', () => {
    expect(getRoleHome('admin')).toBe('/admin');
    expect(getRoleHome('methodologist')).toBe('/dashboard');
    expect(getRoleHome('student')).toBe('/student');
    expect(getRoleHome('superadmin')).toBe('/admin/super');
  });
});

describe('auth redirect policy', () => {
  it('continues to the original authorized workspace path and its filters after login', () => {
    const original = '/courses?q=QA+Android&page=2#catalog';
    const next = new URL(getLoginHref(original), 'https://app.kml.kz');
    expect(next.pathname).toBe('/login');
    expect(getPostLoginDestination('methodologist', next.searchParams.get('return_to'))).toBe(original);
    expect(getPostLoginDestination('student', next.searchParams.get('return_to'))).toBe('/student');
  });

  it.each(['//example.com/courses', '/\\example.com/courses', '/%2Fexample.com', 'https://example.com/courses', '/login'])(
    'falls back to the role home for an unsafe or public target %s',
    (target) => expect(getPostLoginDestination('methodologist', target)).toBe('/dashboard'),
  );

  it('preserves the catalog selection while restricting the back link to that catalog', () => {
    const catalog = '/documents?q=QA+191&status=ready';
    const page = new URL(withWorkspaceReturn('/documents/document/editorial-review', catalog), 'https://app.kml.kz');
    expect(workspaceReturnHref(page.searchParams.get('return_to'), '/documents')).toBe(catalog);
    expect(workspaceReturnHref('/courses?q=QA+191', '/documents')).toBe('/documents');
  });
  it('routes protected platform pages to the dedicated superadmin login', () => {
    expect(getAuthenticationEntry('/admin/super')).toBe('/superadmin/login');
    expect(getAuthenticationEntry('/admin/super/tenants')).toBe('/superadmin/login');
    expect(getAuthenticationEntry('/admin/providers')).toBe('/superadmin/login');
    expect(getAuthenticationEntry('/dashboard')).toBe('/login');

    expect(getAuthRedirect({
      initialized: true,
      accessToken: null,
      role: null,
      pathname: '/admin/super/tenants',
    })).toBe('/superadmin/login');
  });

  it('waits while restore is pending', () => {
    expect(getAuthRedirect({
      initialized: false,
      accessToken: null,
      role: null,
      pathname: '/courses',
    })).toBeNull();
  });

  it('redirects to login after a failed restore instead of leaving a protected layout pending', () => {
    expect(getAuthRedirect({
      initialized: true,
      accessToken: null,
      role: null,
      pathname: '/dashboard',
    })).toBe('/login');
  });

  it('redirects an authenticated user to the active-role home when the route is disallowed', () => {
    expect(getAuthRedirect({
      initialized: true,
      accessToken: 'access-token',
      role: 'admin',
      pathname: '/dashboard',
    })).toBe('/admin');
  });

  it.each([
    ['admin', null],
    ['methodologist', null],
    ['student', '/student'],
    ['superadmin', '/admin/super'],
  ] as const)('uses the shared training-log policy for direct routes: %s', (role, expected) => {
    expect(getAuthRedirect({
      initialized: true,
      accessToken: 'access-token',
      role,
      pathname: '/training-log',
    })).toBe(expected);
  });
});

describe('navigation active state', () => {
  it('allows contextual reviewer details only for the canonical methodologist role', () => {
    for (const role of ['admin', 'student', 'superadmin', 'org_admin', 'teacher']) {
      expect(canAccessRoute(role, '/course-review-requests/review-1')).toBe(false);
    }
    expect(canAccessRoute('methodologist', '/course-review-requests/review-1')).toBe(true);
    expect(canAccessRoute('methodologist', '/course-review-requestsuffix/review-1')).toBe(false);
  });
  it('keeps the canonical staff item active across its URL-backed tabs', () => {
    expect(isNavigationItemActive(
      '/staff',
      '/staff',
      new URLSearchParams('tab=structure'),
    )).toBe(true);
    expect(isNavigationItemActive(
      '/staff',
      '/staff',
      new URLSearchParams('tab=import'),
    )).toBe(true);
  });

  it.each(['/courses/course-1', '/positions/position-1', '/cohorts/cohort-1', '/learning-paths/path-1', '/quizzes/quiz-1'])('keeps resource family active for nested detail %s', (pathname) => {
    const family = pathname.split('/').slice(0, 2).join('/');
    expect(isNavigationItemActive(family, pathname, new URLSearchParams())).toBe(true);
    expect(isNavigationItemActive(`${family}-other`, pathname, new URLSearchParams())).toBe(false);
  });

  it('keeps nested platform admin routes active without broadening the prefix boundary', () => {
    expect(isNavigationItemActive('/admin/super', '/admin/super/tenants/tenant-1', new URLSearchParams())).toBe(true);
    expect(isNavigationItemActive('/admin/super', '/admin/supervisor/tenant-1', new URLSearchParams())).toBe(false);
  });

  it('does not broaden overview routes or ignore query-specific links', () => {
    expect(isNavigationItemActive('/dashboard', '/dashboard/detail', new URLSearchParams())).toBe(false);
    expect(isNavigationItemActive('/staff?tab=structure', '/staff', new URLSearchParams('tab=import'))).toBe(false);
  });
});
