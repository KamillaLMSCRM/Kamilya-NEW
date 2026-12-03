import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('@/lib/api', () => ({ api: { get: vi.fn(), post: vi.fn() } }));
const routerPushMock = vi.hoisted(() => vi.fn());
vi.mock('next/navigation', () => ({ useRouter: () => ({ push: routerPushMock }) }));

import { EnrollmentActions } from '@/features/learning-actions/EnrollmentActions';
import { LearningActionCenter } from '@/features/learning-actions/LearningActionCenter';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/authStore';

const apiMock = vi.mocked(api);
const questionKey = 'a'.repeat(64);

const payload = {
  summary: { training_issue_count: 1, training_issue_counts: { overdue: 1 }, training_items_truncated: false, weak_question_count: 1, action_count: 1, actions_truncated: false, open_action_count: 1, overdue_action_count: 1 },
  training_items: [{
    enrollment_id: 'enrollment-1',
    user_id: 'user-1',
    full_name: 'Synthetic Learner',
    course_id: 'course-1',
    course_title: 'Safety',
    issue_type: 'overdue',
    progress_percent: 20,
    best_score: 40,
    quiz_attempts_count: 2,
    assignment_due_at: '2026-09-20T10:00:00Z',
    active_action_id: null,
    active_action_types: [],
  }],
  weak_questions: [{
    question_key: questionKey,
    question_id: 'question-1',
    quiz_id: 'quiz-1',
    content_release_id: 'release-1',
    release_version: 7,
    text: 'Which control is required?',
    quiz_title: 'Safety quiz',
    respondents: 8,
    incorrect_percent: 62.5,
    lesson_id: 'lesson-1',
    lesson_title: 'Control procedure',
    answer_distribution_status: 'available',
    answer_distribution: [{ id: 'choice-1', text: 'Skip it', count: 5, correct: false }, { id: 'choice-2', text: 'Use it', count: 0, correct: true }],
    source_quote: 'The approved control must be used.',
    active_action_id: null,
    active_action_types: [],
  }],
  actions: [{
    id: 'action-1',
    tenant_id: 'tenant-1',
    target_type: 'enrollment',
    target_key: 'enrollment:enrollment-2',
    enrollment_id: 'enrollment-2',
    course_id: 'course-1',
    quiz_id: null,
    content_release_id: null,
    question_id: null,
    question_key: null,
    issue_type: 'stalled',
    action_type: 'manual_review',
    status: 'open',
    owner_id: 'methodologist-1',
    created_by: 'methodologist-1',
    due_at: '2026-09-30T12:00:00Z',
    comment: 'Check the blocker',
    baseline_snapshot: { progress_percent: 10 },
    outcome_snapshot: null,
    resolution: null,
    resolution_note: null,
    created_at: '2026-09-24T10:00:00Z',
    updated_at: '2026-09-24T10:00:00Z',
    closed_at: null,
  }],
};

beforeEach(() => {
  vi.resetAllMocks();
  routerPushMock.mockReset();
  useAuthStore.setState({
    accessToken: 'synthetic-token',
    initialized: true,
    user: {
      user_id: 'methodologist-1',
      tenant_id: 'tenant-1',
      tenant: { id: 'tenant-1', name: 'Synthetic tenant' },
      telegram_id: '',
      role: 'methodologist',
      roles: ['methodologist'],
      full_name: 'Methodologist',
      email: 'methodologist@example.test',
    },
  });
  apiMock.get.mockResolvedValue({ data: payload });
  apiMock.post.mockResolvedValue({ data: payload.actions[0] });
});

describe('learning action center', () => {
  it('fails safe to an empty state for a stale or incomplete API payload', async () => {
    apiMock.get.mockResolvedValueOnce({ data: { items: [] } });
    render(<LearningActionCenter />);

    expect(await screen.findByText(/There are no situations|Сейчас нет ситуаций|жағдай жоқ/i)).toBeInTheDocument();
  });

  it('shows current occurrence issues, privacy-safe weak questions, and open actions', async () => {
    render(<LearningActionCenter courseId="course-1" />);

    expect(await screen.findByText('Synthetic Learner')).toBeInTheDocument();
    expect(screen.getByText('Which control is required?')).toBeInTheDocument();
    expect(screen.getByText('Check the blocker')).toBeInTheDocument();
    expect(screen.getByText('Срок: 30.09.2026')).toBeInTheDocument();
    expect(screen.getByText('Ответственный: вы')).toBeInTheDocument();
    expect(apiMock.get).toHaveBeenCalledWith('/v1/admin/learning-actions?course_id=course-1');
  });

  it('warns when the server returns a bounded partial list', async () => {
    apiMock.get.mockResolvedValueOnce({
      data: { ...payload, summary: { ...payload.summary, training_items_truncated: true } },
    });
    render(<LearningActionCenter courseId="course-1" />);

    expect(await screen.findByRole('status')).toHaveTextContent(/Only part|Показана только часть|бір бөлігі/i);
  });

  it('allows another action type while disabling the already active type', async () => {
    apiMock.get.mockResolvedValueOnce({
      data: {
        ...payload,
        training_items: [{ ...payload.training_items[0], active_action_id: 'action-reminder', active_action_types: ['reminder'] }],
      },
    });
    render(<LearningActionCenter courseId="course-1" />);
    await screen.findByText('Synthetic Learner');
    fireEvent.click(screen.getAllByRole('button', { name: /Create plan|Создать план|Жоспар құру/i })[0]);

    const select = screen.getByLabelText(/Action type|Тип действия|Әрекет түрі/i);
    expect(select).toHaveValue('reassignment');
    expect(screen.getByRole('option', { name: /Reminder plan|План напоминания|Еске салу жоспары/i })).toBeDisabled();
  });

  it('creates an occurrence-bound action and reloads the center', async () => {
    render(<LearningActionCenter courseId="course-1" />);
    await screen.findByText('Synthetic Learner');

    fireEvent.click(screen.getAllByRole('button', { name: /Create plan|Создать план|Жоспар құру/i })[0]);
    fireEvent.change(screen.getByLabelText(/Action type|Тип действия|Әрекет түрі/i), {
      target: { value: 'reassignment' },
    });
    fireEvent.change(screen.getByLabelText(/Comment|Комментарий|Түсініктеме/i), {
      target: { value: 'Repeat the mandatory course' },
    });
    fireEvent.change(screen.getByLabelText(/Due date|Срок|Мерзімі/i), {
      target: { value: '2026-10-01' },
    });
    fireEvent.click(screen.getByRole('button', { name: /Save plan|Сохранить план|Жоспарды сақтау/i }));

    await waitFor(() => expect(apiMock.post).toHaveBeenCalledWith('/v1/admin/learning-actions', expect.objectContaining({
      target_type: 'enrollment',
      enrollment_id: 'enrollment-1',
      issue_type: 'overdue',
      action_type: 'reassignment',
      due_at: new Date('2026-10-01T23:59:59').toISOString(),
      comment: 'Repeat the mandatory course',
    })));
    expect(apiMock.get).toHaveBeenCalledTimes(2);
  });

  it('links assignment operations to the canonical assignment screen for the methodologist', async () => {
    apiMock.get.mockResolvedValueOnce({
      data: { ...payload, actions: payload.actions.map((action) => ({ ...action, action_type: 'reassignment' })) },
    });
    render(<LearningActionCenter courseId="course-1" />);
    await screen.findByText('Synthetic Learner');

    expect(screen.getByRole('link', { name: /Открыть запись в журнале|Open journal record/i })).toHaveAttribute(
      'href',
      '/training-log?enrollment_id=enrollment-1&course_id=course-1',
    );
    const assignmentLinks = screen.getAllByRole('link', { name: /Открыть операции назначения|Open assignment operations/i });
    expect(assignmentLinks.map((link) => link.getAttribute('href'))).toEqual([
      '/assignments?course_id=course-1&enrollment_id=enrollment-1',
      '/assignments?course_id=course-1&enrollment_id=enrollment-2',
    ]);
    fireEvent.click(assignmentLinks[0]);
    expect(apiMock.post).not.toHaveBeenCalled();
  });

  it('offers an in-place course selector for weak questions without a course', async () => {
    const onSelectCourse = vi.fn();
    apiMock.get.mockResolvedValueOnce({ data: { ...payload, weak_questions: [] } });
    render(<LearningActionCenter
      focus="weak_questions"
      courseCatalog={[{ id: 'course-1', title: 'Safety' }]}
      onSelectCourse={onSelectCourse}
    />);

    const select = await screen.findByRole('combobox', { name: /Курс для разбора вопросов/i });
    expect(select).toHaveValue('');
    fireEvent.change(select, { target: { value: 'course-1' } });
    expect(onSelectCourse).toHaveBeenCalledWith('course-1');
    expect(apiMock.post).not.toHaveBeenCalled();
  });

  it('offers a local reset when opened through a focused deep link', async () => {
    const onClearFocus = vi.fn();
    render(<LearningActionCenter courseId="course-1" focus="training" onClearFocus={onClearFocus} />);
    await screen.findByText('Synthetic Learner');
    fireEvent.click(screen.getByRole('button', { name: /Показать все разделы|Show all sections/i }));
    expect(onClearFocus).toHaveBeenCalledTimes(1);
    expect(apiMock.post).not.toHaveBeenCalled();
  });

  it('closes an action through the explicit observed-outcome seam', async () => {
    render(<LearningActionCenter courseId="course-1" />);
    await screen.findByText('Check the blocker');
    fireEvent.click(screen.getByRole('button', { name: /Record outcome|Зафиксировать результат|Нәтижені тіркеу/i }));
    fireEvent.click(screen.getByRole('button', { name: /Close action|Закрыть действие|Әрекетті жабу/i }));

    await waitFor(() => expect(apiMock.post).toHaveBeenCalledWith(
      '/v1/admin/learning-actions/action-1/close',
      { resolution: 'observed', note: null },
    ));
  });

  it('requires a note for a manual outcome before closing', async () => {
    render(<LearningActionCenter courseId="course-1" />);
    await screen.findByText('Check the blocker');
    fireEvent.click(screen.getByRole('button', { name: /Record outcome|Зафиксировать результат|Нәтижені тіркеу/i }));
    fireEvent.change(screen.getByLabelText(/How it ended|Как завершено|Қалай аяқталды/i), {
      target: { value: 'manual' },
    });

    expect(screen.getByRole('button', { name: /Close action|Закрыть действие|Әрекетті жабу/i })).toBeDisabled();
    fireEvent.change(screen.getByLabelText(/Outcome explanation|Пояснение результата|Нәтиже түсіндірмесі/i), {
      target: { value: 'Reviewed with the learner' },
    });
    fireEvent.click(screen.getByRole('button', { name: /Close action|Закрыть действие|Әрекетті жабу/i }));

    await waitFor(() => expect(apiMock.post).toHaveBeenCalledWith(
      '/v1/admin/learning-actions/action-1/close',
      { resolution: 'manual', note: 'Reviewed with the learner' },
    ));
  });

  it('keeps the form open and shows a recoverable error when saving fails', async () => {
    apiMock.post.mockRejectedValueOnce(new Error('synthetic failure'));
    render(<LearningActionCenter courseId="course-1" />);
    await screen.findByText('Synthetic Learner');

    fireEvent.click(screen.getAllByRole('button', { name: /Create plan|Создать план|Жоспар құру/i })[0]);
    fireEvent.click(screen.getByRole('button', { name: /Save plan|Сохранить план|Жоспарды сақтау/i }));

    expect(await screen.findByRole('alert')).toHaveTextContent(/Could not save|Не удалось сохранить|сақтау мүмкін болмады/i);
    expect(screen.getByRole('button', { name: /Save plan|Сохранить план|Жоспарды сақтау/i })).toBeInTheDocument();
  });

  it('creates a question action with the full immutable question identity', async () => {
    render(<LearningActionCenter courseId="course-1" />);
    await screen.findByText('Which control is required?');

    fireEvent.click(screen.getAllByRole('button', { name: /Create plan|Создать план|Жоспар құру/i })[1]);
    fireEvent.click(screen.getByRole('button', { name: /Save plan|Сохранить план|Жоспарды сақтау/i }));

    await waitFor(() => expect(apiMock.post).toHaveBeenCalledWith('/v1/admin/learning-actions', expect.objectContaining({
      target_type: 'question',
      course_id: 'course-1',
      quiz_id: 'quiz-1',
      content_release_id: 'release-1',
      question_id: 'question-1',
      question_key: questionKey,
      issue_type: 'weak_question',
    })));
  });

  it('shows revision-bound aggregate evidence and creates a separate edit draft only after an explicit click', async () => {
    apiMock.post.mockResolvedValueOnce({ data: { course_id: 'draft-course', quiz_id: 'draft-quiz', question_id: 'draft-question' } });
    render(<LearningActionCenter courseId="course-1" />);
    await screen.findByText('Which control is required?');

    expect(screen.getByText(/Published revision|Опубликованная редакция|Жарияланған нұсқа/i)).toBeInTheDocument();
    expect(screen.getByText(/Skip it \(5\)/i)).toBeInTheDocument();
    expect(screen.getByText(/Use it \(0\)/i)).toBeInTheDocument();
    expect(screen.getByText(/v7.*Control procedure/i)).toBeInTheDocument();
    expect(screen.getByText('The approved control must be used.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Create edit draft|Создать черновик для правки|Өңдеу үшін нобай жасау/i }));

    await waitFor(() => expect(apiMock.post).toHaveBeenCalledWith(
      '/v1/courses/course-1/question-correction-drafts',
      { quiz_id: 'quiz-1', question_id: 'question-1', content_release_id: 'release-1' },
    ));
    expect(routerPushMock).toHaveBeenCalledWith('/quizzes?courseId=draft-course&quizId=draft-quiz&questionId=draft-question');
  });

  it('disables edit-draft creation when the immutable published revision is unavailable', async () => {
    apiMock.get.mockResolvedValueOnce({ data: { ...payload, weak_questions: [{ ...payload.weak_questions[0], content_release_id: null }] } });
    render(<LearningActionCenter courseId="course-1" />);
    expect(await screen.findByRole('button', { name: /Create edit draft|Создать черновик для правки|Өңдеу үшін нобай жасау/i })).toBeDisabled();
    expect(apiMock.post).not.toHaveBeenCalled();
  });

  it('does not navigate when a correction-draft response arrives after the course scope changes', async () => {
    let resolveDraft!: (value: { data: { course_id: string; quiz_id: string; question_id: string } }) => void;
    apiMock.post.mockImplementationOnce(() => new Promise((resolve) => { resolveDraft = resolve; }));
    const { rerender } = render(<LearningActionCenter courseId="course-1" />);
    await screen.findByText('Which control is required?');
    fireEvent.click(screen.getByRole('button', { name: /Create edit draft|Создать черновик для правки|Өңдеу үшін нобай жасау/i }));
    rerender(<LearningActionCenter courseId="course-2" />);
    resolveDraft({ data: { course_id: 'draft-course', quiz_id: 'draft-quiz', question_id: 'draft-question' } });

    await waitFor(() => expect(apiMock.get).toHaveBeenCalledWith('/v1/admin/learning-actions?course_id=course-2'));
    expect(routerPushMock).not.toHaveBeenCalled();
  });
});

describe('assignment actions in the employee record', () => {
  it('closes the exact action, refreshes its history and isolates another assignment', async () => {
    apiMock.get.mockResolvedValueOnce({ data: [{
      id: 'action-1', action_type: 'manual_review', issue_type: 'overdue',
      owner_name: 'Synthetic owner', due_at: '2026-12-02T12:00:00Z', comment: 'First assignment only',
    }] }).mockResolvedValueOnce({ data: { items: [{
      id: 'action-1', action_type: 'manual_review', closed_at: '2026-12-02T11:00:00Z',
      resolution: 'manual', resolution_note: 'Reviewed this assignment only',
    }], next_cursor: null } }).mockResolvedValueOnce({ data: [{
      id: 'action-2', action_type: 'reminder', issue_type: 'overdue',
      owner_name: 'Synthetic owner', due_at: null, comment: 'Second assignment only',
    }] });
    const { rerender } = render(<EnrollmentActions key="one" courseId="course-1" enrollmentId="enrollment-1" canCreatePlan />);
    expect(await screen.findByText('First assignment only')).toBeVisible();
    expect(screen.getByText('Synthetic owner')).toBeVisible();
    fireEvent.click(screen.getByRole('button', { name: /Record outcome|Зафиксировать результат|Нәтижені тіркеу/ }));
    fireEvent.change(screen.getByRole('combobox'), { target: { value: 'manual' } });
    const confirm = screen.getByRole('button', { name: /Close action|Закрыть действие|Әрекетті жабу/ });
    expect(confirm).toBeDisabled();
    fireEvent.change(screen.getByRole('textbox'), { target: { value: 'Reviewed this assignment only' } });
    fireEvent.click(confirm);

    expect(await screen.findByText('Reviewed this assignment only', { selector: 'p' })).toBeVisible();
    expect(screen.queryByText('First assignment only')).not.toBeInTheDocument();
    expect(apiMock.post).toHaveBeenCalledWith('/v1/admin/learning-actions/enrollments/enrollment-1/action-1/close', {
      resolution: 'manual', note: 'Reviewed this assignment only',
    });

    rerender(<EnrollmentActions key="two" courseId="course-1" enrollmentId="enrollment-2" canCreatePlan />);
    expect(await screen.findByText('Second assignment only')).toBeVisible();
    expect(screen.queryByText('Reviewed this assignment only')).not.toBeInTheDocument();
    expect(apiMock.get).toHaveBeenLastCalledWith('/v1/admin/learning-actions/enrollments/enrollment-2/open', expect.any(Object));
  });
});
