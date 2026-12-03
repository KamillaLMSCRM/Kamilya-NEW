'use client';

import { useId, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { ChevronRight } from 'lucide-react';

export function RecordList<T>({ records, getId, title, description, status, detailsLabel, renderDetails, selection, mobileBackLabel, detailClassName = '', initialSelectedId, initialDetailOpen = false }: {
  records: readonly T[];
  getId: (record: T) => string;
  title: (record: T) => ReactNode;
  description?: (record: T) => ReactNode;
  status?: (record: T) => ReactNode;
  detailsLabel: string;
  renderDetails: (record: T) => ReactNode;
  selection?: (record: T) => ReactNode;
  mobileBackLabel?: string;
  detailClassName?: string;
  initialSelectedId?: string;
  initialDetailOpen?: boolean;
}) {
  const [selectedId, setSelectedId] = useState(initialSelectedId);
  const [detailOpen, setDetailOpen] = useState(initialDetailOpen);
  const activeRow = useRef<HTMLButtonElement | null>(null);
  const list = useRef<HTMLUListElement>(null);
  const listScroll = useRef(0);
  const restoreList = useRef(false);
  const detail = useRef<HTMLElement>(null);
  const detailId = useId();
  const selected = records.find((record) => getId(record) === selectedId) ?? records[0];
  const activeId = selected ? getId(selected) : undefined;
  useLayoutEffect(() => {
    if (detail.current) detail.current.scrollTop = 0;
  }, [activeId]);
  useLayoutEffect(() => {
    if (!mobileBackLabel) return;
    if (detailOpen && window.matchMedia?.('(max-width: 1023px)').matches) detail.current?.focus();
    else if (restoreList.current) {
      restoreList.current = false;
      (activeRow.current ?? list.current?.querySelector<HTMLButtonElement>('button[aria-pressed="true"]'))?.focus({ preventScroll: true });
      window.scrollTo({ top: listScroll.current, behavior: 'instant' });
    }
  }, [detailOpen, mobileBackLabel]);
  if (!selected) return null;

  return <div className="methodologist-split" data-methodologist-records>
    <ul ref={list} className={`${mobileBackLabel && detailOpen ? 'hidden lg:block ' : ''}min-w-0 divide-y divide-border overflow-hidden rounded-2xl border border-border bg-card shadow-sm`}>
      {records.map((record) => {
        const id = getId(record);
        const active = getId(selected) === id;
        return <li key={id} className="flex min-w-0 items-center">
          {selection?.(record)}
          <button type="button" data-record-id={id} aria-pressed={active} aria-controls={detailId}
            className={`flex min-h-14 w-full min-w-0 items-center gap-3 border-l-[3px] px-3 py-2.5 text-left focus-visible:outline focus-visible:outline-2 focus-visible:outline-inset focus-visible:outline-ring ${active ? 'border-primary bg-primary/5' : 'border-transparent hover:bg-muted/50'}`}
            onClick={(event) => {
              setSelectedId(id);
              if (window.matchMedia?.('(max-width: 1023px)').matches) {
                if (mobileBackLabel) {
                  activeRow.current = event.currentTarget;
                  listScroll.current = window.scrollY;
                  setDetailOpen(true);
                } else detail.current?.focus();
              }
            }}>
            <span className="min-w-0 flex-1 [overflow-wrap:anywhere]">
              <span className="block text-sm font-semibold">{title(record)}</span>
              {description && <span className="mt-1 block text-xs text-muted-foreground">{description(record)}</span>}
            </span>
            {status && <span className="max-w-[36%] rounded-md bg-muted px-2 py-1 text-xs text-muted-foreground [overflow-wrap:anywhere]">{status(record)}</span>}
            <ChevronRight className="h-4 w-4 shrink-0 text-muted-foreground" aria-hidden="true" />
          </button>
        </li>;
      })}
    </ul>
    <section ref={detail} id={detailId} tabIndex={-1} aria-label={detailsLabel}
      className={`${mobileBackLabel && !detailOpen ? 'hidden lg:block ' : ''}min-w-0 scroll-mt-32 rounded-2xl border border-border bg-card shadow-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-ring ${detailClassName}`}>
      {mobileBackLabel && <button type="button" className="m-3 min-h-11 rounded-lg border border-border px-4 text-sm font-medium text-primary focus-visible:outline focus-visible:outline-2 focus-visible:outline-ring lg:hidden" onClick={() => {
        restoreList.current = true;
        setDetailOpen(false);
      }}>{mobileBackLabel}</button>}
      {renderDetails(selected)}
    </section>
  </div>;
}
