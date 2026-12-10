"use client";

/**
 * CoursePreview — extracted from /ai/generate/page.tsx (audit §8.3).
 *
 * Two sub-components previously defined inline in the 1261-LOC page:
 *   - ReviewBadge — visual status indicator for course review state.
 *   - CoursePreviewTree — accordion tree of modules → lessons with
 *     inline editing, regenerate, and "ask AI" affordances.
 *
 * Both are pure presentational components; all state and side-effects
 * (chat focus, regenerate, edit submit) live in the parent page and
 * are passed in as callbacks. This keeps the page itself focused on
 * orchestrating the AI generation flow.
 */

import { useState } from "react";
import { useT } from '@/i18n/useT';
import {
  ChevronRight,
  ClipboardCheck,
  Clock,
  CheckCircle2,
  Loader2,
  MessageSquare,
  PenLine,
  RefreshCw,
  Save,
  XCircle,
  FileText,
  AlertTriangle,
} from "lucide-react";

export function formatLessonPreview(markdown: string, lessonTitle = ""): string {
  const normalizedTitle = lessonTitle.trim().toLocaleLowerCase();

  return markdown
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter((line) => line && !/^\|?\s*:?-{3,}/.test(line))
    .map((line) => {
      const withoutHeading = line.replace(/^#{1,6}\s+/, "").trim();
      if (withoutHeading.toLocaleLowerCase() === normalizedTitle) return "";

      if (withoutHeading.startsWith("|")) {
        const cells = withoutHeading
          .split("|")
          .map((cell) => cell.trim())
          .filter(Boolean);
        return cells.join(" — ");
      }

      return withoutHeading
        .replace(/^[-*+]\s+/, "• ")
        .replace(/\*\*([^*]+)\*\*/g, "$1")
        .replace(/__([^_]+)__/g, "$1")
        .replace(/`([^`]+)`/g, "$1");
    })
    .filter(Boolean)
    .join(" · ");
}


// ── ReviewBadge ───────────────────────────────────────────────────────────────

export function ReviewBadge({
  status,
}: {
  status: "pending" | "approved" | "needs_changes";
}) {
  const { t } = useT();
  if (status === "approved") {
    return (
      <span
        className="inline-flex items-center gap-1 rounded-full bg-success/15 px-2.5 py-1 text-xs font-medium text-success"
        aria-label={t('authenticatedUi.review.approvedByMethodologist')}
      >
        <CheckCircle2 className="w-3 h-3" />
        {t('authenticatedUi.review.approved')}
      </span>
    );
  }
  if (status === "needs_changes") {
    return (
      <span
        className="inline-flex items-center gap-1 rounded-full bg-warning/15 px-2.5 py-1 text-xs font-medium text-warning"
        aria-label={t('authenticatedUi.review.needsChanges')}
      >
        <XCircle className="w-3 h-3" />
        {t('authenticatedUi.review.needsChanges')}
      </span>
    );
  }
  return (
    <span
      className="inline-flex items-center gap-1 rounded-full bg-muted px-2.5 py-1 text-xs font-medium text-muted-foreground"
      aria-label={t('authenticatedUi.review.pendingByMethodologist')}
    >
      <Clock className="w-3 h-3" />
      {t('authenticatedUi.review.pending')}
    </span>
  );
}


// ── CoursePreviewTree ────────────────────────────────────────────────────────

export type CoursePreviewCallbacks = {
  onRegenerateModule: (moduleId: string, title: string) => void;
  onRegenerateLesson: (lessonId: string, title: string) => void;
  onFocusChat: (context: "module" | "lesson", targetId: string) => void;
  onEditLesson: (lessonId: string) => void;
  loadingLessonId?: string | null;
  editLessonError?: { lessonId: string; message: string } | null;
  onCancelEdit: () => void;
  onSaveEdit: () => void;
  onEditFormChange: (next: { title: string; content: string }) => void;
};

export type CoursePreviewProps = {
  modules: any[];
  canRegenerate: boolean;
  busyTargetId: string | null;
  editingLessonId: string | null;
  editForm: { title: string; content: string };
  editSaving: boolean;
} & CoursePreviewCallbacks;


export function CoursePreviewTree({
  modules,
  canRegenerate,
  onRegenerateModule,
  onRegenerateLesson,
  onFocusChat,
  onEditLesson,
  loadingLessonId,
  editLessonError,
  busyTargetId,
  editingLessonId,
  editForm,
  editSaving,
  onCancelEdit,
  onSaveEdit,
  onEditFormChange,
}: CoursePreviewProps) {
  const { t } = useT();
  const [openIds, setOpenIds] = useState<Set<string>>(new Set());
  const toggle = (id: string) => {
    setOpenIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };
  return (
    <ul role="list" className="divide-y divide-border">
      {modules.map((m: any, mi: number) => {
        const isOpen = openIds.has(m.id);
        const moduleBusy = busyTargetId === m.id;
        return (
          <li key={m.id}>
            <div className="flex min-w-0 flex-col gap-3 px-5 py-4 transition-colors hover:bg-muted/20 sm:flex-row sm:flex-wrap sm:items-center">
              <button
                type="button"
                onClick={() => toggle(m.id)}
                aria-expanded={isOpen}
                className="flex min-h-10 min-w-0 flex-1 items-center gap-3 text-left sm:basis-64"
              >
                <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-md bg-primary/10 text-xs font-bold text-primary">
                  {mi + 1}
                </span>
                <span className="flex-1 min-w-0">
                  <div className="break-words text-sm font-semibold leading-6 text-foreground">{m.title}</div>
                  {m.description && (
                    <div className="mt-1 line-clamp-2 text-xs leading-5 text-muted-foreground">{m.description}</div>
                  )}
                </span>
                <span className="shrink-0 text-[11px] text-muted-foreground">
                  {m.lessons?.length || 0} {t('authenticatedUi.coursePreview.lessonsShort')}
                </span>
                <ChevronRight
                  className={`shrink-0 h-4 w-4 text-muted-foreground transition-transform ${isOpen ? "rotate-90" : ""}`}
                  aria-hidden="true"
                />
              </button>
              <div className="flex flex-wrap items-center gap-2 sm:ml-auto">
                <button
                  type="button"
                  onClick={() => onFocusChat("module", m.id)}
                  className="inline-flex min-h-10 items-center gap-1.5 rounded-lg border border-border bg-card px-3 py-2 text-xs font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
                  title={t('authenticatedUi.coursePreview.askModule')}
                >
                  <MessageSquare className="w-3 h-3" />
                  {t('authenticatedUi.coursePreview.askAi')}
                </button>
                {canRegenerate && <button
                  type="button"
                  onClick={() => onRegenerateModule(m.id, m.title)}
                  disabled={moduleBusy || !!busyTargetId}
                  className="inline-flex min-h-10 items-center gap-1.5 rounded-lg border border-warning/40 bg-warning/10 px-3 py-2 text-xs font-medium text-warning transition-colors hover:bg-warning/15 disabled:opacity-50"
                >
                  {moduleBusy ? <Loader2 className="w-3 h-3 animate-spin" /> : <RefreshCw className="w-3 h-3" />}
                  {t('authenticatedUi.coursePreview.regenerate')}
                </button>}
              </div>
            </div>
            {isOpen && (
              <ul role="list" className="divide-y divide-border bg-muted/15">
                {m.lessons?.length ? (
                  m.lessons.map((l: any, li: number) => {
                    const lessonBusy = busyTargetId === l.id;
                    const isEditing = editingLessonId === l.id;
                    const lessonLoading = loadingLessonId === l.id;
                    const lessonEditError = editLessonError && editLessonError.lessonId === l.id
                      ? editLessonError.message
                      : null;
                    return (
                      <li key={l.id} className="space-y-2 px-4 py-5 sm:pl-10 sm:pr-5">
                        <div className="flex items-start gap-2">
                          <span className="text-xs font-mono text-muted-foreground shrink-0 mt-0.5">{mi + 1}.{li + 1}</span>
                          <div className="flex-1 min-w-0">
                            {lessonEditError && (
                              <p role="alert" className="mb-2 text-xs text-destructive">{lessonEditError}</p>
                            )}
                            {isEditing ? (
                              <div className="space-y-2">
                                <input
                                  type="text"
                                  value={editForm.title}
                                  onChange={(e) => onEditFormChange({ ...editForm, title: e.target.value })}
                                  className="w-full rounded-lg border border-primary bg-background px-2 py-1 text-sm font-medium text-foreground focus:outline-none"
                                  placeholder={t('authenticatedUi.coursePreview.lessonTitle')}
                                />
                                <textarea
                                  value={editForm.content}
                                  onChange={(e) => onEditFormChange({ ...editForm, content: e.target.value })}
                                  rows={Math.min(15, Math.max(6, editForm.content.split("\n").length + 2))}
                                  className="w-full rounded-lg border border-primary bg-background px-2 py-1.5 text-xs text-foreground font-mono leading-relaxed focus:outline-none resize-y"
                                  placeholder={t('authenticatedUi.coursePreview.lessonContent')}
                                />
                                <div className="flex items-center justify-end gap-2">
                                  <button
                                    type="button"
                                    onClick={onCancelEdit}
                                    disabled={editSaving}
                                    className="inline-flex items-center gap-1 rounded-md border border-border bg-card px-2 py-1 text-[11px] font-medium text-muted-foreground hover:bg-muted transition-colors disabled:opacity-50"
                                  >
                                    <XCircle className="w-3 h-3" />
                                    {t('common.cancel')}
                                  </button>
                                  <button
                                    type="button"
                                    onClick={onSaveEdit}
                                    disabled={editSaving || !editForm.title.trim()}
                                    className="inline-flex items-center gap-1 rounded-md bg-primary px-2 py-1 text-[11px] font-medium text-primary-foreground hover:bg-primary/90 transition-colors disabled:opacity-50"
                                  >
                                    {editSaving ? <Loader2 className="w-3 h-3 animate-spin" /> : <Save className="w-3 h-3" />}
                                    {t('common.save')}
                                  </button>
                                </div>
                              </div>
                            ) : (
                              <>
                                <div className="flex min-w-0 flex-wrap items-center gap-2">
                                  <div className="w-full min-w-0 break-words text-sm font-semibold leading-6 text-foreground">{l.title}</div>
                                  <button
                                    type="button"
                                    onClick={() => onFocusChat("lesson", l.id)}
                                    className="inline-flex min-h-9 items-center gap-1.5 rounded-lg border border-border bg-card px-2.5 py-1.5 text-xs font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
                                    title={t('authenticatedUi.coursePreview.askLesson')}
                                  >
                                    <MessageSquare className="w-2.5 h-2.5" />
                                    AI
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => onEditLesson(l.id)}
                                    disabled={!!busyTargetId || !!loadingLessonId}
                                    className="inline-flex min-h-9 items-center gap-1.5 rounded-lg border border-border bg-card px-2.5 py-1.5 text-xs font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground disabled:opacity-50"
                                    title={t('authenticatedUi.coursePreview.editLesson')}
                                  >
                                    {lessonLoading ? <Loader2 className="w-2.5 h-2.5 animate-spin" /> : <PenLine className="w-2.5 h-2.5" />}
                                    {lessonLoading ? t('authenticatedUi.coursePreview.loadingLesson') : t('common.edit')}
                                  </button>
                                  {canRegenerate && <button
                                    type="button"
                                    onClick={() => onRegenerateLesson(l.id, l.title)}
                                    disabled={lessonBusy || !!busyTargetId}
                                    className="inline-flex min-h-9 items-center gap-1.5 rounded-lg border border-warning/40 bg-warning/10 px-2.5 py-1.5 text-xs font-medium text-warning transition-colors hover:bg-warning/15 disabled:opacity-50"
                                  >
                                    {lessonBusy ? <Loader2 className="w-2.5 h-2.5 animate-spin" /> : <RefreshCw className="w-2.5 h-2.5" />}
                                    {t('authenticatedUi.coursePreview.regenerate')}
                                  </button>}
                                </div>
                                {l.content_preview && (
                                  <p className="mt-3 line-clamp-3 text-sm leading-6 text-muted-foreground">
                                    {formatLessonPreview(l.content_preview, l.title)}
                                  </p>
                                )}
                                {l.source_references?.length > 0 && (
                                  <details className="mt-2 rounded-md border border-border bg-background px-2.5 py-2">
                                    <summary className="flex cursor-pointer list-none items-center gap-1.5 text-[11px] font-medium text-primary">
                                      <FileText className="h-3 w-3" />
                                      {t('authenticatedUi.coursePreview.lessonSources')} ({new Set(l.source_references.map((reference: any) => reference.doc_id)).size})
                                    </summary>
                                    <ul className="mt-2 space-y-1.5 text-[11px] text-muted-foreground">
                                      {Array.from(
                                        new Map(
                                          l.source_references.map((reference: any) => [
                                            `${reference.doc_id}:${(reference.headings || []).join('>')}`,
                                            reference,
                                          ]),
                                        ).values(),
                                      ).map((reference: any, sourceIndex: number) => (
                                        <li key={`${reference.chunk_id || reference.doc_id}-${sourceIndex}`} className="flex items-start gap-1.5">
                                          <span className="mt-1 h-1 w-1 shrink-0 rounded-full bg-primary" />
                                          <span>
                                            <span className="font-medium text-foreground">{reference.doc_name}</span>
                                            {reference.headings?.length ? ` — ${reference.headings.join(' → ')}` : ''}
                                          </span>
                                        </li>
                                      ))}
                                    </ul>
                                  </details>
                                )}
                                {l.source_validation_status === 'needs_review' && (
                                  <div className="mt-2 flex items-start gap-1.5 rounded-md border border-warning/30 bg-warning/10 px-2.5 py-2 text-[11px] text-warning">
                                    <AlertTriangle className="mt-0.5 h-3 w-3 shrink-0" />
                                    {t('authenticatedUi.coursePreview.sourceReviewWarning')}
                                  </div>
                                )}
                                <div className="flex flex-wrap items-center gap-2 mt-1.5">
                                  {l.duration_seconds ? (
                                    <span className="text-[11px] text-muted-foreground">
                                      ⏱ {Math.max(1, Math.round(l.duration_seconds / 60))} {t('authenticatedUi.coursePreview.minutes')}
                                    </span>
                                  ) : null}
                                  {l.has_quiz && (
                                    <span className="inline-flex items-center gap-1 rounded-full bg-success/15 px-2 py-0.5 text-[11px] font-medium text-success">
                                      <ClipboardCheck className="w-3 h-3" />
                                      {t('authenticatedUi.coursePreview.quiz')}: {l.quiz_question_count || 0} {t('authenticatedUi.coursePreview.questionsShort')}
                                    </span>
                                  )}
                                </div>
                              </>
                            )}
                          </div>
                        </div>
                      </li>
                    );
                  })
                ) : (
                  <li className="px-4 py-3 pl-14 text-xs text-muted-foreground italic">{t('authenticatedUi.coursePreview.noLessons')}</li>
                )}
              </ul>
            )}
          </li>
        );
      })}
    </ul>
  );
}
