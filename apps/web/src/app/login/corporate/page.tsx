'use client';

import { useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';

import { useT } from '@/i18n/useT';
import { api } from '@/lib/api';
import { getPostLoginDestination } from '@/lib/rolePolicy';
import { useAuthStore } from '@/store/authStore';

export default function CorporateLoginCallback() {
  const router = useRouter();
  const { t } = useT();
  const login = useAuthStore((store) => store.login);
  const started = useRef(false);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    const params = new URLSearchParams(window.location.search);
    window.history.replaceState(null, '', window.location.pathname);

    const code = params.get('code');
    const state = params.get('state');
    let binding: string | null = null;
    let returnTo: string | null = null;
    try {
      binding = sessionStorage.getItem('kamilya_corporate_binding');
      returnTo = sessionStorage.getItem('kamilya_corporate_return_to');
      sessionStorage.removeItem('kamilya_corporate_binding');
      sessionStorage.removeItem('kamilya_corporate_return_to');
    } catch {
      setFailed(true);
      return;
    }
    if (!code || !state || !binding || params.has('error')) {
      setFailed(true);
      return;
    }
    api.post('/v1/auth/corporate/finish', { state, code, browser_binding: binding })
      .then(({ data }) => {
        login(data.access_token, data.user);
        router.replace(getPostLoginDestination(data.user.role, returnTo));
      })
      .catch(() => setFailed(true));
  }, [login, router]);

  return (
    <main className="mx-auto max-w-lg space-y-4 px-6 py-20">
      <h1 className="text-2xl font-semibold">{t('auth.corporateLogin')}</h1>
      <p role="status">{failed ? t('auth.corporateLoginFailed') : t('auth.loggingIn')}</p>
      {failed && <Link className="text-primary underline" href="/login">{t('auth.loginButton')}</Link>}
    </main>
  );
}
