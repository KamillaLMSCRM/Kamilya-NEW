import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  CAPABILITIES,
  ROLE_CAPABILITIES,
  ROUTES,
  canAccessRegisteredRoute,
  getNavigationRoutes,
  hasCapability,
  isPublicRoute,
} from '@/lib/routeRegistry';

describe('route and capability registry', () => {
  it('keeps recording settings reachable from the editor for authorized roles', () => {
    const path = '/proctoring/settings/quiz-1';
    for (const role of ['methodologist', 'admin', 'superadmin']) {
      expect(canAccessRegisteredRoute(role, path)).toBe(true);
    }
    expect(canAccessRegisteredRoute('student', path)).toBe(false);
    expect(isPublicRoute(path)).toBe(false);
  });

  afterEach(() => vi.unstubAllEnvs());

  it('uses the same explicit workbench flag and active role for both navigation surfaces and direct access', () => {
    const pathname = '/methodologist-workbench';
    const roles = ['methodologist', 'admin', 'student', 'superadmin'] as const;
    for (const value of ['true', 'false', '', '1', 'TRUE', undefined]) {
      vi.stubEnv('NEXT_PUBLIC_METHODOLOGIST_WORKBENCH_ENABLED', value);
      for (const role of roles) {
        const expected = value === 'true' && role === 'methodologist';
        expect(canAccessRegisteredRoute(role, pathname)).toBe(expected);
        for (const surface of ['sidebar', 'commandPalette'] as const) {
          expect(getNavigationRoutes(role, surface).some((route) => route.href === pathname)).toBe(expected);
        }
      }
      expect(isPublicRoute(pathname)).toBe(false);
      expect(canAccessRegisteredRoute('methodologist', '/assignments')).toBe(true);
    }
  });
  it('defines every product role against typed capabilities', () => {
      expect(Object.keys(ROLE_CAPABILITIES)).toEqual([
        'admin',
        'methodologist',
        'student',
      'superadmin',
    ]);
    expect(Object.values(ROLE_CAPABILITIES).flat().every((capability) => CAPABILITIES.includes(capability))).toBe(true);
  });

  it('keeps active working modes isolated instead of unioning assigned roles', () => {
    expect(hasCapability('student', 'manage_profile')).toBe(true);
    expect(hasCapability('admin', 'manage_content')).toBe(false);
    expect(hasCapability('admin', 'manage_learners')).toBe(false);
    expect(hasCapability('admin', 'view_training_log')).toBe(false);
    expect(hasCapability('methodologist', 'manage_content')).toBe(true);
    expect(hasCapability('methodologist', 'manage_learners')).toBe(true);
    expect(hasCapability('methodologist', 'view_training_log')).toBe(true);
    expect(hasCapability('methodologist', 'configure_tenant')).toBe(false);
  });

  it('keeps the canonical training log as read-only reporting for tenant admins', () => {
    expect(canAccessRegisteredRoute('methodologist', '/training-log')).toBe(true);
    expect(canAccessRegisteredRoute('admin', '/training-log')).toBe(true);
    expect(getNavigationRoutes('admin', 'sidebar').some((route) => route.id === 'training-log')).toBe(true);
    expect(canAccessRegisteredRoute('methodologist', '/mandatory-training')).toBe(true);
    expect(canAccessRegisteredRoute('admin', '/mandatory-training')).toBe(true);
    expect(canAccessRegisteredRoute('student', '/mandatory-training')).toBe(false);
  });

  it('exposes isolated candidate assessment only to the methodologist', () => {
    expect(canAccessRegisteredRoute('methodologist', '/candidate-assessments')).toBe(true);
    expect(canAccessRegisteredRoute('admin', '/candidate-assessments')).toBe(false);
    expect(canAccessRegisteredRoute('student', '/candidate-assessments')).toBe(false);
    expect(getNavigationRoutes('methodologist', 'sidebar').some((route) => route.id === 'candidate-assessments')).toBe(true);
  });

  it('opens a generation materials deep link only in the content-management role', () => {
    const materials = '/ai/jobs/123/materials';
    expect(canAccessRegisteredRoute('methodologist', materials)).toBe(true);
    expect(canAccessRegisteredRoute('admin', materials)).toBe(false);
    expect(canAccessRegisteredRoute('student', materials)).toBe(false);
    expect(isPublicRoute(materials)).toBe(false);
  });

  it('uses the same ordered registry for sidebar and command palette', () => {
    for (const role of Object.keys(ROLE_CAPABILITIES)) {
      const sidebar = getNavigationRoutes(role, 'sidebar').map(({ id }) => id);
      const commands = getNavigationRoutes(role, 'commandPalette').map(({ id }) => id);
      expect(commands).toEqual(sidebar);
    }
  });

  it('exposes only canonical navigation hrefs', () => {
    const hrefs = ROUTES.filter((route) => route.sidebar || route.commandPalette).map((route) => route.href);
    expect(hrefs).not.toContain('/admin/staff');
    expect(hrefs).not.toContain('/admin/invitations');
    expect(hrefs).not.toContain('/admin/training-log');
    expect(hrefs).not.toContain('/admin/quizzes/assign');
    expect(ROUTES.some((route) => route.id === 'quiz-assignments')).toBe(false);
    expect(hrefs).not.toContain('/quizzes?section=assignments');
  });

  it('makes confirmation procedures discoverable for methodologists without giving admins access', () => {
    const methodologistSidebar = getNavigationRoutes('methodologist', 'sidebar');
    const procedureRoute = methodologistSidebar.find((route) => route.id === 'training-procedures');

    expect(procedureRoute).toMatchObject({
      href: '/training-procedures',
      section: 'results',
      sidebar: true,
      commandPalette: true,
      capability: 'configure_training_procedures',
    });
    expect(getNavigationRoutes('admin', 'sidebar').some((route) => route.id === 'training-procedures')).toBe(false);
    expect(canAccessRegisteredRoute('methodologist', '/training-procedures')).toBe(true);
    expect(canAccessRegisteredRoute('admin', '/training-procedures')).toBe(false);
  });

  it('orders the methodologist workspace by HR tasks and keeps employees beside groups', () => {
    const routes = getNavigationRoutes('methodologist', 'sidebar');

    expect(routes.map(({ id }) => id)).toEqual([
      'methodologist-dashboard',
      'documents',
      'ai-generation',
      'courses',
      'quizzes',
      'learning-paths-manage',
      'course-assignments',
      'proctoring-review',
      'learning-cycles',
      'staff',
      'positions',
      'cohorts',
      'candidate-assessments',
      'mandatory-training',
      'training-log',
      'training-procedures',
      'training-retention',
    ]);
    expect(routes.find(({ id }) => id === 'staff')?.section).toBe('workforce');
    expect(routes.find(({ id }) => id === 'staff')?.href).toBe('/staff');
    expect(routes.find(({ id }) => id === 'cohorts')?.section).toBe('workforce');
    expect(routes.find(({ id }) => id === 'positions')?.parentId).toBe('staff');
    expect(routes.find(({ id }) => id === 'cohorts')?.parentId).toBe('staff');
    expect(routes.find(({ id }) => id === 'learning-cycles')?.href).toBe('/learning-cycles');
    expect(canAccessRegisteredRoute('methodologist', '/learning-cycles')).toBe(true);
    expect(canAccessRegisteredRoute('student', '/learning-cycles')).toBe(false);
    expect(routes.find(({ id }) => id === 'candidate-assessments')?.parentId).toBe('staff');
    expect(routes.findIndex(({ id }) => id === 'positions'))
      .toBe(routes.findIndex(({ id }) => id === 'staff') + 1);
    expect(routes.findIndex(({ id }) => id === 'cohorts'))
      .toBe(routes.findIndex(({ id }) => id === 'positions') + 1);
    expect(routes.findIndex(({ id }) => id === 'candidate-assessments'))
      .toBe(routes.findIndex(({ id }) => id === 'cohorts') + 1);
  });

  it('keeps contextual workforce tools out of global navigation', () => {
    const routes = getNavigationRoutes('methodologist', 'sidebar');
    expect(routes[0].href).toBe('/dashboard');
    const hiddenContextualRoutes = [
      'competencies',
      'training-rules',
      'invitations',
    ];
    expect(routes.map(({ id }) => id)).not.toEqual(expect.arrayContaining(hiddenContextualRoutes));
    expect(getNavigationRoutes('methodologist', 'commandPalette').map(({ id }) => id))
      .not.toEqual(expect.arrayContaining(hiddenContextualRoutes));
    expect(getNavigationRoutes('admin', 'sidebar').some(({ id }) => id === 'invitations')).toBe(false);
  });

  it('keeps hidden contextual routes reachable through their capabilities', () => {
    const contextualRoutes = [
      ['competencies', '/competencies'],
      ['training-rules', '/training-rules'],
      ['invitations', '/invitations'],
      ['course-assignments', '/assignments'],
    ] as const;

    for (const [, pathname] of contextualRoutes) {
      expect(canAccessRegisteredRoute('methodologist', pathname)).toBe(true);
    }
    expect(canAccessRegisteredRoute('admin', '/assignments')).toBe(false);
    expect(canAccessRegisteredRoute('student', '/assignments')).toBe(false);
  });

  it('exposes a common profile to every authenticated working mode', () => {
    for (const role of ['admin', 'methodologist', 'student']) {
      expect(canAccessRegisteredRoute(role, '/profile')).toBe(true);
    }
    expect(canAccessRegisteredRoute('superadmin', '/profile')).toBe(true);
    expect(canAccessRegisteredRoute('admin', '/settings')).toBe(true);
    expect(canAccessRegisteredRoute('methodologist', '/settings')).toBe(false);
  });

  it('keeps unfinished communication modules routable but out of navigation', () => {
    const sidebar = getNavigationRoutes('methodologist', 'sidebar').map(({ id }) => id);
    const commands = getNavigationRoutes('methodologist', 'commandPalette').map(({ id }) => id);

    expect(sidebar).not.toContain('surveys-manage');
    expect(sidebar).not.toContain('announcements');
    expect(commands).not.toContain('surveys-manage');
    expect(commands).not.toContain('announcements');
    expect(canAccessRegisteredRoute('methodologist', '/surveys')).toBe(true);
    expect(canAccessRegisteredRoute('methodologist', '/announcements')).toBe(true);
    expect(canAccessRegisteredRoute('student', '/surveys')).toBe(true);
  });

  it('recognizes the bounded public verification and temporary-access surfaces', () => {
    expect(isPublicRoute('/verify/certificate')).toBe(true);
    expect(isPublicRoute('/verify/certificate/KML-2026-123456')).toBe(true);
    expect(isPublicRoute('/access/opaque-token')).toBe(true);
    expect(isPublicRoute('/candidate-assessment/opaque-token')).toBe(true);
    expect(isPublicRoute('/legal/privacy')).toBe(true);
    expect(isPublicRoute('/legal/terms/kk')).toBe(true);
    expect(isPublicRoute('/candidate-assessments')).toBe(false);
    expect(isPublicRoute('/certificates')).toBe(false);
    expect(isPublicRoute('/admin/certificates/settings')).toBe(false);
  });

  it('keeps position qualification cards on the methodologist surface', () => {
    const cardPath = '/positions/420155dd-d2e3-43f1-ab16-108d8e5e4901';

      expect(canAccessRegisteredRoute('methodologist', cardPath)).toBe(true);
      expect(canAccessRegisteredRoute('admin', cardPath)).toBe(false);
    });
});
