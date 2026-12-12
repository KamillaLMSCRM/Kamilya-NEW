"""Frozen V9 teaching flow, one visible-card review and one scoped correction."""
from __future__ import annotations

import copy
import re
from dataclasses import replace
from typing import Any, cast

from app.modules.ai.v3.batch_review_response_schema import _matches
from app.modules.ai.v3.practical_contract import _digest, validate_practical_course
from app.modules.ai.v3.practical_editorial_contract import compile_editorial_review
from app.modules.ai.v3.practical_model_view import PracticalModelView
from app.modules.ai.v3.simple_card_editorial_review import card_editorial_review_request, compile_card_editorial_review
from app.modules.ai.v3.simple_course_editor import SimpleCourseResult, _changes
from app.modules.ai.v3.simple_course_editor_v9 import run_simple_course_editor_v9
from app.modules.ai.v3.simple_editor_findings import compile_finding_dispositions, inventory
from app.modules.ai.v3.simple_postedit_cards import (
    apply_postedit_cards,
    prepare_postedit_cards,
    restore_postedit_source_order,
)

POST_KEY = 'postedit_card_review'
POST_POLICY = 'simple-postedit-card-review-v1'
_PERCENTAGE = re.compile(r'(?<![\w.,+\-−])(?P<sign>[+\-−]?)(?P<whole>[0-9]+)(?:[.,](?P<fraction>[0-9]+))?\s*%')


def _cards(course: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {q['id']: q for lesson in course['lessons'] for q in lesson['questions']}


def _question_findings(review: dict[str, Any]) -> list[dict[str, Any]]:
    return [f for f in review['findings'] if f['domain'] == 'assessment' and f['severity'] == 'material'
            and f['target']['kind'] == 'question']


def _equivalent_percentage_choices(choices: list[str]) -> bool:
    def normalized_percentage(match: re.Match[str]) -> str:
        whole = match['whole'].lstrip('0') or '0'
        fraction = (match['fraction'] or '').rstrip('0')
        sign = '-' if match['sign'] in ('-', '−') and (whole != '0' or fraction) else ''
        return sign + whole + ('.' + fraction if fraction else '') + '%'

    signatures = {_PERCENTAGE.sub(normalized_percentage, choice.strip().casefold()) for choice in choices}
    return len(signatures) < len(choices)


def _record_equivalent_percentage_findings(review: dict[str, Any], course: dict[str, Any]) -> None:
    flagged = {row['target']['id'] for row in _question_findings(review)}
    for question_id, question in _cards(course).items():
        if question_id in flagged or not _equivalent_percentage_choices(question['choices']):
            continue
        review['findings'].append({
            'domain': 'assessment', 'severity': 'material', 'target': {'kind': 'question', 'id': question_id},
            'problem': 'Two choices differ only in the representation of the same percentage.',
            'basis': 'A percentage keeps the same numeric value when its trailing fractional zeros are removed.',
            'correction': 'Use meaningfully distinct choices. Preserve the exact source display in the key and '
                          'make any requirement to copy it explicit in the prompt.',
            'source_refs': copy.deepcopy(question['source_refs']),
        })


def _application_findings(review: dict[str, Any], operational: bool) -> list[dict[str, Any]]:
    return [f for f in review['findings']
        if (f['domain'] == 'assessment' and f['target']['kind'] == 'question')
        or (f['domain'] == 'source' and f['target']['kind'] == 'source')
        or (operational and f['domain'] == 'content' and f['target']['kind'] == 'lesson')]


def _revalidated_parent(base: SimpleCourseResult, final: dict[str, Any], packet: Any) -> dict[str, Any]:
    review = copy.deepcopy(base.review)
    receipt = review.get('revision_receipt')
    if final == base.course or not isinstance(receipt, dict):
        return review
    old = receipt.get('review_finding_dispositions', [])
    if old:
        fields = ('id', 'finding', 'origins', 'source_fingerprint', 'draft_fingerprint')
        items = [{key: row[key] for key in fields} for row in old]
        decisions = [row['decision'] for row in old if row.get('decision')]
        updated = compile_finding_dispositions(items, decisions, packet, base.draft, final)
        receipt['pre_postedit_finding_dispositions'] = copy.deepcopy(old)
        receipt['review_finding_dispositions'] = updated
        pending = {row['id']: row for row in receipt.get('unapplied_review_findings', [])}
        for row in updated:
            identity = 'simple-v9-unapplied-' + row['id']
            if not row['model_resolved']:
                pending[identity] = {**copy.deepcopy(row), 'id': identity}
        if pending:
            receipt['unapplied_review_findings'] = list(pending.values())
    return review


async def complete_card_review_v10(packet: Any, corpus: Any, intent: Any, base: SimpleCourseResult,
                                   stage: Any, *, additional_stage_callback: Any = None,
                                   operational_review: bool = False, audit_card_premises: bool = False,
                                   blind_language: str | None = None, repair_card_repeats: bool = False) -> SimpleCourseResult:
    from app.modules.ai.v3 import simple_blind_answers as blind

    before = validate_practical_course(base.course, packet)
    comparison = None
    protected: dict[str, int] = {}
    view = PracticalModelView(packet)
    context: Any
    if operational_review:
        from app.modules.ai.v3.simple_operational_review import operational_review_request
        messages, fmt, context = operational_review_request(packet, corpus, intent, before)
    else:
        messages, fmt, context = card_editorial_review_request(packet, corpus, intent, before, base.lesson_sources)
    before_fp = _digest(before)

    def review_valid(value: Any) -> dict[str, Any]:
        if not _matches(value, fmt['json_schema']['schema']):
            raise ValueError('simple_v10_review_shape_invalid')
        canonical = view.decode(value)
        compile_editorial_review(canonical, packet, before)
        return cast(dict[str, Any], canonical)

    if blind_language and operational_review and audit_card_premises:
        blind.focus(messages, packet, corpus, before, base.lesson_sources, before_fp, view)
    bank_group = 'practical:simple:review-bank:v10:' + packet.fingerprint + ':unit=' + before_fp
    wire = await stage('review', bank_group, messages, fmt, review_valid)
    canonical_review = review_valid(wire)
    scope_status = 'valid'
    try:
        if not operational_review:
            canonical_review = compile_card_editorial_review(wire, packet, before, context)
    except ValueError as exc:
        if str(exc) != 'simple_card_finding_scope_invalid':
            raise
        # An unsupported finding cannot suppress independent valid question findings.
        scope_status = 'partial'
    premise_review = None
    if operational_review and audit_card_premises:
        from app.modules.ai.v3.simple_operational_review import card_premise_review_request

        if additional_stage_callback:
            await additional_stage_callback()
        premise_messages = card_premise_review_request(
            messages, {row['lesson_id']: (view.encode(row) if blind_language else row)['source_refs']
                       for row in base.lesson_sources},
        )

        if blind_language:
            premise_messages = blind.project(premise_messages)

        def premise_valid(value: Any) -> dict[str, Any]:
            checked = review_valid(value)
            if checked['source_notes'] or _question_findings(checked) != checked['findings']:
                raise ValueError('simple_v12_card_premise_scope_invalid')
            return checked

        # The V12 literal projection binds each distinct prompt and its input to its own journal key.
        premise_wire = await stage('review', bank_group, premise_messages, fmt, premise_valid)
        premise_review = premise_valid(premise_wire)
        canonical_review['findings'].extend(premise_review['findings'])
    if operational_review:
        _record_equivalent_percentage_findings(canonical_review, before)
    if blind_language and premise_review is not None:
        flagged = {row['target']['id'] for row in _question_findings(canonical_review)}
        comparison = blind.compare(premise_review['summary'], list(_cards(before).values()),
                                   canonical_review['findings'], flagged, blind_language)
        protected = dict(comparison['conflicts'])
    application_review = copy.deepcopy(canonical_review)
    application_review['findings'] = _application_findings(canonical_review, operational_review)
    # A question reviewer has no authority to replace unchanged lesson references.
    application_review['narrative_sources'] = {row['lesson_id']: copy.deepcopy(row['source_refs'])
                                              for row in base.lesson_sources}
    allowed = {f['target']['id'] for f in _question_findings(application_review)}
    bodies = {f['target']['id'] for f in application_review['findings']
              if f['domain'] == 'content' and f['severity'] == 'material' and f['target']['kind'] == 'lesson'}
    source_observations: list[dict[str, Any]] = []
    decisions: list[dict[str, Any]] = []
    final = copy.deepcopy(before)
    status, application_error = 'not_needed', None
    repair_receipt: dict[str, Any] | None = None
    repeat_repair = None
    if allowed or bodies:
        if additional_stage_callback:
            await additional_stage_callback()
        repair_messages, repair_fmt, repair_context = prepare_postedit_cards(
            packet, corpus, intent, before, application_review, allow_lesson_bodies=operational_review)

        if protected:
            repair_messages[0]['content'] += (
                ' Recheck these possible key conflicts independently from scratch: '
                + ', '.join(sorted(protected)) + '. Never trust a suggested key. '
                'A false distractor is not a false premise. '
                'Only change correct_index and explanation when the new option is an exact full line '
                'of its own source. Copy that whole option verbatim as explanation, source_quote and final_quote '
                'using target.kind="question_explanation", target.id=question ID, choice_index=0. '
                'Never target question_choice for a key change: the choice text is unchanged. '
                'Otherwise leave it UNRESOLVED.'
            )

        def repair_valid(value: Any) -> dict[str, Any]:
            if not _matches(value, repair_fmt['json_schema']['schema']):
                raise ValueError('simple_v10_repair_shape_invalid')
            decoded = cast(dict[str, Any], view.decode(value))
            if repair_card_repeats:
                decoded = restore_postedit_source_order(decoded, repair_context['lesson_sources'])
            return decoded

        group = ('practical:simple:repair-cards:v10:' + packet.fingerprint + ':unit=' + before_fp
                 + ':proposal=' + _digest(application_review))
        proposal_wire = await stage('repair', group, repair_messages, repair_fmt, repair_valid)
        proposal = repair_valid(proposal_wire)

        # Do not give an out-of-scope proposal a second opportunity to edit the bank.
        if (repair_card_repeats and proposal['lesson_sources'] == repair_context['lesson_sources']
                and not (proposal['title_edits'] or proposal['added_lessons'])
                and all(q['id'] in allowed for q in proposal['question_edits'])):
            from app.modules.ai.v3.simple_postedit_distinct import refine_repeat_edits

            proposal, repeat_repair = await refine_repeat_edits(course=before, proposal=proposal,
                messages=repair_messages, response_format=repair_fmt, group=group, findings=repair_context['findings'],
                stage=stage, validate=repair_valid, encode=view.encode, count_stage=additional_stage_callback)
        decisions = copy.deepcopy(proposal['finding_dispositions'])
        source_observations = copy.deepcopy(proposal['source_questions'])
        try:
            envelope, repair_receipt = apply_postedit_cards(proposal, packet, before, repair_context)
            if protected:
                filtered = blind.filter_unconfirmed(proposal, _cards(before), _cards(envelope['course']),
                    repair_receipt['finding_dispositions'], protected, packet)
                if filtered is not proposal:
                    decisions = copy.deepcopy(filtered['finding_dispositions'])
                    envelope, repair_receipt = apply_postedit_cards(filtered, packet, before, repair_context)
            if operational_review and any(_equivalent_percentage_choices(q['choices'])
                    for q in _cards(envelope['course']).values() if q['id'] in allowed):
                raise ValueError('simple_v10_equivalent_percentage_choices')
            final = envelope['course']
            status = 'applied'
        except ValueError as exc:
            # Keep the completed course and proposal evidence; never apply out-of-scope edits.
            status = 'unapplied'
            repair_receipt = None
            application_error = str(exc) if str(exc).startswith('simple_') else 'simple_v10_repair_unapplied'
    review = _revalidated_parent(base, final, packet)
    old_cards = _cards(before)
    review[POST_KEY] = {
        'policy': POST_POLICY, 'source_fingerprint': packet.fingerprint,
        'pipeline_draft_fingerprint': _digest(base.draft), 'reviewed_course_fingerprint': before_fp,
        'result_fingerprint': _digest(final), 'review': canonical_review,
        'application_review': application_review, 'scope_status': scope_status,
        'application_status': status, 'application_error': application_error,
        'before_questions': {qid: copy.deepcopy(old_cards[qid]) for qid in sorted(allowed)},
        'question_fingerprints': {qid: _digest(q) for qid, q in old_cards.items()},
        'lesson_fingerprints': {lesson['id']: _digest([lesson['title'], lesson['content']]) for lesson in before['lessons']},
        'course_title_fingerprint': _digest(before['title']), 'lesson_sources_fingerprint': _digest(base.lesson_sources),
        'repair_decisions': decisions, 'repair_receipt': repair_receipt,
        'editor_source_observations': source_observations, 'semantic_approval': False,
    }
    if operational_review:
        review[POST_KEY].update({'editorial_mode': 'operational-v1',
            'before_lesson_bodies': {lesson['id']: lesson['content'] for lesson in before['lessons'] if lesson['id'] in bodies}})
    if premise_review is not None:
        review[POST_KEY]['card_premise_review'] = premise_review
    if comparison is not None:
        final_cards = _cards(final)
        comparison['confirmed_key_edits'] = [
            qid for qid, index in protected.items() if final_cards[qid]['correct_index'] == index]
        review[POST_KEY]['blind_answers'] = comparison
    if repeat_repair is not None:
        review[POST_KEY]['repeat_repair'] = repeat_repair
    review['method'] = 'unit-body-joint-editor-independent-visible-cards-v10'
    # Upstream source holds survive. A card corrector cannot create a new source-human gate.
    result = replace(base, course=final, changes=_changes(base.draft, final), review=review)
    postedit_review_state(result, packet)
    return result


def postedit_review_state(result: SimpleCourseResult, packet: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]], bool]:
    if 'source_evidence_repair' in result.review:
        from app.modules.ai.v3.simple_finding_evidence import validate_evidence
        validate_evidence(packet, result)
    post = result.review.get(POST_KEY)
    operational = isinstance(post, dict) and post.get('editorial_mode') == 'operational-v1'
    if isinstance(post, dict) and 'editorial_mode' in post and not operational:
        raise ValueError('simple_v10_postedit_mode_invalid')
    parent = result.review.get('editor_delta_receipts', {}).get('body', {})
    if parent.get('application_status') == 'applied':
        delta = parent.get('joint_delta_receipt', {})
        if delta.get('source_fingerprint') != packet.fingerprint or delta.get('draft_fingerprint') != _digest(result.draft):
            raise ValueError('simple_v10_parent_receipt_stale')
        expected_before = delta.get('result_fingerprint')
    elif parent.get('application_status') == 'unapplied':
        expected_before = _digest(result.draft)
    else:
        raise ValueError('simple_v10_parent_receipt_missing')
    if (not isinstance(post, dict) or post.get('policy') != POST_POLICY
            or post.get('source_fingerprint') != packet.fingerprint
            or post.get('pipeline_draft_fingerprint') != _digest(result.draft)
            or post.get('reviewed_course_fingerprint') != expected_before
            or post.get('result_fingerprint') != _digest(result.course)
            or post.get('lesson_sources_fingerprint') != _digest(result.lesson_sources)
            or post.get('course_title_fingerprint') != _digest(result.course['title'])):
        raise ValueError('simple_v10_postedit_receipt_stale')
    before = copy.deepcopy(result.course)
    cards = _cards(before)
    review = post['review']
    expected_application = copy.deepcopy(review)
    expected_application['findings'] = _application_findings(review, operational)
    expected_application['narrative_sources'] = {row['lesson_id']: row['source_refs'] for row in result.lesson_sources}
    if post['application_review'] != expected_application:
        raise ValueError('simple_v10_application_review_stale')
    allowed = {f['target']['id'] for f in _question_findings(post['application_review'])}
    bodies = {f['target']['id'] for f in post['application_review']['findings']
              if operational and f['domain'] == 'content' and f['severity'] == 'material'
              and f['target']['kind'] == 'lesson'}
    if operational:
        old_bodies = post.get('before_lesson_bodies')
        if (type(old_bodies) is not dict or set(old_bodies) != bodies
                or any(type(text) is not str for text in old_bodies.values())):
            raise ValueError('simple_v10_postedit_inventory_invalid')
        for lesson in before['lessons']:
            if lesson['id'] in bodies:
                lesson['content'] = old_bodies[lesson['id']]
    if set(post['before_questions']) != allowed or set(post['question_fingerprints']) != set(cards):
        raise ValueError('simple_v10_postedit_inventory_invalid')
    for lesson in before['lessons']:
        for index, question in enumerate(lesson['questions']):
            qid = question['id']
            if qid in allowed:
                previous = post['before_questions'][qid]
                if previous.get('id') != qid:
                    raise ValueError('simple_v10_postedit_inventory_invalid')
                lesson['questions'][index] = copy.deepcopy(previous)
            elif _digest(question) != post['question_fingerprints'][qid]:
                raise ValueError('simple_v10_unflagged_question_changed')
    if (_digest(before) != post['reviewed_course_fingerprint']
            or post.get('lesson_fingerprints') != {lesson['id']: _digest([lesson['title'], lesson['content']])
                                                    for lesson in before['lessons']}
            or any(_digest(q) != post['question_fingerprints'][qid] for qid, q in _cards(before).items())):
        raise ValueError('simple_v10_postedit_inventory_invalid')
    compile_editorial_review(review, packet, before)
    compile_editorial_review(post['application_review'], packet, before)
    findings = inventory(packet.fingerprint, _digest(before), [('postedit_cards', review)])
    dispositions = compile_finding_dispositions(findings, post['repair_decisions'], packet, before, result.course,
                                                 allow_final_field_typography=operational)
    issues: list[dict[str, Any]] = []
    observations: list[dict[str, Any]] = []
    common = {'unverified': True, 'semantic_approval': False, 'source_fingerprint': packet.fingerprint,
              'reviewed_draft_fingerprint': _digest(before), 'result_fingerprint': _digest(result.course)}
    comparison = post.get('blind_answers', {})
    if comparison.get('warning'):
        issues.append({'id': 'simple-blind-incomplete', 'kind': 'editorial_review', 'target_id': '',
            'message': comparison['warning'], 'source_refs': [next(b.block_id for b in packet.blocks if b.text.strip())],
            'blocking': True, 'evidence': common})
    for qid in comparison.get('ambiguous', []):
        if qid in allowed:
            continue
        issues.append({'id': 'simple-blind-' + _digest(qid)[:24], 'kind': 'editorial_review', 'target_id': qid,
            'message': comparison['ambiguous_message'], 'source_refs': copy.deepcopy(cards[qid]['source_refs']),
            'blocking': True, 'evidence': common})
    for row in dispositions:
        f = row['finding']
        decision = row.get('decision') or {}
        issues.append({'id': 'simple-v10-post-' + row['id'], 'kind': 'editorial_review',
            'target_id': f['target']['id'] if f['target']['kind'] in ('question', 'lesson') else '',
            'message': f['problem'] + '\n' + (decision.get('reason') or f['correction']),
            'source_refs': copy.deepcopy(f['source_refs']), 'blocking': not row['model_resolved'],
            'evidence': {**common, 'model_disposition': row['claimed_status']}})
    source_hold = False
    for f in review['findings']:
        if f['domain'] == 'source' and f['target']['kind'] == 'source' and f['severity'] == 'material':
            source_hold = True
            issues.append({'id': 'simple-v10-source-' + _digest([packet.fingerprint, _digest(before), f])[:24],
                'kind': 'editorial_review', 'target_id': '', 'message': f['problem'],
                'source_refs': copy.deepcopy(f['source_refs']), 'blocking': True, 'evidence': common})
        elif f['domain'] == 'source' and f['severity'] == 'material':
            # Unsupported target scope remains visible without inventing source-human authority.
            issues.append({'id': 'simple-v10-unsupported-' + _digest([packet.fingerprint, _digest(before), f])[:24],
                'kind': 'editorial_review',
                'target_id': f['target']['id'] if f['target']['kind'] in ('question', 'lesson') else '',
                'message': f['problem'] + '\n' + f['correction'],
                'source_refs': copy.deepcopy(f['source_refs']), 'blocking': True, 'evidence': common})
        elif operational and f['severity'] == 'material' and f not in expected_application['findings']:
            issues.append({'id': 'simple-v11-unsupported-' + _digest([packet.fingerprint, _digest(before), f])[:24],
                'kind': 'editorial_review', 'target_id': '', 'message': f['problem'] + '\n' + f['correction'],
                'source_refs': copy.deepcopy(f['source_refs']), 'blocking': True, 'evidence': common})
    for row in post['editor_source_observations']:
        if (not isinstance(row, dict) or set(row) != {'question', 'source_refs'}
                or not isinstance(row['question'], str) or not row['question'].strip()
                or not row['source_refs'] or not set(row['source_refs']) <= {b.block_id for b in packet.blocks}):
            raise ValueError('simple_v10_editor_observation_invalid')
        observations.append({'id': 'simple-v10-editor-note-' + _digest([_digest(before), row])[:24],
            'kind': 'editorial_suggestion', 'target_id': '', 'message': row['question'],
            'source_refs': copy.deepcopy(row['source_refs']), 'blocking': False, 'evidence': common})
    if post['application_status'] == 'unapplied':
        issues.append({'id': 'simple-v10-card-application', 'kind': 'editorial_review', 'target_id': '',
            'message': 'Правки вопросов не применены. Проверьте сохранённые вопросы.',
            'source_refs': [next(b.block_id for b in packet.blocks if b.text.strip())],
            'blocking': True, 'evidence': {**common, 'application_error': post['application_error']}})
    observations.extend(row for row in issues if row['blocking'] is False)
    issues = [row for row in issues if row['blocking'] is True]
    return issues, observations, source_hold


async def run_simple_course_editor_v10(packet: Any, corpus: Any, intent: Any, stage: Any, *,
                                       reference_decisions: tuple[Any, ...] = (),
                                       planned_callback: Any = None,
                                       retain_unit_title_context: bool = False,
                                       repair_plan_accounting: bool = False,
                                       operational_review: bool = False,
                                       audit_card_premises: bool = False,
                                       blind_language: str | None = None, repair_card_repeats: bool = False,
                                       after_body_callback: Any = None) -> SimpleCourseResult:
    inner_count = 0
    extra_count = 0

    async def planned(count: int) -> None:
        nonlocal inner_count
        inner_count = count
        if planned_callback:
            await planned_callback(count + 1 + extra_count)

    base = await run_simple_course_editor_v9(packet, corpus, intent, stage,
        reference_decisions=reference_decisions, planned_callback=planned,
        retain_unit_title_context=retain_unit_title_context, repair_plan_accounting=repair_plan_accounting)

    async def extra() -> None:
        nonlocal extra_count
        extra_count += 1
        if planned_callback:
            await planned_callback(inner_count + 1 + extra_count)

    if after_body_callback is not None:
        base = await after_body_callback(base, extra)

    return await complete_card_review_v10(packet, corpus, intent, base, stage, additional_stage_callback=extra,
        operational_review=operational_review, audit_card_premises=audit_card_premises,
        blind_language=blind_language, repair_card_repeats=repair_card_repeats)
