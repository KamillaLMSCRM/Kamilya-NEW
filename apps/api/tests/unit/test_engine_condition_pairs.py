import copy

import pytest

from app.modules.ai.v3.simple_final_assessment import compact_final_questions


def pair(language, same_time):
    if language == "kk":
        fact = "Қойма қызметкері жүкті түсіруден {} жүкқұжат пен пломба нөмірлерін тексереді. "
        before, after = "бұрын", "кейін"
        q1, q2 = "Журналға нені жазуы керек?", "Тексеріс нәтижесін қалай рәсімдеуі керек?"
        options = ["Екі нөмірді", "Тек пломба нөмірін", "Тек жүкқұжат нөмірін"]
        action = "Актіге қол қойып, {} журналға жазу"
    else:
        fact = "Сотрудник склада сверяет номера накладной и пломбы {} разгрузки. "
        before, after = "до", "после"
        q1, q2 = "Что он должен записать в журнал?", "Как он должен оформить результат проверки?"
        options = ["Оба номера", "Только номер пломбы", "Только номер накладной"]
        action = "Подписать акт и записать {} в журнал"
    base = {"source_refs": ["R1"], "correct_index": 0}
    first = dict(base, id="before", prompt=fact.format(before) + q1, choices=options)
    second = dict(
        base,
        id="other",
        prompt=fact.format(before if same_time else after) + q2,
        choices=[action.format(c.lower()) for c in options],
    )
    return {"lessons": [{"questions": [first, second]}]}


@pytest.mark.parametrize("language", ["ru", "kk"])
@pytest.mark.parametrize("same", [True, False])
def test_shared_answer_is_not_enough_to_remove_a_temporal_decision(language, same):
    course = pair(language, same)
    original = copy.deepcopy(course)
    removed = compact_final_questions(course)
    assert len(removed) == int(same)
    if same:
        assert removed[0]["question"] == original["lessons"][0]["questions"][0]
        assert removed[0]["retained_question_id"] == "other"
        assert course["lessons"][0]["questions"] == original["lessons"][0]["questions"][1:]
    else:
        assert course == original
    assert compact_final_questions(course) == []


@pytest.mark.parametrize(
    ("language", "before", "after"),
    [
        ("ru", "до разгрузки", "до погрузки"),
        ("ru", "Сотрудник склада", "Начальник склада"),
        ("kk", "түсіруден", "тиеуден"),
        ("kk", "қызметкері", "басшысы"),
        ("ru", "до разгрузки", "за 1 день до разгрузки"),
        ("ru", "сверяет", "исправляет"),
        ("ru", "до разгрузки", "до разгрузки только при отказе"),
        ("kk", "нөмірлерін", "нөмірлерін тек кешке"),
    ],
)
def test_different_conditions_preserve_both_cards(language, before, after):
    course = pair(language, True)
    peer = course["lessons"][0]["questions"][1]
    assert before in peer["prompt"]
    peer["prompt"] = peer["prompt"].replace(before, after)
    original = copy.deepcopy(course)
    assert not compact_final_questions(course)
    assert course == original


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("До подписания акта", "После подписания акта"),
        ("За 1 месяц", "За 1 день"),
        ("Для кассира", "Для директора"),
        ("Если нет расхождений", "Если есть расхождения"),
        ("Если акт принят", "Если акт отклонён"),
    ],
)
def test_conditions_after_first_period(first, second):
    course = pair("ru", True)
    for card, condition in zip(course["lessons"][0]["questions"], [first, second], strict=True):
        card["prompt"] = card["prompt"].replace(". ", f". {condition}. ")
    assert not compact_final_questions(course)


def test_open_issue_protects_target():
    course = pair("kk", True)
    assert not compact_final_questions(course, protected={"before"})
