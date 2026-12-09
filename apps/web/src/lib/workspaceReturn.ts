const INTERNAL_ORIGIN = 'https://workspace.invalid';

export function parseWorkspacePath(value: string | null | undefined): URL | null {
  if (!value?.startsWith('/') || value.startsWith('//') || /[\\\u0000-\u0020\u007f]/.test(value)) return null;
  const path = new URL(value, INTERNAL_ORIGIN);
  if (path.origin !== INTERNAL_ORIGIN || /%(?:2f|5c)/i.test(path.pathname)) return null;
  return path;
}

export function workspaceReturnHref(value: string | null | undefined, fallback: string): string {
  const path = parseWorkspacePath(value);
  return path?.pathname === fallback ? path.pathname + path.search + path.hash : fallback;
}

export function withWorkspaceReturn(href: string, returnTo: string | null | undefined): string {
  if (!returnTo) return href;
  const path = new URL(href, INTERNAL_ORIGIN);
  path.searchParams.set('return_to', returnTo);
  return path.pathname + path.search + path.hash;
}
