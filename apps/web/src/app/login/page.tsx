'use client';

import { FormEvent, KeyboardEvent, useCallback, useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { ChevronRight, Copy, KeyRound, Mail, MessageCircle, RefreshCw } from 'lucide-react';

import { PublicWorkspace, WorkspacePageHeader, WorkspacePanel } from '@/features/workspace-design';
import { getPublicWorkspaceCopy } from '@/features/workspace-design/publicCopy';
import { Button, Input } from '@/components/ui';
import { toast } from '@/components/ui/Toast';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/authStore';
import { getPostLoginDestination } from '@/lib/rolePolicy';
import { useT } from '@/i18n/useT';
import { useLocaleQuery } from '@/i18n/useLocaleQuery';
import { PublicLegalFooter } from '@/components/legal/PublicLegalFooter';
import { LanguageSwitcher } from '@/components/LanguageSwitcher';

type LoginMode = 'password' | 'email' | 'telegram';

export default function LoginPage() {
  useLocaleQuery();
  const router = useRouter();
  const { t, lang } = useT();
  const publicCopy = getPublicWorkspaceCopy(lang);
  const { login, accessToken } = useAuthStore();
  const [mode, setMode] = useState<LoginMode>('email');
  const [passwordEmail, setPasswordEmail] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [emailCode, setEmailCode] = useState('');
  const [emailCodeSent, setEmailCodeSent] = useState(false);
  const [telegramCode, setTelegramCode] = useState('');
  const [telegramEnabled, setTelegramEnabled] = useState(false);
  const [corporateEnabled, setCorporateEnabled] = useState(false);
  const [expiresAt, setExpiresAt] = useState(0);
  const [timeLeft, setTimeLeft] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setErrorState] = useState('');
  const [copied, setCopied] = useState(false);
  const pollingRef = useRef<NodeJS.Timeout | null>(null);
  const continueAfterLogin = useCallback((role: string | undefined) => {
    const next = new URLSearchParams(window.location.search).get('return_to');
    router.replace(getPostLoginDestination(role, next));
  }, [router]);

  const setError = useCallback((value: unknown) => {
    if (
      value &&
      typeof value === 'object' &&
      (value as { code?: string }).code === 'telegram_unavailable'
    ) {
      setErrorState(t('auth.telegramUnavailable'));
      return;
    }
    setErrorState(typeof value === 'string' ? value : t('auth.loginFailed'));
  }, [t]);

  useEffect(() => {
    if (accessToken) {
      continueAfterLogin(useAuthStore.getState().user?.role);
    }
  }, [accessToken, continueAfterLogin]);

  useEffect(() => {
    let mounted = true;
    api
      .get('/v1/auth/capabilities')
      .then((res) => {
        if (mounted) {
          setTelegramEnabled(res.data?.telegram_login_enabled === true);
          setCorporateEnabled(res.data?.corporate_login_enabled === true);
        }
      })
      .catch(() => {
        if (mounted) setTelegramEnabled(false);
      });
    return () => {
      mounted = false;
    };
  }, []);

  useEffect(() => {
    if (!telegramEnabled && mode === 'telegram') {
      setMode('email');
      setTelegramCode('');
      if (pollingRef.current) clearInterval(pollingRef.current);
    }
  }, [mode, telegramEnabled]);

  useEffect(() => {
    if (!expiresAt) return;
    const timer = setInterval(() => {
      const remaining = Math.max(0, expiresAt - Date.now() / 1000);
      if (remaining <= 0) {
        setTimeLeft(t('publicUi.login.codeExpired'));
        if (pollingRef.current) clearInterval(pollingRef.current);
        return;
      }
      const minutes = Math.floor(remaining / 60);
      const seconds = Math.floor(remaining % 60);
      setTimeLeft(`${minutes}:${seconds.toString().padStart(2, '0')}`);
    }, 1000);
    return () => clearInterval(timer);
  }, [expiresAt, t]);

  useEffect(() => {
    return () => {
      if (pollingRef.current) clearInterval(pollingRef.current);
    };
  }, []);

  const startTelegramPolling = useCallback((authCode: string) => {
    if (pollingRef.current) clearInterval(pollingRef.current);
    pollingRef.current = setInterval(async () => {
      try {
        const res = await api.post('/v1/auth/check-code', { code: authCode });
        if (res.data.verified && res.data.access_token) {
          if (pollingRef.current) clearInterval(pollingRef.current);
          login(res.data.access_token, res.data.user);
        }
      } catch (err: any) {
        if (err.response?.status === 429) {
          setError(t('publicUi.login.tooManyRequests'));
          if (pollingRef.current) clearInterval(pollingRef.current);
        }
      }
    }, 5000);
  }, [login, setError, t]);

  async function requestEmailCode(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    const normalizedEmail = email.trim().toLowerCase();
    if (!normalizedEmail || !normalizedEmail.includes('@')) {
      setError(t('publicUi.login.workEmailRequired'));
      return;
    }

    setLoading(true);
    try {
      const res = await api.post('/v1/auth/email/request-code', { email: normalizedEmail });
      setEmail(normalizedEmail);
      setEmailCodeSent(true);
      setExpiresAt(Date.now() / 1000 + (res.data.expires_in || 300));
      toast.success(t('publicUi.login.codeSentTitle'), { description: t('publicUi.login.codeSentDescription') });
    } catch (err: any) {
      const message = err?.response?.data?.detail || t('publicUi.login.sendCodeError');
      setError(message);
      toast.error(t('publicUi.login.signInErrorTitle'), { description: message });
    } finally {
      setLoading(false);
    }
  }

  async function loginWithPassword(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    const normalizedEmail = passwordEmail.trim().toLowerCase();
    if (!normalizedEmail || !normalizedEmail.includes('@') || password.length < 8) {
      setError(t('auth.invalidCredentials'));
      return;
    }

    setLoading(true);
    try {
      const res = await api.post('/v1/auth/login', {
        email: normalizedEmail,
        password,
      });
      if (!res.data.user) {
        throw new Error('Authenticated user payload is missing');
      }
      login(res.data.access_token, res.data.user);
    } catch (err: any) {
      const message =
        (typeof err?.response?.data?.detail === 'string' && err.response.data.detail) ||
        t('auth.invalidCredentials');
      setError(message);
      toast.error(t('auth.loginFailed'), { description: message });
    } finally {
      setLoading(false);
    }
  }

  async function verifyEmailCode(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    const normalizedCode = emailCode.trim();
    if (normalizedCode.length !== 6) {
      setError(t('publicUi.login.sixDigitCode'));
      return;
    }

    setLoading(true);
    try {
      const res = await api.post('/v1/auth/email/verify-code', {
        email: email.trim().toLowerCase(),
        code: normalizedCode,
      });
      login(res.data.access_token, res.data.user);
    } catch (err: any) {
      const message = err?.response?.data?.detail || t('publicUi.login.invalidCode');
      setError(message);
      toast.error(t('publicUi.login.signInErrorTitle'), { description: message });
    } finally {
      setLoading(false);
    }
  }

  async function generateTelegramCode() {
    setLoading(true);
    setError('');
    try {
      const res = await api.post('/v1/auth/generate-code');
      setTelegramCode(res.data.code);
      setExpiresAt(Date.now() / 1000 + res.data.expires_in);
      startTelegramPolling(res.data.code);
    } catch (err: any) {
      const details = err?.response?.data?.details;
      if (details?.code === 'telegram_unavailable') {
        setError(details);
        return;
      }
      setError(err?.response?.data?.detail || t('publicUi.login.generateCodeError'));
    } finally {
      setLoading(false);
    }
  }

  async function loginWithCorporateAccount() {
    setError('');
    setLoading(true);
    try {
      const binding = `${crypto.randomUUID()}-${crypto.randomUUID()}`;
      sessionStorage.setItem('kamilya_corporate_binding', binding);
      sessionStorage.setItem('kamilya_corporate_return_to', new URLSearchParams(window.location.search).get('return_to') ?? '');
      const response = await api.post('/v1/auth/corporate/start', { browser_binding: binding });
      window.location.assign(response.data.authorization_url);
    } catch {
      setError(t('auth.corporateLoginFailed'));
      setLoading(false);
    }
  }

  async function copyTelegramCode() {
    if (!telegramCode) return;
    await navigator.clipboard.writeText(telegramCode);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  function switchMode(nextMode: LoginMode) {
    setMode(nextMode);
    setError('');
    if (pollingRef.current) clearInterval(pollingRef.current);
  }

  const loginMethods: { id: LoginMode; label: string; icon: typeof Mail }[] = [
    { id: 'email', label: t('auth.emailCode'), icon: Mail },
    { id: 'password', label: t('auth.password'), icon: KeyRound },
  ];
  if (telegramEnabled) loginMethods.push({ id: 'telegram', label: 'Telegram', icon: MessageCircle });

  function navigateMethods(event: KeyboardEvent<HTMLButtonElement>, index: number) {
    const last = loginMethods.length - 1;
    let nextIndex: number;
    switch (event.key) {
      case 'ArrowLeft': nextIndex = index === 0 ? last : index - 1; break;
      case 'ArrowRight': nextIndex = index === last ? 0 : index + 1; break;
      case 'Home': nextIndex = 0; break;
      case 'End': nextIndex = last; break;
      default: return;
    }
    event.preventDefault();
    const next = loginMethods[nextIndex].id;
    if (next !== mode) switchMode(next);
    document.getElementById('login-tab-' + next)?.focus();
  }

  return (
    <PublicWorkspace id="login" actions={<LanguageSwitcher />}>
      <div className="grid min-w-0 items-start gap-8 py-3 lg:grid-cols-[minmax(0,1fr)_minmax(340px,440px)] lg:gap-14 lg:py-10">
        <div className="min-w-0 space-y-6 lg:sticky lg:top-12">
          <WorkspacePageHeader title={t('publicUi.login.title')} description={publicCopy.loginIntro} icon={<KeyRound />} />
          <div className="hidden max-w-lg rounded-2xl border border-border bg-card p-5 text-sm leading-7 text-muted-foreground lg:block">{publicCopy.loginHint}</div>
        </div>
        <WorkspacePanel title={t('publicUi.login.method')} bodyClassName="space-y-5">

        <div
          role="tablist"
          aria-label={t('publicUi.login.method')}
          className={`grid gap-1.5 rounded-xl border border-border bg-muted/50 p-1.5 ${telegramEnabled ? 'grid-cols-3' : 'grid-cols-2'}`}
        >
          {loginMethods.map(({ id, label, icon: Icon }, index) => (
            <button
              key={id}
              id={'login-tab-' + id}
              type="button"
              role="tab"
              aria-selected={mode === id}
              aria-controls={'login-panel-' + id}
              tabIndex={mode === id ? 0 : -1}
              onClick={() => { if (id !== mode) switchMode(id); }}
              onKeyDown={(event) => navigateMethods(event, index)}
              className={`inline-flex h-11 min-w-0 cursor-pointer items-center justify-center gap-2 rounded-md border px-1 text-sm font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 ${
                mode === id
                  ? 'border-primary bg-primary text-primary-foreground shadow-sm'
                  : 'border-border bg-background text-foreground shadow-sm hover:border-primary/50 hover:bg-primary/10'
              }`}
            >
              <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
              {label}
            </button>
          ))}
        </div>

        {loginMethods.filter(({ id }) => id !== mode).map(({ id }) => (
          <div key={id} id={'login-panel-' + id} role="tabpanel" aria-labelledby={'login-tab-' + id} hidden />
        ))}
        <div id={'login-panel-' + mode} role="tabpanel" aria-labelledby={'login-tab-' + mode}>
        {error && (
          <div className="mb-4 rounded-md bg-destructive/10 p-3 text-sm text-destructive" role="alert">
            {error}
          </div>
        )}

        {mode === 'password' ? (
          <form onSubmit={loginWithPassword} className="space-y-4">
            <div>
              <label htmlFor="password-login-email" className="mb-1 block text-sm font-medium">
                {t('auth.email')}
              </label>
              <Input
                id="password-login-email"
                type="email"
                value={passwordEmail}
                onChange={(event) => setPasswordEmail(event.target.value)}
                autoComplete="email"
                placeholder="hr@company.kz"
                required
              />
            </div>
            <div>
              <label htmlFor="password-login-password" className="mb-1 block text-sm font-medium">
                {t('auth.password')}
              </label>
              <Input
                id="password-login-password"
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                autoComplete="current-password"
                required
              />
              <p className="mt-1 text-xs text-muted-foreground">{t('auth.passwordLoginHint')}</p>
            </div>
            <Button type="submit" className="min-h-11 w-full md:min-h-10" disabled={loading}>
              {loading ? t('auth.loggingIn') : t('auth.loginButton')}
            </Button>
          </form>
        ) : mode === 'email' ? (
          <div className="space-y-5">
            {!emailCodeSent ? (
              <form onSubmit={requestEmailCode} className="space-y-4" autoComplete="off">
                <div>
                  <label htmlFor="email-login" className="mb-1 block text-sm font-medium">
                    {t('publicUi.login.workEmail')}
                  </label>
                  <Input
                    id="email-login"
                    name="email-otp"
                    type="email"
                    value={email}
                    onChange={(event) => setEmail(event.target.value)}
                    autoComplete="off"
                    placeholder="hr@company.kz"
                    required
                  />
                </div>
                <Button type="submit" className="min-h-11 w-full md:min-h-10" disabled={loading}>
                  {loading ? t('publicUi.login.sending') : t('publicUi.login.getCode')}
                </Button>
              </form>
            ) : (
              <form onSubmit={verifyEmailCode} className="space-y-4">
                <div>
                  <label htmlFor="email-code" className="mb-1 block text-sm font-medium">
                    {t('publicUi.login.codeFromEmail')}
                  </label>
                  <Input
                    id="email-code"
                    value={emailCode}
                    onChange={(event) => setEmailCode(event.target.value.replace(/\D/g, '').slice(0, 6))}
                    inputMode="numeric"
                    placeholder="123456"
                    autoComplete="one-time-code"
                    required
                  />
                  <p className="mt-1 text-xs text-muted-foreground">
                    {t('publicUi.login.sentTo', { email, time: timeLeft || '5:00' })}
                  </p>
                </div>
                <Button type="submit" className="min-h-11 w-full md:min-h-10" disabled={loading}>
                  {loading ? t('publicUi.login.checking') : t('publicUi.login.signIn')}
                </Button>
                <button
                  type="button"
                  onClick={() => {
                    setEmailCodeSent(false);
                    setEmailCode('');
                    setExpiresAt(0);
                  }}
                  className="w-full text-sm text-muted-foreground hover:text-foreground underline"
                >
                  {t('publicUi.login.changeEmail')}
                </button>
              </form>
            )}
          </div>
        ) : (
          <div className="space-y-6">
            {!telegramCode ? (
              <>
                <p className="rounded-md border border-border bg-muted/30 p-3 text-sm text-muted-foreground">
                  {t('auth.telegramPrerequisite')}
                </p>
                <Button type="button" className="w-full" onClick={generateTelegramCode} disabled={loading}>
                  {loading ? t('publicUi.login.generating') : t('publicUi.login.getTelegramCode')}
                </Button>
              </>
            ) : (
              <>
                <div className="text-center">
                  <p className="mb-3 text-sm text-muted-foreground">{t('publicUi.login.yourCode')}</p>
                  <div className="flex justify-center gap-2" role="img" aria-label={t('publicUi.login.codeAria', { code: telegramCode })}>
                    {telegramCode.split('').map((digit, index) => (
                      <div
                        key={`${digit}-${index}`}
                        className="flex h-14 w-12 items-center justify-center rounded-md border-2 border-primary/20 bg-primary/10 font-mono text-2xl font-bold text-primary"
                      >
                        {digit}
                      </div>
                    ))}
                  </div>
                  <button
                    type="button"
                    onClick={copyTelegramCode}
                    className="mt-3 inline-flex items-center gap-1.5 text-sm text-muted-foreground hover:text-primary"
                  >
                    <Copy className="h-4 w-4" aria-hidden="true" />
                    {copied ? t('publicUi.login.copied') : t('publicUi.login.copyCode')}
                  </button>
                </div>

                <div className="text-center text-sm text-muted-foreground">
                  {t('publicUi.login.codeValid')} <span className="font-medium">{timeLeft}</span>
                </div>

                <p className="rounded-md border border-border bg-muted/30 p-3 text-sm text-muted-foreground">
                  {t('auth.telegramInstructions')}
                </p>

                <div className="text-center">
                  <a
                    href="https://t.me/kamilla_lms_bot"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-2 rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90"
                  >
                    <MessageCircle className="h-5 w-5" aria-hidden="true" />
                    {t('publicUi.login.openBot')}
                    <ChevronRight className="h-4 w-4" aria-hidden="true" />
                  </a>
                </div>

                <button
                  type="button"
                  onClick={generateTelegramCode}
                  className="flex w-full items-center justify-center gap-2 text-sm text-muted-foreground hover:text-foreground underline"
                >
                  <RefreshCw className="h-4 w-4" aria-hidden="true" />
                  {t('publicUi.login.newCode')}
                </button>
                <p className="text-center text-xs text-muted-foreground">{t('auth.telegramRecovery')}</p>
              </>
            )}
          </div>
        )}
        </div>

        <div className="mt-6 space-y-3 text-center text-sm text-muted-foreground">
          {corporateEnabled && (
            <Button type="button" variant="outline" className="min-h-11 w-full" disabled={loading}
              onClick={loginWithCorporateAccount}>
              {t('auth.corporateLogin')}
            </Button>
          )}
          {process.env.NEXT_PUBLIC_VPS_DEV !== 'true' && (
            <>
              <Link href="/register-tenant" className="text-primary hover:underline">
                {t('publicUi.login.registerCompany')}
              </Link>
              <div>
                <Link
                  href="/login/demo"
                  className="inline-flex min-h-11 items-center gap-1.5 rounded-md bg-muted px-4 py-2 text-sm font-medium text-foreground hover:bg-muted md:min-h-9"
                >
                  {t('publicUi.login.tryDemo')}
                </Link>
              </div>
            </>
          )}
        </div>
        </WorkspacePanel>
      </div>
      <PublicLegalFooter />
    </PublicWorkspace>
  );
}
