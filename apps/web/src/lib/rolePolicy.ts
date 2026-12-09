import {
  APP_ROLES,
  ROLE_HOMES,
  canAccessRegisteredRoute,
  isAppRole,
} from '@/lib/routeRegistry';
import { parseWorkspacePath, withWorkspaceReturn } from '@/lib/workspaceReturn';

export { APP_ROLES, isAppRole };
export type { AppRole } from '@/lib/routeRegistry';

export interface AuthRedirectInput {
  initialized: boolean;
  accessToken: string | null;
  role: string | null | undefined;
  pathname: string;
}

export function getRoleHome(role: string | null | undefined): string {
  return isAppRole(role) ? ROLE_HOMES[role] : '/login';
}

export function getRoutePath(route: string): string {
  return new URL(route, 'http://localhost').pathname;
}

export function canAccessRoute(role: string | null | undefined, route: string): boolean {
  if (!isAppRole(role)) return false;
  const pathname = getRoutePath(route);
  return canAccessRegisteredRoute(role, pathname);
}

export function getAuthenticationEntry(pathname: string): string {
  return pathname.startsWith('/admin/super') || pathname.startsWith('/admin/providers')
    ? '/superadmin/login'
    : '/login';
}

export function getLoginHref(destination: string): string {
  const target = parseWorkspacePath(destination);
  const entry = getAuthenticationEntry(target?.pathname ?? '');
  if (!target || !APP_ROLES.some((role) => canAccessRegisteredRoute(role, target.pathname))) return entry;
  return withWorkspaceReturn(entry, target.pathname + target.search + target.hash);
}

export function getPostLoginDestination(role: string | null | undefined, value: string | null): string {
  const target = parseWorkspacePath(value);
  if (!target || !canAccessRoute(role, target.pathname)) return getRoleHome(role);
  return target.pathname + target.search + target.hash;
}

export function getAuthRedirect({ initialized, accessToken, role, pathname }: AuthRedirectInput): string | null {
  if (!initialized) return null;
  if (!accessToken || !isAppRole(role)) return getAuthenticationEntry(pathname);
  return canAccessRoute(role, pathname) ? null : getRoleHome(role);
}

const RESOURCE_FAMILY_PREFIXES = new Set(['/courses', '/positions', '/cohorts', '/learning-paths', '/quizzes']);

export function isNavigationItemActive(
  href: string,
  pathname: string,
  searchParams: Pick<URLSearchParams, 'get'>,
): boolean {
  const target = new URL(href, 'http://localhost');
  const targetPath = target.pathname;

  if (pathname !== targetPath) {
    const segmentCount = targetPath.split('/').filter(Boolean).length;
    const allowsNestedDescendants = segmentCount > 1 || RESOURCE_FAMILY_PREFIXES.has(targetPath);
    return allowsNestedDescendants && pathname.startsWith(`${targetPath}/`);
  }

  for (const [key, value] of target.searchParams) {
    if (searchParams.get(key) !== value) return false;
  }

  return true;
}
