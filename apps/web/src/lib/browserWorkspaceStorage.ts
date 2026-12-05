export function browserWorkspaceKey(
  purpose: string,
  actor: { tenant_id?: string | null; user_id?: string | null } | null,
  item = '',
): string | null {
  if (!actor?.tenant_id || !actor.user_id) return null;
  return 'kamilya:workspace:v1:' + JSON.stringify([purpose, actor.tenant_id, actor.user_id, item]);
}

export function readWorkspaceValue(key: string | null): unknown {
  if (!key) return null;
  try {
    return JSON.parse(window.localStorage.getItem(key) ?? 'null');
  } catch {
    return null;
  }
}

export function writeWorkspaceValue(key: string | null, value: object | null): void {
  if (!key) return;
  try {
    if (value === null) window.localStorage.removeItem(key);
    else window.localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // The open workspace remains usable when browser storage is unavailable.
  }
}
