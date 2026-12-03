import { useId, useMemo, useState } from 'react';
import { Building2, ChevronRight, Folder, Network, Search, Users } from 'lucide-react';
import type { StaffWorkspaceUnit } from './StaffWorkspaceClient';
import { WorkspacePanel } from '@/features/workspace-design';
import { useT } from '@/i18n/useT';

export function MethodologistUnitTree({ units, selected, total, unplaced, onSelect }: {
  units: StaffWorkspaceUnit[];
  selected: string;
  total: number;
  unplaced: number;
  onSelect: (id: string) => void;
}) {
  const { t } = useT();
  const [query, setQuery] = useState('');
  const [includeArchived, setIncludeArchived] = useState(false);
  const [expanded, setExpanded] = useState<Record<string, { open: boolean; selection: string }>>({});
  const idPrefix = useId();
  const { byId, children } = useMemo(() => {
    const byId = new Map(units.map((unit) => [unit.id, unit]));
    const children = new Map<string | null, StaffWorkspaceUnit[]>();
    for (const unit of units) {
      const parent = unit.parent_id && byId.has(unit.parent_id) ? unit.parent_id : null;
      const siblings = children.get(parent) ?? [];
      siblings.push(unit);
      children.set(parent, siblings);
    }
    return { byId, children };
  }, [units]);

  const ancestors = (id: string) => {
    const ids = new Set<string>();
    for (let unit = byId.get(id); unit && !ids.has(unit.id); unit = byId.get(unit.parent_id ?? '')) ids.add(unit.id);
    return ids;
  };
  const selectedPath = ancestors(selected);
  const needle = query.trim().toLocaleLowerCase();
  const hits = needle ? units.filter((unit) => [...unit.breadcrumb, unit.name].join(' ').toLocaleLowerCase().includes(needle)) : units;
  const matching = hits.filter((unit) => unit.is_active || includeArchived || unit.id === selected);
  const visible = new Set(matching.flatMap((unit) => [...ancestors(unit.id)]));
  if (!needle) selectedPath.forEach((id) => visible.add(id));
  const renderNode = (unit: StaffWorkspaceUnit, path: ReadonlySet<string>) => {
    if (path.has(unit.id) || !visible.has(unit.id)) return null;
    const nextPath = new Set(path).add(unit.id);
    const nested = (children.get(unit.id) ?? []).filter((child) => visible.has(child.id));
    const override = expanded[unit.id];
    const isOpen = Boolean(needle) || (override?.selection === selected
      ? override.open
      : Boolean(override?.open || selectedPath.has(unit.id)));
    const childId = idPrefix + unit.id;
    return <li key={unit.id} className="mt-1">
      <div className={`flex min-w-0 items-center gap-1 rounded-lg ${selected === unit.id ? 'bg-primary/10' : ''}`}>
        {nested.length > 0 && !needle ? <button type="button" aria-expanded={isOpen} aria-controls={childId}
          aria-label={t(isOpen ? 'authenticatedUi.staffWorkspaceSearch.collapseUnit' : 'authenticatedUi.staffWorkspaceSearch.expandUnit', { unit: unit.name })}
          onClick={() => setExpanded((current) => ({ ...current, [unit.id]: { open: !isOpen, selection: selected } }))}
          className="grid size-8 shrink-0 place-items-center rounded text-primary hover:bg-primary/10">
          <ChevronRight className={`h-4 w-4 ${isOpen ? 'rotate-90' : ''}`} aria-hidden="true" />
        </button> : <span className="w-8 shrink-0" />}
        <UnitRow label={unit.name} count={unit.subtree_count} selected={selected === unit.id}
          note={unit.is_active ? undefined : t('authenticatedUi.staffWorkspaceSearch.archivedUnit')}
          icon={unit.unit_type === 'branch' ? Building2 : Folder} onClick={() => onSelect(unit.id)} />
      </div>
      {nested.length > 0 && <ul id={childId} hidden={!isOpen} className="ml-4 border-l border-border pl-1">
        {isOpen && nested.map((child) => renderNode(child, nextPath))}
      </ul>}
    </li>;
  };
  return <WorkspacePanel title={t('authenticatedUi.staffWorkspaceSearch.units')} bodyClassName="space-y-3"
    aria-label={t('authenticatedUi.staffWorkspaceSearch.unitTree')}>
    <label className="relative block">
      <span className="sr-only">{t('authenticatedUi.staffWorkspaceSearch.unitSearch')}</span>
      <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" aria-hidden="true" />
      <input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder={t('authenticatedUi.staffWorkspaceSearch.unitSearchPlaceholder')}
        className="h-10 w-full rounded-lg border border-border bg-background pl-9 pr-2 text-sm" />
    </label>
    {units.some((unit) => !unit.is_active) && <label className="flex min-h-8 items-center gap-2 text-sm">
      <input type="checkbox" checked={includeArchived} onChange={(event) => setIncludeArchived(event.target.checked)} className="size-4 accent-primary" />
      {t('authenticatedUi.staffWorkspaceSearch.showArchivedUnits')}
    </label>}
    {!needle && <UnitRow label={t('authenticatedUi.staffWorkspaceSearch.company')} count={total} selected={selected === 'all'} icon={Network} onClick={() => onSelect('all')} />}
    {visible.size > 0
      ? <ul className="border-l border-border pl-1 lg:max-h-[min(52dvh,32rem)] lg:overflow-y-auto">
          {(children.get(null) ?? []).map((unit) => renderNode(unit, new Set()))}
        </ul>
      : <p role="status" className="text-sm text-muted-foreground">{t('authenticatedUi.staffWorkspaceSearch.noUnits')}</p>}
    {!needle && <div className="border-t border-border pt-2">
      <UnitRow label={t('authenticatedUi.staffWorkspaceSearch.unplaced')} count={unplaced} selected={selected === 'unplaced'} icon={Users} onClick={() => onSelect('unplaced')} />
    </div>}
    <p className="text-xs text-muted-foreground">{t('authenticatedUi.staffWorkspaceSearch.unitCounts')}</p>
  </WorkspacePanel>;
}

function UnitRow({ label, count, selected, icon: Icon, onClick, note }: {
  label: string; count: number; selected: boolean; icon: typeof Building2; onClick: () => void; note?: string;
}) {
  return <button type="button" aria-pressed={selected} onClick={onClick}
    className={`flex min-h-10 w-full min-w-0 items-center gap-2 rounded-lg px-2 text-left text-sm ${selected ? 'font-semibold text-primary' : 'hover:bg-muted'}`}>
    <Icon className="h-4 w-4 shrink-0 text-primary" aria-hidden="true" />
    <span className="min-w-0 flex-1 [overflow-wrap:anywhere]">{label}{note && <span className="block text-xs text-muted-foreground">{note}</span>}</span>
    <span className="rounded bg-muted px-1.5 text-xs text-muted-foreground">{count}</span>
  </button>;
}
