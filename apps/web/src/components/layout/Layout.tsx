'use client';

import { useEffect, useRef, useState, createContext, useContext } from 'react';
import { usePathname, useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuthStore } from '@/store/authStore';
import { useT } from '@/i18n/useT';
import Sidebar from './Sidebar';
import TopBar from './TopBar';
import CommandPalette from '@/components/CommandPalette';
import { api } from '@/lib/api';
import { toast } from '@/components/ui/Toast';
import { DemoLimitProvider } from '@/components/demo/DemoLimitProvider';
import { DemoBanner } from '@/components/demo/DemoBanner';
import { getAuthRedirect, getLoginHref } from '@/lib/rolePolicy';
import { getSessionExpiryMs, startSessionDeadlineGuard } from '@/lib/sessionDeadline';
import { getAccessToken, getCurrentUser } from '@/lib/auth';
import { isFocusedLearnerRoute } from '@/features/learner-workspace/copy';

const SidebarContext = createContext({ collapsed: false });

export function useSidebarCollapsed() {
  return useContext(SidebarContext);
}

export default function Layout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { t } = useT();
  const { user, accessToken, initialized, initialize, logout, restoreRetryAt } = useAuthStore();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const focusedLearning = isFocusedLearnerRoute(user?.role, pathname || '');
  // Track active generation to surface a toast when it finishes (so a user
  // who navigated away still gets notified). The /ai/generate page itself
  // owns its own progress UI; we don't render anything visible at the
  // Layout level.
  const lastNotifiedJobRef = useRef<string | null>(null);

  useEffect(() => {
    initialize();
  }, [initialize]);

  const authRedirect = getAuthRedirect({
    initialized,
    accessToken,
    role: user?.role,
    pathname,
  });

  useEffect(() => {
    if (!authRedirect) return;
    const { pathname, search, hash } = window.location;
    router.replace(accessToken ? authRedirect : getLoginHref(pathname + search + hash));
  }, [accessToken, authRedirect, router]);

  useEffect(() => {
    if (!initialized || !accessToken) return;

    const expireSession = () => {
      // A callback already queued by the browser must never clear a newer
      // login or role-switch token installed after this effect was created.
      if (getAccessToken() !== accessToken) return;
      void logout();
    };
    const revalidate = async () => {
      // A preview actor is not a persisted tenant user. Its profile is
      // intentionally forbidden; absolute expiry and API 401 checks still apply.
      if (getAccessToken() !== accessToken || getCurrentUser()?.impersonated_by) return;
      try {
        await api.get('/v1/users/me');
      } catch {
        // 401 is handled centrally by the API interceptor. A network outage
        // must not erase a still-valid local session.
      }
    };
    const stopGuard = startSessionDeadlineGuard({
      accessToken,
      onExpired: expireSession,
      revalidateLegacySession: revalidate,
    });
    const checkOnReturn = () => {
      if (document.visibilityState !== 'visible') return;
      const deadline = getSessionExpiryMs(accessToken);
      if (deadline !== null && Date.now() >= deadline) expireSession();
      else void revalidate();
    };
    window.addEventListener('focus', checkOnReturn);
    document.addEventListener('visibilitychange', checkOnReturn);
    return () => {
      stopGuard();
      window.removeEventListener('focus', checkOnReturn);
      document.removeEventListener('visibilitychange', checkOnReturn);
    };
  }, [accessToken, initialized, logout, user?.impersonated_by]);

  useEffect(() => {
    function handleKeyDown(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key === 'b') {
        e.preventDefault();
        setCollapsed((c) => !c);
      }
    }
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  // Poll active generation job from localStorage — survives SPA navigation.
  // The /ai/generate page owns the progress UI; here we only fire a toast
  // notification when a job transitions to a terminal state so the user
  // who navigated away still learns the outcome.
  // IMPORTANT: do NOT remove the job id on transient network errors; the
  // Celery worker keeps running on the backend. Only drop when the backend
  // confirms terminal state or returns 404.
  useEffect(() => {
    const checkActiveJob = async () => {
      const jobId = localStorage.getItem('ai_active_job_id');
      if (!jobId) return;
      try {
        const res = await api.get(`/v1/ai/jobs/${jobId}`);
        const status = res.data.status;
        if (status === 'completed' || status === 'failed' || status === 'cancelled') {
          // Notify once per job id, only if we hadn't already.
          if (lastNotifiedJobRef.current !== jobId) {
            lastNotifiedJobRef.current = jobId;
            if (status === 'completed') {
              toast.success(t('toast.generationComplete' as any));
            } else if (status === 'failed') {
              toast.error(t('toast.generationFailed' as any));
            } else {
              toast.warning(t('toast.generationCancelled' as any));
            }
          }
          localStorage.removeItem('ai_active_job_id');
        }
      } catch (err: any) {
        // Transient error — keep the job id; the /ai/generate page will
        // pick it back up via restoreActiveJob() when the user returns.
        if (err?.response?.status === 404) {
          localStorage.removeItem('ai_active_job_id');
          lastNotifiedJobRef.current = jobId;
        }
      }
    };
    checkActiveJob();
    const interval = setInterval(checkActiveJob, 10000);
    return () => clearInterval(interval);
  }, [t]);

  if (!initialized || !accessToken || !user || authRedirect) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="flex flex-col items-center gap-3 px-4 text-center" role="status">
          <div
            className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent"
            aria-label={t('common.loading')}
          />
          <p className="text-muted-foreground text-sm">
            {restoreRetryAt ? t('auth.sessionRestoreDelayed') : t('common.loading')}
          </p>
        </div>
      </div>
    );
  }

  return (
    <DemoLimitProvider>
      <SidebarContext.Provider value={{ collapsed }}>
        <div data-app-workspace="v1" data-methodologist-workspace={user?.role === 'methodologist' ? 'true' : undefined} className="app-workspace min-h-screen bg-background text-foreground">
          {(!focusedLearning || mobileSidebarOpen) && <Sidebar
            collapsed={collapsed}
            mobileOpen={mobileSidebarOpen}
            onToggle={() => setCollapsed((c) => !c)}
            onClose={() => setMobileSidebarOpen(false)}
          />}
          {mobileSidebarOpen && (
            <button
              type="button"
              className="fixed inset-0 z-20 bg-black/30 md:hidden"
              aria-label={t('sidebar.close')}
              onClick={() => setMobileSidebarOpen(false)}
            />
          )}
          <CommandPalette />
          <main
            id="main-content"
            tabIndex={-1}
            className={focusedLearning ? 'min-h-screen min-w-0' : 'app-shell-main'}
            data-learning-focused={focusedLearning ? 'true' : 'false'}
            data-sidebar-collapsed={collapsed ? 'true' : 'false'}
          >
            <DemoBanner />
            <TopBar onMenuClick={() => setMobileSidebarOpen(true)} />
            {focusedLearning && (
              <nav aria-label={t('student.enrolledCourses')} className="border-b border-border bg-card px-4 py-2 md:px-6">
                <Link href="/my-courses" className="inline-flex min-h-10 items-center gap-2 rounded-md px-2 text-sm font-medium text-primary hover:bg-primary/5 focus-visible:outline focus-visible:outline-2 focus-visible:outline-primary">
                  <span aria-hidden="true">←</span>{t('student.enrolledCourses')}
                </Link>
              </nav>
            )}
             <div className={focusedLearning ? '' : 'workspace-content mx-auto w-full max-w-[1600px] px-4 py-7 md:px-8 md:py-8 xl:px-10'}>{children}</div>
          </main>
        </div>
      </SidebarContext.Provider>
    </DemoLimitProvider>
  );
}
