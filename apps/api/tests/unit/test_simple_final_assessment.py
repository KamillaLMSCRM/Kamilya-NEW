from copy import deepcopy

import pytest

from app.modules.ai.v3.simple_final_assessment import compact_final_questions


def cards():
    return [
        {
            "id": "record",
            "prompt": "При осмотре номера на накладной и бирке расходятся. Какие сведения кладовщик записывает в журнал?",
            "choices": ["Только номер с бирки.", "Только номер из накладной.", "Оба номера."],
            "correct_index": 2,
            "source_refs": ["source-1"],
        },
        {
            "id": "procedure",
            "prompt": "Номера в грузовой накладной и на бирке ящика расходятся. Какой порядок действий должен выполнить кладовщик?",
            "choices": [
                "Поместить ящик в зону проверки, записать оба номера в журнал, сообщить начальнику смены и не подменять номер на бирке.",
                "Поместить ящик в зону проверки, записать в журнал только номер с бирки, сообщить начальнику смены и не подменять номер на бирке.",
                "Исправить номер на бирке по накладной, записать оба номера в журнал и направить ящик в зону хранения.",
            ],
            "correct_index": 0,
            "source_refs": ["source-1"],
        },
    ]


def test_final_assessment_removes_only_the_card_whose_distinction_is_already_tested():
    short, long = cards()
    other = {**short, "id": "other", "source_refs": ["source-2"]}
    original = {"lessons": [{"title": "Course", "content": "Lesson", "questions": [short, other, long]}]}
    saved = deepcopy(original)
    removed = compact_final_questions(saved)
    assert removed == [{"question": short, "retained_question_id": "procedure", "reason": "same_answer_distinction"}]
    assert saved["lessons"] == [{**original["lessons"][0], "questions": [other, long]}]
    assert original["lessons"][0]["questions"] == [short, other, long]


@pytest.mark.parametrize("change", ["distinct-condition", "distinct-source", "only-mentions"])
def test_final_assessment_keeps_distinct_questions(change):
    short, long = cards()
    if change == "distinct-condition":
        short["prompt"] = short["prompt"].replace("При осмотре", "После исправления")
    elif change == "distinct-source":
        short["source_refs"] = ["source-2"]
    else:
        # The longer question mentions the same record, but never tests the
        # choice between recording both numbers and recording just one.
        long["choices"][1] = long["choices"][1].replace("только номер с бирки", "оба номера").replace(
            "сообщить начальнику смены", "закрыть журнал"
        )
    course = {"lessons": [{"questions": [short, long]}]}
    assert compact_final_questions(course) == []
    assert course["lessons"][0]["questions"] == [short, long]
