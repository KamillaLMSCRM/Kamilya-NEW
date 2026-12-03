from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.modules.courses import question_correction as correction


def make_context():
    tenant, actor, course_id, quiz_id, question_id, release_id = (uuid4() for _ in range(6))
    snapshot = {'modules': [{'lessons': [{'quizzes': [{'id': str(quiz_id), 'questions': [{'id': str(question_id)}]}]}]}]}
    release = SimpleNamespace(id=release_id, snapshot=snapshot, snapshot_sha256=correction.canonical_json_sha256(snapshot), version=1)
    course = SimpleNamespace(id=course_id, status='published', delivery_type='native', current_release_id=release_id)
    request = correction.QuestionCorrectionRequest(quiz_id=quiz_id, question_id=question_id, content_release_id=release_id)
    db = SimpleNamespace(scalar=AsyncMock(side_effect=[course, release, None]), get=AsyncMock(), commit=AsyncMock())
    return db, course, release, request, tenant, actor


@pytest.mark.asyncio
async def test_checked_correction_returns_ids_of_the_copy(monkeypatch):
    db, course, release, req, tenant, actor = make_context()
    draft_id, quiz_id, question_id = uuid4(), uuid4(), uuid4()
    copied = SimpleNamespace(source_analysis={'other_metadata': True})
    db.get.return_value = copied
    clone = AsyncMock(return_value=SimpleNamespace(course_id=draft_id, node_mapping={
        str(req.quiz_id): str(quiz_id), str(req.question_id): str(question_id),
    }))
    monkeypatch.setattr(correction, '_clone_course', clone)
    monkeypatch.setattr(correction, 'build_course_release_snapshot', AsyncMock(return_value=release.snapshot))
    monkeypatch.setattr(correction, 'assert_can_create_courses', AsyncMock())
    monkeypatch.setattr(correction, 'log_action', AsyncMock())

    result = await correction.prepare_question_correction(db, tenant, actor, course.id, req)

    assert (result.course_id, result.quiz_id, result.question_id) == (draft_id, quiz_id, question_id)
    assert copied.source_analysis['other_metadata'] is True
    assert copied.source_analysis['question_correction']['content_release_id'] == str(release.id)
    assert clone.await_args.kwargs['same_source_copy'] is True
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
@pytest.mark.parametrize('condition,expected_status,code', [
    ('wrong_question', 404, 'correction_question_not_found'),
    ('old_release', 409, 'correction_release_not_current'),
    ('unpublished_changes', 409, 'correction_release_changed'),
])
async def test_question_correction_fails_closed(monkeypatch, condition, expected_status, code):
    db, course, release, req, tenant, actor = make_context()
    if condition == 'wrong_question':
        req.question_id = uuid4()
    if condition == 'old_release':
        course.current_release_id = uuid4()
    clone = AsyncMock()
    monkeypatch.setattr(correction, '_clone_course', clone)
    monkeypatch.setattr(correction, 'build_course_release_snapshot', AsyncMock(return_value={'different': True}))

    with pytest.raises(HTTPException) as error:
        await correction.prepare_question_correction(db, tenant, actor, course.id, req)

    assert error.value.status_code == expected_status
    assert error.value.detail['code'] == code
    clone.assert_not_awaited()
    db.commit.assert_not_awaited()
