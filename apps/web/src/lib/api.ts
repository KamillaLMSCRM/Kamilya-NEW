import axios, { AxiosError, CanceledError, InternalAxiosRequestConfig } from 'axios';
import {
  getAccessToken,
  clearStoredAuth,
  forceRefreshAndStoreSession,
  getAuthSessionEpoch,
  getCurrentUser,
} from '@/lib/auth';
import { getLoginHref } from '@/lib/rolePolicy';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  withCredentials: true,  // send httpOnly refresh cookie with every request
});

/** Explicit ordinary-account review calls may use normal session refresh.
 * Capability-only review calls never inherit an account session.
 */
export interface ReviewerAccountConfig {
  reviewerAccountSession?: boolean;
  reviewerAccountEpoch?: number;
  reviewerAccountIdentity?: string;
}

function isReviewerAccountRequest(config?: ReviewerAccountConfig): boolean {
  return config?.reviewerAccountSession === true;
}

function reviewerAccountIdentity(): string | null {
  const user = getCurrentUser();
  return user?.role === 'methodologist'
    ? JSON.stringify([user.user_id, user.tenant_id, user.role]) : null;
}

function requireCurrentReviewerSession(config: ReviewerAccountConfig, initialize = false): void {
  const identity = reviewerAccountIdentity();
  if (initialize && config.reviewerAccountEpoch === undefined && identity) {
    config.reviewerAccountEpoch = getAuthSessionEpoch();
    config.reviewerAccountIdentity = identity;
  }
  if (!identity || config.reviewerAccountEpoch !== getAuthSessionEpoch()
    || config.reviewerAccountIdentity !== identity) throw new CanceledError('Reviewer account session changed');
}

api.interceptors.request.use((config) => {
  const reviewerConfig = config as InternalAxiosRequestConfig & ReviewerAccountConfig;
  if (isReviewerAccountRequest(reviewerConfig)) requireCurrentReviewerSession(reviewerConfig, true);
  const reviewAccess = isReviewAccessRequest(config.url);
  const scopedReview = isScopedReviewRequest(config.url);
  if (reviewAccess) {
    if (config.headers) delete config.headers.Authorization;
    return config;
  }
  if (scopedReview && !isReviewerAccountRequest(config as InternalAxiosRequestConfig & ReviewerAccountConfig)) {
    // reviewConfig supplies the capability explicitly; never replace it with
    // the signed-in learner/admin token and never inject that token by default.
    const explicitAuthorization = config.headers?.get?.('Authorization') ?? config.headers?.Authorization;
    if (!explicitAuthorization && config.headers) delete config.headers.Authorization;
    return config;
  }
  if (config.method === 'get' && config.url === '/v1/users/me' && getCurrentUser()?.impersonated_by) {
    throw new CanceledError('Profile request skipped during tenant preview');
  }
  const token = getAccessToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function isPublicAuthenticationRequest(url?: string): boolean {
  if (!url) return false;
  const normalized = url.toLowerCase();
  return normalized.includes('/auth/')
    || normalized.includes('/v1/invitations/')
    || (normalized.includes('/v1/kiosks/') && normalized.endsWith('/identify'));
}

/** Review capabilities must stay on their purpose-bound endpoints. */
export function isReviewAccessRequest(url?: string): boolean {
  return typeof url === 'string' && url.toLowerCase().includes('/v1/course-review-access/');
}

export function isScopedReviewRequest(url?: string): boolean {
  if (typeof url !== 'string') return false;
  const normalized = url.toLowerCase();
  return normalized.includes('/v1/course-review-requests')
    || normalized.includes('/v1/course-review-attempts')
    || /\/v1\/course-approval-requests\/[^/]+\/attempts(?:$|[?#])/.test(normalized);
}

api.interceptors.response.use(
  (res) => {
    const reviewerConfig = res.config as InternalAxiosRequestConfig & ReviewerAccountConfig;
    if (isReviewerAccountRequest(reviewerConfig)) requireCurrentReviewerSession(reviewerConfig);
    return res;
  },
  async (err: AxiosError) => {
    const status = err.response?.status;
    const original = err.config as (InternalAxiosRequestConfig & { _retried?: boolean }) | undefined;
    const reviewerConfig = original as (InternalAxiosRequestConfig & ReviewerAccountConfig) | undefined;
    if (isReviewerAccountRequest(reviewerConfig)) requireCurrentReviewerSession(reviewerConfig!);

    // Refresh-on-401: any 401 from a real API call (not the refresh endpoint
    // itself) means the access token expired or was never sent. Try to
    // mint a new one via the httpOnly refresh cookie. If that succeeds,
    // retry the original request. If it fails, log the user out.
    //
    // This is the fix for the 2026-06-29 login-bounce bug where the
    // dashboard's first /api/v1/courses call returned 401 (no cookie /
    // no token) and the OLD interceptor immediately redirected to /login
    // without ever attempting to refresh the session.
    const reviewRequest = isReviewAccessRequest(original?.url)
      || (isScopedReviewRequest(original?.url) && !isReviewerAccountRequest(original as (InternalAxiosRequestConfig & ReviewerAccountConfig) | undefined));
    if (status === 401 && original && !original._retried && !reviewRequest) {
      const isPublicAuthEndpoint = isPublicAuthenticationRequest(original.url);
      if (!isPublicAuthEndpoint) {
        original._retried = true;
        const ok = await forceRefreshAndStoreSession();
        if (isReviewerAccountRequest(reviewerConfig)) requireCurrentReviewerSession(reviewerConfig!);
        if (ok) {
          // Replay the original request with the fresh token.
          const token = getAccessToken();
          if (token) {
            original.headers = original.headers ?? ({} as any);
            (original.headers as any).Authorization = `Bearer ${token}`;
          }
          try {
            return await api(original);
          } catch (retryError) {
            // A replacement session must never be logged out by the old
            // request, nor may its cancellation become an auth-failure redirect.
            if (isReviewerAccountRequest(reviewerConfig)) requireCurrentReviewerSession(reviewerConfig!);
            if (axios.isCancel(retryError)) throw retryError;
            // Fall through to the redirect-on-auth-failure branch below.
          }
        }
      }
    }

    if (status === 401 && !isPublicAuthenticationRequest(original?.url) && !reviewRequest) {
      clearStoredAuth();
      if (typeof window !== 'undefined') {
        const { pathname, search, hash } = window.location;
        window.location.href = getLoginHref(pathname + search + hash);
      }
    }
    // Demo sandbox limits — surface a global event so DemoLimitProvider
    // can pop the friendly modal regardless of which component fired
    // the request.
    if (
      status === 403 &&
      err.response?.data &&
      (err.response.data as any).detail?.code === 'demo_limit_exceeded'
    ) {
      if (typeof window !== 'undefined') {
        window.dispatchEvent(
          new CustomEvent('demo_limit', { detail: (err.response.data as any).detail })
        );
      }
    }
    return Promise.reject(err);
  },
);

export default api;
