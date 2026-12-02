'use client';

import { useCallback, useEffect, useId, useRef, useState, type KeyboardEvent } from 'react';
import { useRouter } from 'next/navigation';
import { Search } from 'lucide-react';
import { Modal } from '@/components/ui';
import { useT } from '@/i18n/useT';
import { useAuthStore } from '@/store/authStore';
import { getNavigationRoutes } from '@/lib/routeRegistry';

export default function CommandPalette() {
  const { t } = useT();
  const router = useRouter();
  const role = useAuthStore((state) => state.user?.role);
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [activeIndex, setActiveIndex] = useState(-1);
  const inputRef = useRef<HTMLInputElement>(null);
  const optionRef = useRef<HTMLDivElement>(null);
  const listId = useId();
  const close = useCallback(() => {
    setOpen(false);
    setQuery('');
    setActiveIndex(-1);
  }, []);

  useEffect(() => {
    function handleShortcut(event: globalThis.KeyboardEvent) {
      if (!(event.metaKey || event.ctrlKey) || event.key.toLowerCase() !== 'k' || event.repeat) return;
      if (!open && document.querySelector('[role="dialog"][aria-modal="true"]')) return;
      event.preventDefault();
      if (open) close();
      else setOpen(true);
    }
    window.addEventListener('keydown', handleShortcut);
    return () => window.removeEventListener('keydown', handleShortcut);
  }, [close, open]);

  const routes = getNavigationRoutes(role, 'commandPalette');
  const normalizedQuery = query.trim().toLocaleLowerCase();
  const filtered = normalizedQuery
    ? routes.filter((route) => t(route.labelKey!).toLocaleLowerCase().includes(normalizedQuery))
    : routes;
  const active = filtered[activeIndex];

  useEffect(() => {
    optionRef.current?.scrollIntoView?.({ block: 'nearest' });
  }, [active?.id]);

  const navigate = (href: string) => {
    close();
    router.push(href);
  };

  const handleResultsKey = (event: KeyboardEvent<HTMLInputElement>) => {
    if (event.nativeEvent.isComposing) return;
    if (event.key === 'Enter' && active) {
      event.preventDefault();
      navigate(active.href);
    }
    if (!filtered.length || (event.key !== 'ArrowDown' && event.key !== 'ArrowUp')) return;
    event.preventDefault();
    const last = filtered.length - 1;
    setActiveIndex(event.key === 'ArrowDown'
      ? (active ? Math.min(activeIndex + 1, last) : 0)
      : (active ? Math.max(activeIndex - 1, 0) : last));
  };

  return (
    <Modal open={open} title={t('topbar.commandPalette')} onClose={close} initialFocusRef={inputRef} className="max-w-xl">
      <div className="flex items-center gap-3 rounded-lg border border-border px-3 focus-within:ring-2 focus-within:ring-ring">
        <Search className="h-5 w-5 shrink-0 text-muted-foreground" aria-hidden="true" />
        <input
          ref={inputRef}
          type="text"
          role="combobox"
          aria-label={t('commandPalette.placeholder')}
          aria-controls={listId}
          aria-expanded={filtered.length > 0}
          aria-autocomplete="list"
          aria-activedescendant={active ? listId + '-' + active.id : undefined}
          value={query}
          onChange={(event) => {
            setQuery(event.target.value);
            setActiveIndex(-1);
          }}
          onKeyDown={handleResultsKey}
          placeholder={t('commandPalette.placeholder')}
          className="min-h-11 min-w-0 flex-1 bg-transparent text-sm text-foreground outline-none placeholder:text-muted-foreground"
        />
      </div>
      <div id={listId} className="mt-2 max-h-[50dvh] overflow-y-auto" hidden={!filtered.length}
        role="listbox" aria-label={t('commandPalette.navigation')}>
        {filtered.map((route) => {
          const selected = route.id === active?.id;
          return (
            <div
              key={route.id}
              ref={selected ? optionRef : undefined}
              id={listId + '-' + route.id}
              role="option"
              aria-selected={selected}
              onClick={() => navigate(route.href)}
              className={'flex min-h-11 cursor-pointer items-center rounded-lg px-3 py-2 text-sm ' +
                (selected ? 'bg-primary/10 text-primary' : 'text-foreground hover:bg-muted')}
            >
              {t(route.labelKey!)}
            </div>
          );
        })}
      </div>
      {!filtered.length && <p role="status" className="px-4 py-6 text-center text-sm text-muted-foreground">{t('commandPalette.noResults')}</p>}
    </Modal>
  );
}
