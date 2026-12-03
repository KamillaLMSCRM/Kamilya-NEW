from uuid import uuid4

import pytest

from app.modules.knowledge_checks.service import select_variant
from app.modules.quizzes.service import score_released_variant
from app.modules.quizzes.variant_selection import select_question_variant


def question(topic):
    return {'id': str(uuid4()), 'text': 'Which action is required?', 'type': 'MCQ', 'points': 1,
            'pool_group': topic, 'order_index': 0, 'choices': [
                {'id': str(uuid4()), 'text': 'Required', 'is_correct': True, 'order_index': 0},
                {'id': str(uuid4()), 'text': 'Optional', 'is_correct': False, 'order_index': 1},
            ]}


def test_variants_honor_mandatory_and_topic_quotas_and_avoid_repeating_a_feasible_set():
    mandatory = question('safety')
    bank = [mandatory, question('inspection'), question('inspection'), question('reports')]
    config = {'question_count': 2, 'topic_quotas': {'inspection': 1}, 'mandatory_question_ids': [mandatory['id']]}
    first = select_question_variant(bank, config, {'attempt': 1})
    before = [item['id'] for item in first]
    # The same seed intentionally proposes the previous set before the diversity check.
    second = select_question_variant(bank, config, {'attempt': 1}, before)
    assert {item['pool_group'] for item in second} == {'safety', 'inspection'}
    assert mandatory in second
    assert {item['id'] for item in second} != set(before)
    assert select_question_variant(bank, config, {'attempt': 1}, before) == second


def test_mandatory_and_topic_quotas_cannot_jointly_request_more_questions_than_the_variant():
    mandatory = question('safety')
    with pytest.raises(ValueError, match='quota'):
        select_question_variant([mandatory, question('inspection'), question('inspection')], {
            'question_count': 2, 'topic_quotas': {'inspection': 2}, 'mandatory_question_ids': [mandatory['id']],
        }, {})


def test_course_grading_uses_the_frozen_selected_set_and_checks_question_identity():
    first, other = question('safety'), question('inspection')
    bank = {'id': str(uuid4()), 'title': 'Practice', 'pass_score': 80, 'time_limit': None,
            'attempt_limit': 3, 'deferral_days': 7, 'questions': [first, other]}
    valid = {'question_id': first['id'], 'selected_choice_ids': [first['choices'][0]['id']]}
    assert score_released_variant(bank, [first], [valid]).score_percent == 100
    with pytest.raises(ValueError, match='unknown=1'):
        score_released_variant(bank, [first], [valid, {'question_id': other['id'], 'selected_choice_ids': []}])


def test_standalone_selection_preserves_original_choice_order_and_legacy_shape():
    bank = {'questions': [question('safety'), question('safety')]}
    assert select_variant(bank, 1) is bank
    bank['variant_config'] = {'question_count': 1}
    first = select_variant(bank, 1)
    second = select_variant(bank, 2, first)
    assert first['variant_selection']['question_ids'] != second['variant_selection']['question_ids']
    for selection in (first, second):
        assert 'variant_config' not in selection
        assert selection['questions'][0] in bank['questions']
