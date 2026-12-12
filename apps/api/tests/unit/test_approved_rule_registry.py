import copy
import hashlib
import json
from dataclasses import replace

import pytest

from app.modules.ai.v3.practical_contract import _digest, build_practical_source_packet
from app.modules.ai.v3.rule_links import Evidence, link
from app.modules.ai.v3.rule_registry import _segments, shadow_registry
from app.modules.ai.v3.rule_signals import signals, tokens
from app.modules.source_editorial_review.domain import render_text
from tests.unit.test_v3_simple_source_unit import corpus_for


def observe(source, lesson, quiz=None, *, corpus=None):
    corpus = corpus or corpus_for(source)
    packet = build_practical_source_packet(corpus)
    refs = [block.block_id for block in packet.blocks]
    questions = []
    if quiz:
        questions.append({"id": "q", "prompt": "Что указано в документе?", "choices": ["СКРЫТЫЙ ВАРИАНТ", quiz],
                          "correct_index": 1, "explanation": "Пример пояснения.", "source_refs": refs})
    course = {"lessons": [{"id": "L", "content": lesson, "questions": questions}]}
    saved = copy.deepcopy(course)
    result = shadow_registry(packet, corpus, course, {"L": refs}, _digest(course))
    assert course == saved
    return result


@pytest.mark.parametrize(("source", "claim", "feature"), [
    ("Срок хранения 30 дней.", "Срок хранения один месяц.", "units"),
    ("Сақтау мерзімі 30 күн.", "Сақтау мерзімі 3 ай.", "numbers"),
    ("Сотрудник сверяет номера до разгрузки.", "Сотрудник сверяет номера после разгрузки.", "temporal"),
    ("Қызметкер жүкті түсіруден бұрын тексереді.", "Қызметкер жүкті түсіргеннен кейін тексереді.", "temporal"),
    ("Директор подписывает акт.", "Кассир подписывает акт.", "actor"),
    ("Сотрудник не передаёт данные.", "Сотрудник передаёт данные.", "negation"),
    ("Удержание не более 10%.", "Удержание не менее 10%.", "temporal"),
    ("Ставка 10%.", "Ставка 15%.", "numbers"),
    ("Кассир хранит чеки, кроме копий.", "Кассир хранит чеки.", "exception"),
    ("Срок возврата 30 дней после погашения.", "Срок возврата 30 дней после погашения плюс месяц.", "units"),
    ("| Пломба | 10% |", "| Пломба | 11% |", "numbers"),
    ("Басшы құжатты тексереді.", "Қызметкер құжатты тексереді.", "actor"),
])
def test_mutated_claim_is_never_a_literal_match(source, claim, feature):
    good = observe(source, source)
    assert good["rules"][0]["coverage"] == "literal"
    report = observe(source, claim)
    assert report["rules"][0]["coverage"] == "review"
    change = report["claims"][0]
    assert change["status"] == "changed" and feature in change["differences"]
    assert report["summary"]["without_literal_lesson"] == 1
    assert report["summary"]["without_literal_source"] == 1


def test_coverage_is_bidirectional_and_distinguishes_quiz_only_and_unlinked():
    a, b, c = "Сотрудник принимает товар.", "Кассир хранит чек.", "Срок хранения 30 дней."
    source = a + "\r\n\r\n" + b + "\n" + c
    report = observe(source, a + " Бухгалтер подписывает журнал.", b)
    assert report["advisory"] is True and report["status"] == "observed"
    assert [r["coverage"] for r in report["rules"]] == ["literal", "quiz_only", "missing"]
    assert [source[r["start"]:r["end"]] for r in report["rules"]] == [a, b, c]
    assert report["claims"][1]["status"] == "unlinked"
    assert [row["field"] for row in report["claims"]] == ["lesson", "lesson", "prompt", "answer", "explanation"]
    encoded = json.dumps(report, ensure_ascii=False)
    assert "СКРЫТЫЙ" not in encoded and "Кассир" not in encoded
    assert report["rules"][1]["quiz_matches"] == [3]
    assert observe(source, a + " Бухгалтер подписывает журнал.", b) == report


def test_approval_decisions_are_mapped_to_the_working_coordinates():
    raw = "Срок хранения 10 дней. Директор проверяет заявку."
    corpus = corpus_for(raw)
    doc = corpus.documents[0]
    start = raw.index("10")
    edit = {"start": start, "end": start+2, "id": "item", "before": "10", "after": "тридцать"}
    working, spans = render_text(raw, [edit])
    decision = {"start": start, "end": start+2, "quote": "10", "decision": "replace", "item_id": "item", "reason": "PRIVATE"}
    kept = dict(decision, start=None, end=None, quote="", decision="keep", item_id="global")
    approval = replace(doc.editorial_document, working_text=working, spans=tuple(spans),
                       working_sha256=hashlib.sha256(working.encode()).hexdigest(), decision_context=(decision, kept))
    corpus = replace(corpus, documents=(replace(doc, source_text=working, editorial_document=approval),))
    report = observe(working, working, corpus=corpus)
    assert report["rules"][0]["decisions"][0]["decision"] == "replace"
    assert not report["rules"][1]["decisions"]
    assert len(report["documents"][0]["unlocated"]) == 1
    assert "PRIVATE" not in json.dumps(report)


def test_lost_scope_is_not_permission_to_search_other_blocks():
    text = "Сотрудник проверяет чек."
    rules = [Evidence("a", text), Evidence("b", text), Evidence("c", "30 дней")]
    assert link(rules, [(text, refs) for refs in [(), ("x",), ("a", "b"), ("b", "b")]]) == [
        ("unlinked", None), ("unlinked", None), ("ambiguous", None), ("literal", 1)]
    assert link(rules, [("30 дней", ("c",))]) == [("unlinked", None)]
    assert link(rules, [("Сотрудник проверяет бланк.", ("a",))]) == [("uncertain", 0)]
    assert link(rules, [("Кассир проверяет чек.", ("b", "a"))]) == [("ambiguous", None)]


def test_offset_and_number_order():
    assert tokens("Ставка <= 1,5% / 30 дней") == ("ставка", "<=", "1,5", "%", "/", "30", "дней")
    assert signals("Ставка 1,5%.")["numbers"] == ("1,5",)
    text = "\n\n  Цена 1.5%.  Срок 10 дней.\r\n\r\nСрок 20 дней. \n"
    parts = _segments(text)
    assert len(parts) == 3
    assert all(text[a:b] == statement for a, b, statement in parts)


def test_wrong_owner_and_stale_draft_return_no_claims():
    corpus = corpus_for("Сотрудник проверяет чек.")
    packet = build_practical_source_packet(corpus)
    for current, digest in [(replace(corpus, tenant_id="other"), _digest({})), (corpus, "x")]:
        report = shadow_registry(packet, current, {}, {}, digest)
        assert report["status"] == "unavailable" and "rules" not in report


def test_exhaustion_does_not_report_a_clean_course(monkeypatch):
    import app.modules.ai.v3.rule_links as links

    monkeypatch.setattr(links, "_MAX_COMPARISONS", 0)
    report = observe("Сотрудник проверяет чек.", "Сотрудник проверяет чек.")
    assert report["status"] == "limit"
    assert "summary" not in report


@pytest.mark.parametrize(("source", "changed", "reworded"), [
    ("Менеджер согласует скидку семьдесят процентов на обучение.",
     "Менеджер согласует скидку семнадцать процентов на обучение.",
     "Скидку на обучение в размере семидесяти процентов согласует менеджер."),
    ("Қызметкер отыз күн ішінде тест тапсырады.",
     "Қызметкер үш күн ішінде тест тапсырады.",
     "Отыз күн ішінде қызметкер тест тапсырады."),
    ("Бөлім басшысы қызметкерге тәлімгерді бірінші аптада тағайындайды.",
     "Бөлім басшысы қызметкерге тәлімгерді бірінші айда тағайындайды.",
     "Бірінші аптада қызметкерге тәлімгерді бөлім басшысы тағайындайды."),
])
def test_localized_change_and_rewording(source, changed, reworded):
    assert observe(source, changed)["claims"][0]["status"] == "changed"
    assert observe(source, reworded)["claims"][0]["status"] in {"uncertain", "unlinked"}
