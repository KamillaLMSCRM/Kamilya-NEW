import { fireEvent, render, screen } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

import ProctoringReviewPage from '@/app/proctoring/review/page';
import { MediaApiError, fetchPlayback, fetchReviewQueue } from '@/features/proctoring/api';
import { ProctoringCheck } from '@/features/proctoring/ProctoringCheck';
import type { ProctoringController } from '@/features/proctoring/useQuizProctoring';
const { renderQr } = vi.hoisted(() => ({
  renderQr: vi.fn<(url: string, options: { width: number; margin: number }) => Promise<string>>(),
}));
vi.mock('qrcode', () => ({ default: { toDataURL: renderQr } }));
vi.mock('@/i18n/useT', () => ({ useT: () => ({ t: (key: string) => key }) }));
vi.mock('@/store/authStore', () => ({
  useAuthStore: (selector: (value: unknown) => unknown) =>
    selector({ accessToken: 'test-token', user: { role: 'methodologist' } }),
}));
vi.mock('@/features/proctoring/api', async (importOriginal) => ({
  ...await importOriginal<typeof import('@/features/proctoring/api')>(),
  fetchPlayback: vi.fn(),
  fetchReviewQueue: vi.fn(),
}));

const item = {
  session_id: 'session-1',
  quiz_id: 'quiz-1',
  quiz_title: 'Test',
  student_name: 'Test learner',
  state: 'finalizing',
  started_at: '2026-12-08T06:00:00Z',
  finalized_at: '2026-12-08T06:01:00Z',
  gap_seconds: 0,
};

function track(role: 'front' | 'side', assembled: boolean) {
  return {
    role,
    state: 'finalizing',
    timeline: {},
    segments: [],
    assembled_url: assembled ? 'https://example.test/' + role + '.mp4' : null,
  };
}

describe('proctoring equipment and review', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(fetchReviewQueue).mockResolvedValue([item]);
  });

  it('displays the active phone QR and falls back to a link if rendering fails', async () => {
    const first = 'https://dev.kml.kz/m/first';
    const replacement = 'https://dev.kml.kz/m/replacement';
    const controller: ProctoringController = {
      phase: 'waiting-phone', status: null, detail: null, phoneUrl: first, missingRoles: ['side'],
      startCheck: vi.fn(), replacePhone: vi.fn(), finish: vi.fn(),
    };
    renderQr
      .mockResolvedValueOnce('data:image/png;base64,AAAA')
      .mockRejectedValueOnce(new Error('QR rendering failed'));

    const { rerender } = render(<ProctoringCheck controller={controller} />);
    expect(await screen.findByRole('img', { name: 'proctoringCheck.phoneQr' })).toBeInTheDocument();
    expect(renderQr).toHaveBeenCalledWith(first, { width: 256, margin: 4 });
    rerender(<ProctoringCheck controller={{ ...controller, phoneUrl: replacement }} />);
    expect(screen.queryByRole('img', { name: 'proctoringCheck.phoneQr' })).not.toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'proctoringCheck.phoneLink' })).toHaveAttribute('href', replacement);
  });

  it('refreshes preparing tracks without reloading the review queue', async () => {
    const playback = vi.mocked(fetchPlayback);
    playback.mockResolvedValueOnce(track('front', false)).mockResolvedValueOnce(track('side', false));
    playback.mockImplementation(async (_fetch, _base, _id, role) => track(role, true));
    const { container } = render(<ProctoringReviewPage />);

    expect(await screen.findByText('proctoringReview.playback.preparing')).toBeInTheDocument();
    expect(container.querySelector('video')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'proctoringReview.refreshPlayback' }));
    await screen.findByText('proctoringPlayer.front');
    expect(container.querySelectorAll('video')).toHaveLength(2);
    expect(fetchReviewQueue).toHaveBeenCalledTimes(1);
  });

  it('distinguishes unavailable recordings from single-camera playback', async () => {
    const unavailable = new MediaApiError('proctoring_media_unavailable', 409);
    const playback = vi.mocked(fetchPlayback);
    playback.mockRejectedValueOnce(unavailable).mockRejectedValueOnce(unavailable);
    playback.mockResolvedValueOnce(track('front', true)).mockRejectedValueOnce(unavailable);
    const { container } = render(<ProctoringReviewPage />);

    expect(await screen.findByText('proctoringReview.playback.unavailable')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'proctoringReview.refreshPlayback' }));
    await screen.findByText('proctoringPlayer.front');
    expect(container.querySelectorAll('video')).toHaveLength(1);
    expect(screen.queryByText('proctoringReview.playback.unavailable')).not.toBeInTheDocument();
  });
});
