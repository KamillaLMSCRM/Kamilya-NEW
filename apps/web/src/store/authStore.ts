import { create } from 'zustand';
import {
  AuthUser,
  getAccessToken,
  getCurrentUser,
  getAuthSessionEpoch,
  setAuth as setAuthMemory,
  clearAuth as clearAuthMemory,
  restoreSession,
  logout as logoutRequest,
  exitImpersonation as exitImpersonationRequest,
  subscribeAuth,
  switchRole as switchRoleRequest,
} from '@/lib/auth';
import { SessionRefreshRateLimitError } from '@/lib/authRefreshCoordinator';

interface AuthStore {
  accessToken: string | null;
  user: AuthUser | null;
  sessionEpoch: number;
  /** True once we've attempted to restore the session from the refresh cookie. */
  initialized: boolean;
  restoreRetryAt: number | null;
  /** Initialize from the refresh cookie (call once on app mount). */
  initialize: () => Promise<void>;
  /** Set access token + user (called after successful login). */
  login: (accessToken: string, user: AuthUser) => void;
  /** Logout — clears in-memory state and tells server to blacklist the refresh cookie. */
  logout: () => Promise<void>;
  /** Leave a tenant preview and restore the existing platform session. */
  exitImpersonation: () => Promise<AuthUser>;
  /** Manually set user (e.g. after profile update). */
  setUser: (user: AuthUser) => void;
  /** Switch to another server-assigned role and rotate the session tokens. */
  switchRole: (role: string) => Promise<AuthUser>;
}

// Initial state mirrors in-memory store (so SSR + first paint show correct state).
const initialState = {
  accessToken: typeof window === 'undefined' ? null : getAccessToken(),
  user: typeof window === 'undefined' ? null : getCurrentUser(),
  sessionEpoch: getAuthSessionEpoch(),
  initialized: false,
  restoreRetryAt: null,
};

export const useAuthStore = create<AuthStore>((set) => {
  let retryTimer: ReturnType<typeof setTimeout> | undefined;

  // Subscribe to in-memory auth changes so the Zustand store stays in sync
  // with anything that calls setAuth/clearAuth directly (e.g. refresh logic).
  subscribeAuth(({ accessToken, user }) => {
    set({ accessToken, user, sessionEpoch: getAuthSessionEpoch() });
  });

  return {
    ...initialState,

    initialize: async () => {
      const { initialized, restoreRetryAt } = get();
      if (initialized || (restoreRetryAt !== null && Date.now() < restoreRetryAt)) return;
      try {
        await restoreSession();
      } catch (error) {
        if (!(error instanceof SessionRefreshRateLimitError)) throw error;
        if (get().initialized) return;
        clearTimeout(retryTimer);
        set({ restoreRetryAt: error.retryAt });
        retryTimer = setTimeout(() => void get().initialize(), Math.max(0, error.retryAt - Date.now()));
        return;
      }
      set({
        accessToken: getAccessToken(),
        user: getCurrentUser(),
        initialized: true,
        restoreRetryAt: null,
      });
    },

    login: (accessToken, user) => {
      clearTimeout(retryTimer);
      setAuthMemory(accessToken, user);
      // Force-initialize the store so any Layout/guard useEffects that
      // wait for `initialized === true` unblock immediately after a
      // successful login, instead of racing against the in-flight
      // /auth/refresh call inside initialize().
      set({ accessToken, user, initialized: true, restoreRetryAt: null });
    },

    logout: async () => {
      clearTimeout(retryTimer);
      clearAuthMemory();
      set({ accessToken: null, user: null, initialized: true, restoreRetryAt: null });
      await logoutRequest();
      set({ accessToken: null, user: null, initialized: true });
    },

    exitImpersonation: async () => {
      const platformUser = await exitImpersonationRequest();
      set({
        accessToken: getAccessToken(),
        user: platformUser,
        initialized: true,
      });
      return platformUser;
    },

    setUser: (user) => {
      set({ user });
      // Also update the underlying memory store so getCurrentUser() is consistent.
      const token = getAccessToken();
      if (token) {
        setAuthMemory(token, user);
      }
    },

    switchRole: async (role) => {
      const user = await switchRoleRequest(role);
      set({ accessToken: getAccessToken(), user, initialized: true });
      return user;
    },
  };
});

// Helper for components that need to call get() without subscribing.
function get() {
  return useAuthStore.getState();
}
