from collections import Counter
from typing import Any

from app.modules.courses.release_service import canonical_json_sha256


def select_question_variant(
    questions: list[dict[str, Any]], config: dict[str, Any], seed: dict[str, Any],
    previous_ids: list[str] | None = None,
) -> list[dict[str, Any]]:
    def rank(question: dict[str, Any]) -> str:
        return canonical_json_sha256({'seed': seed, 'question_id': str(question['id'])})

    ranked = sorted(questions, key=rank)
    by_id = {str(question['id']): question for question in ranked}
    mandatory = set(config.get('mandatory_question_ids', []))
    quotas = config.get('topic_quotas', {})
    count = config['question_count']
    if not mandatory <= by_id.keys() or not len(mandatory) <= count <= len(by_id) or len(by_id) != len(questions):
        raise ValueError('Variant configuration does not match its published question bank')

    chosen = set(mandatory)
    topic_counts = Counter(by_id[id_].get('pool_group') for id_ in chosen)
    for topic, quota in sorted(quotas.items()):
        required = max(0, quota - topic_counts[topic])
        eligible = [str(question['id']) for question in ranked
                    if question.get('pool_group') == topic and str(question['id']) not in chosen]
        if required > len(eligible) or len(chosen) + required > count:
            raise ValueError('Variant topic quota cannot be fulfilled')
        chosen.update(eligible[:required])

    remaining = [str(question['id']) for question in ranked if str(question['id']) not in chosen]
    chosen.update(remaining[:count - len(chosen)])
    if previous_ids is not None and chosen == set(previous_ids):
        topic_counts = Counter(by_id[id_].get('pool_group') for id_ in chosen)
        for incoming in (id_ for id_ in by_id if id_ not in chosen):
            new_topic = by_id[incoming].get('pool_group')
            outgoing = next((id_ for id_ in by_id if id_ in chosen and id_ not in mandatory and (
                by_id[id_].get('pool_group') == new_topic
                or topic_counts[by_id[id_].get('pool_group')] > quotas.get(by_id[id_].get('pool_group'), 0)
            )), None)
            if outgoing is not None:
                chosen.remove(outgoing)
                chosen.add(incoming)
                break

    return [question for question in ranked if str(question['id']) in chosen]
