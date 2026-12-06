"""Contract tests for the Kazakhstan compliance blueprint catalogue."""

import pytest

from app.modules.courses.blueprint_catalog import LOCAL_RULES_BLUEPRINT_ID, get_blueprint
from app.modules.courses.blueprint_service import calculate_adaptation, get_catalog

BLUEPRINT_IDS = (
    "kz-information-security-awareness",
    "kz-finance-information-security",
    "kz-occupational-safety-induction",
    "kz-fire-safety-instruction",
    LOCAL_RULES_BLUEPRINT_ID,
)


@pytest.mark.parametrize("locale", ["ru", "kk"])
def test_compliance_catalog_has_stable_localized_blueprints(locale: str) -> None:
    items = get_catalog(locale, include_financial=True)

    assert len(items) == len(BLUEPRINT_IDS)
    assert {item.id for item in items} == set(BLUEPRINT_IDS)
    assert {item.locale for item in items} == {locale}

    for item in items:
        payload = item.model_dump()
        assert payload["compliance_mode"] in {"lms_only", "blended", "external_certified"}
        assert payload["applicability"]
        assert payload["tags"]
        assert payload["legal_basis"]
        assert "base_blueprint_id" in payload
        assert payload["checklist"]
        assert all(checklist_item["title"] for checklist_item in payload["checklist"])
        assert all(checklist_item["answer_placeholder"] for checklist_item in payload["checklist"])
        assert all(checklist_item["example_answer"] for checklist_item in payload["checklist"])
        assert all(
            checklist_item["example_answer"] != checklist_item["answer_placeholder"]
            for checklist_item in payload["checklist"]
        )


def test_finance_overlay_has_universal_base_without_id_collision() -> None:
    universal = get_blueprint("ru", blueprint_id="kz-information-security-awareness")
    finance = get_blueprint("ru", blueprint_id="kz-finance-information-security")

    assert universal["base_blueprint_id"] is None
    assert finance["base_blueprint_id"] == universal["id"]
    assert finance["id"] != finance["base_blueprint_id"]
    assert finance["id"] in BLUEPRINT_IDS


@pytest.mark.parametrize(
    "blueprint_id",
    [
        "kz-occupational-safety-induction",
        "kz-fire-safety-instruction",
    ],
)
def test_practical_and_workplace_gates_are_explicit(blueprint_id: str) -> None:
    for locale in ("ru", "kk"):
        blueprint = get_blueprint(locale, blueprint_id=blueprint_id)
        text = " ".join(blueprint["limitations"]).lower()

        assert any(token in text for token in ("практи", "workplace", "практик", "жұмыс ор"))
        assert any(token in text for token in ("рабоч", "workplace", "жұмыс ор", "өндір"))


@pytest.mark.parametrize(
    "blueprint_id",
    [
        "kz-occupational-safety-induction",
        "kz-fire-safety-instruction",
    ],
)
@pytest.mark.parametrize("locale", ["ru", "kk"])
def test_generic_assessments_are_localized_and_meaningful(
    blueprint_id: str,
    locale: str,
) -> None:
    blueprint = get_blueprint(locale, blueprint_id=blueprint_id)
    forbidden_choices = {
        "ru": {"Иә", "Жоқ", "Белгісіз"},
        "kk": {"Да", "Нет", "Неизвестно"},
    }[locale]

    for lesson in blueprint["lessons"]:
        assert len(lesson["questions"]) == 1
        question, choices, correct_index, explanation = lesson["questions"][0]
        assert question.endswith("?")
        assert question != f"{lesson['title']}?"
        assert len(choices) >= 3
        assert len(set(choices)) == len(choices)
        assert not forbidden_choices.intersection(choices)
        assert 0 <= correct_index < len(choices)
        assert explanation


def test_russian_fire_alarm_question_has_a_safe_action_answer() -> None:
    blueprint = get_blueprint("ru", blueprint_id="kz-fire-safety-instruction")
    alarm_lesson = next(
        lesson for lesson in blueprint["lessons"] if lesson["id"] == "local_risks"
    )
    question, choices, correct_index, _ = alarm_lesson["questions"][0]

    assert question == "Когда сотруднику допустимо использовать огнетушитель?"
    assert choices[correct_index] == (
        "Только если это разрешено, безопасно и сотрудник обучен"
    )


def test_readiness_requires_every_required_tenant_answer() -> None:
    blueprint = get_blueprint("ru", blueprint_id="kz-fire-safety-instruction")

    readiness, completed, missing = calculate_adaptation(blueprint, {})
    assert readiness < 100
    assert completed == []
    assert missing == [item["id"] for item in blueprint["checklist"] if item["required"]]

    answers = {item["id"]: f"Tenant rule for {item['id']}" for item in blueprint["checklist"]}
    readiness, completed, missing = calculate_adaptation(blueprint, answers)
    assert readiness == 100
    assert completed == [item["id"] for item in blueprint["checklist"]]
    assert missing == []


def test_local_rules_locales_preserve_lesson_structure_and_answer_keys() -> None:
    russian = get_blueprint("ru", blueprint_id=LOCAL_RULES_BLUEPRINT_ID)
    kazakh = get_blueprint("kk", blueprint_id=LOCAL_RULES_BLUEPRINT_ID)
    assert [lesson["id"] for lesson in russian["lessons"]] == [
        lesson["id"] for lesson in kazakh["lessons"]
    ] == ["find_rule", "apply_rule", "confirm_revision"]
    for blueprint in (russian, kazakh):
        assert len(blueprint["checklist"]) == 4
        assert len(blueprint["lessons"]) == 3
        assert sum(len(lesson["questions"]) for lesson in blueprint["lessons"]) == 6
        assert any(
            item.id == LOCAL_RULES_BLUEPRINT_ID
            for item in get_catalog(blueprint["locale"], include_financial=False)
        )
    for ru_lesson, kk_lesson in zip(russian["lessons"], kazakh["lessons"], strict=True):
        assert ru_lesson["title"] != kk_lesson["title"]
        assert ru_lesson["content"] != kk_lesson["content"]
        for ru, kk in zip(ru_lesson["questions"], kk_lesson["questions"], strict=True):
            assert ru[0] != kk[0]
            assert ru[2] == kk[2]
            assert len(set(ru[1])) == len(set(kk[1])) == 4
