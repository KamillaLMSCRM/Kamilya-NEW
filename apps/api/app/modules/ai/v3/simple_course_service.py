"""Lean course editor on the existing journal and ordinary draft persistence DTOs."""
from __future__ import annotations

import copy
import hashlib
import re
from dataclasses import replace
from typing import Any

from app.modules.ai.architect_schema import CourseStructure, LearningObjective
from app.modules.ai.architect_schema import Lesson as StructureLesson
from app.modules.ai.architect_schema import Module as StructureModule
from app.modules.ai.assessment_schema import (
    PRESERVE_REVIEWED_OPTION_ORDER,
    CourseAssessment,
    LessonAssessment,
    MCQOption,
    MCQQuestion,
)
from app.modules.ai.direct_source import DirectSourceCorpus
from app.modules.ai.evidence_engine.application import GenerationArtifacts
from app.modules.ai.v3.practical_contract import (
    PracticalSourceBlock,
    PracticalSourcePacket,
    _digest,
    build_practical_source_packet,
)
from app.modules.ai.v3.simple_course_editor import (
    SimpleCourseResult,
    _editor_format,
    _source_context,
    matches_simple_editor,
    run_simple_course_editor,
)
from app.modules.ai.v3.source_reference_decisions import SourceReferenceDecision
from app.modules.ai.writer_schema import CourseContent, LessonContent, ModuleContent
from app.modules.courses.draft_review import DRAFT_REVIEW_VERSION


def simple_stage_allowed(stage: Any, group: Any, fmt: Any, *, policy: Any, validator: Any) -> bool:
    from app.modules.ai.v3.response_contracts import response_contract
    from app.modules.ai.v3.revision_policy import (
        SIMPLE_COURSE_REVIEW_POLICY,
        SIMPLE_COURSE_REVIEW_V2_POLICY,
        SIMPLE_COURSE_REVIEW_V3_POLICY,
        SIMPLE_COURSE_REVIEW_V4_POLICY,
        SIMPLE_COURSE_REVIEW_V5_POLICY,
        SIMPLE_COURSE_REVIEW_V6_POLICY,
        SIMPLE_COURSE_REVIEW_V7_POLICY,
        SIMPLE_COURSE_REVIEW_V8_POLICY,
        SIMPLE_COURSE_REVIEW_V9_POLICY,
        SIMPLE_COURSE_REVIEW_V10_POLICY,
        SIMPLE_COURSE_REVIEW_V11_POLICY,
        SIMPLE_COURSE_REVIEW_V12_POLICY,
    )

    if policy == SIMPLE_COURSE_REVIEW_V12_POLICY:
        from app.modules.ai.v3.source_access_contract import inner_format, is_access_format

        if type(group) is not str:
            return False
        match = re.fullmatch(r'practical:simple:lookup:v12:([0-9a-f]{64}):base=([0-9a-f]{64}):context=([0-9a-f]{64}):round=([0-3]):output=([1-9][0-9]*)', group or '')
        if not match or not is_access_format(fmt) or not callable(validator):
            return False
        props = fmt['json_schema']['schema']['properties']
        base = props['base_group']['enum'][0]
        if (props['source_fingerprint']['enum'] != [match[1]]
                or props['context_fingerprint']['enum'] != [match[3]] or _digest(base) != match[2]):
            return False
        inner = inner_format(fmt)
        branch = re.fullmatch(r'practical:simple:branch-review:v12:([0-9a-f]{64}):unit=([0-9a-f]{64})', base)
        if branch:
            if stage != 'repair' or branch[1] != match[1] or response_contract(inner) != 'simple_course_block_editor':
                return False
            bindings = inner['json_schema']['schema']['properties']
            return bool(bindings['source_fingerprint']['enum'] == [branch[1]]
                        and bindings['draft_fingerprint']['enum'] == [branch[2]])
        return simple_stage_allowed(stage, base + ':output=' + match[5], inner,
            policy=SIMPLE_COURSE_REVIEW_V11_POLICY, validator=validator)

    if policy == SIMPLE_COURSE_REVIEW_V11_POLICY:
        if type(group) is not str or not callable(validator):
            return False
        if ':plan:v11:' in group:
            return simple_stage_allowed(stage, group.replace(':plan:v11:', ':plan:v9:', 1), fmt,
                policy=SIMPLE_COURSE_REVIEW_V9_POLICY, validator=validator)
        if ':repair-evidence:v11:' in group:
            match = re.fullmatch(r'practical:simple:repair-evidence:v11:([0-9a-f]{64}):unit=([0-9a-f]{64}):proposal=([0-9a-f]{64}):output=[1-9][0-9]*', group)
            if not match or stage != 'repair' or response_contract(fmt) != 'simple_finding_evidence':
                return False
            props = fmt['json_schema']['schema']['properties']
            return bool(props['source_fingerprint']['enum'] == [match[1]]
                and props['result_fingerprint']['enum'] == [match[2]] and props['inventory_fingerprint']['enum'] == [match[3]])
        if ':plan-accounting:v11:' not in group:
            return simple_stage_allowed(stage, group, fmt, policy=SIMPLE_COURSE_REVIEW_V10_POLICY, validator=validator)
        match = re.fullmatch(r'practical:simple:plan-accounting:v11:([0-9a-f]{64}):unit=([0-9a-f]{64}):output=[1-9][0-9]*', group)
        if not match or stage != 'repair' or response_contract(fmt) != 'simple_plan_accounting':
            return False
        props = fmt['json_schema']['schema']['properties']
        return bool(props['source_fingerprint']['enum'] == [match[1]] and props['plan_fingerprint']['enum'] == [match[2]])

    if policy == SIMPLE_COURSE_REVIEW_V10_POLICY:
        if type(group) is not str or not callable(validator):
            return False
        if ':v9:' in group:
            return simple_stage_allowed(stage, group, fmt, policy=SIMPLE_COURSE_REVIEW_V9_POLICY, validator=validator)
        match_v10 = re.fullmatch(r'practical:simple:(review-bank|repair-cards):v10:([0-9a-f]{64}):unit=([0-9a-f]{64})(?::proposal=([0-9a-f]{64}))?:output=[1-9][0-9]*', group)
        if not match_v10 or (match_v10[1] == 'repair-cards') != (match_v10[4] is not None):
            return False
        expected = {'review-bank': ('review', 'normalized_editorial_review'),
                    'repair-cards': ('repair', 'simple_course_block_editor')}
        if (stage, response_contract(fmt)) != expected[match_v10[1]]:
            return False
        props = fmt['json_schema']['schema']['properties']
        draft_key = 'course_fingerprint' if match_v10[1] == 'review-bank' else 'draft_fingerprint'
        return bool(props['source_fingerprint']['enum'] == [match_v10[2]] and props[draft_key]['enum'] == [match_v10[3]])

    if policy == SIMPLE_COURSE_REVIEW_V9_POLICY:
        if type(group) is not str or not callable(validator):
            return False
        match_v9 = re.fullmatch(r'practical:simple:(plan|author-unit|review-unit|review-content|editor-joint|repair-address):v9:([0-9a-f]{64})(?::plan=([0-9a-f]{64}))?(?::unit=([0-9a-f]{64}))?(?::proposal=([0-9a-f]{64}))?:output=[1-9][0-9]*', group)
        if not match_v9:
            return False
        role = match_v9[1]
        if (role == 'repair-address') != (match_v9[5] is not None):
            return False
        if ((role == 'plan' and (match_v9[3] is not None or match_v9[4] is not None))
                or (role in {'author-unit', 'review-unit'} and (match_v9[3] is None or match_v9[4] is None))
                or (role in {'review-content', 'editor-joint', 'repair-address'} and (match_v9[3] is not None or match_v9[4] is None))):
            return False
        expected_v9 = {'plan': ('review', 'simple_semantic_source_plan'),
            'author-unit': ('lesson', 'practical_course'),
            'review-unit': ('review', 'normalized_editorial_review'),
            'review-content': ('review', 'normalized_editorial_review'),
            'editor-joint': ('repair', 'simple_course_block_editor'),
            'repair-address': ('repair', 'simple_course_address_repair')}
        if (stage, response_contract(fmt)) != expected_v9[role]:
            return False
        if (role == 'repair-address'
                and fmt['json_schema']['schema']['properties']['proposal_fingerprint']['enum'] != [match_v9[5]]):
            return False
        return (role == 'author-unit'
            or fmt['json_schema']['schema']['properties']['source_fingerprint']['enum'] == [match_v9[2]])

    if policy == SIMPLE_COURSE_REVIEW_V8_POLICY:
        if type(group) is not str or not callable(validator):
            return False
        match_v8 = re.fullmatch(r'practical:simple:(plan|source-read|author-unit|editor-body|editor-cards):v8:([0-9a-f]{64})(?::plan=([0-9a-f]{64}))?(?::unit=([0-9a-f]{64}))?:output=[1-9][0-9]*', group)
        if not match_v8:
            return False
        role = match_v8[1]
        if ((role == 'plan' and (match_v8[3] is not None or match_v8[4] is not None))
                or (role in {'source-read', 'author-unit'} and (match_v8[3] is None or match_v8[4] is None))
                or (role in {'editor-body', 'editor-cards'} and (match_v8[3] is not None or match_v8[4] is None))):
            return False
        expected_v8 = {'plan': ('review', 'simple_semantic_source_plan'),
            'source-read': ('review', 'practical_source_semantics'),
            'author-unit': ('lesson', 'practical_course'),
            'editor-body': ('repair', 'simple_course_delta_editor'),
            'editor-cards': ('repair', 'simple_course_delta_editor')}
        if (stage, response_contract(fmt)) != expected_v8[role]:
            return False
        return (role == 'author-unit'
            or fmt['json_schema']['schema']['properties']['source_fingerprint']['enum'] == [match_v8[2]])

    if policy == SIMPLE_COURSE_REVIEW_V7_POLICY:
        if type(group) is not str or not callable(validator):
            return False
        match = re.fullmatch(r'practical:simple:(plan|source-read|author-unit|editor-body|editor-cards):v7:([0-9a-f]{64})(?::unit=([0-9a-f]{64}))?:output=[1-9][0-9]*', group)
        if not match or (match[1] in {'plan', 'source-read'}) != (match[3] is None):
            return False
        expected = {'plan': ('review', 'simple_semantic_source_plan'),
            'source-read': ('review', 'practical_source_semantics'),
            'author-unit': ('lesson', 'practical_course'),
            'editor-body': ('repair', 'simple_course_delta_editor'),
            'editor-cards': ('repair', 'simple_course_delta_editor')}
        if (stage, response_contract(fmt)) != expected[match[1]]:
            return False
        return (match[1] == 'author-unit'
            or fmt['json_schema']['schema']['properties']['source_fingerprint']['enum'] == [match[2]])

    if policy == SIMPLE_COURSE_REVIEW_V6_POLICY:
        if type(group) is not str or not callable(validator):
            return False
        match_v6 = re.fullmatch(r'practical:simple:(plan|author-unit|editor-body|editor-cards):v6:([0-9a-f]{64})(?::unit=([0-9a-f]{64}))?:output=[1-9][0-9]*', group)
        if not match_v6 or (match_v6[1] == 'plan') != (match_v6[3] is None):
            return False
        expected_v6 = {'plan': ('review', 'simple_semantic_source_plan'),
            'author-unit': ('lesson', 'practical_course'),
            'editor-body': ('repair', 'simple_course_delta_editor'),
            'editor-cards': ('repair', 'simple_course_delta_editor')}
        if (stage, response_contract(fmt)) != expected_v6[match_v6[1]]:
            return False
        return (match_v6[1] == 'author-unit'
            or fmt['json_schema']['schema']['properties']['source_fingerprint']['enum'] == [match_v6[2]])

    if type(policy) is str and policy in {SIMPLE_COURSE_REVIEW_V3_POLICY, SIMPLE_COURSE_REVIEW_V4_POLICY, SIMPLE_COURSE_REVIEW_V5_POLICY}:
        if type(group) is not str or not callable(validator):
            return False
        version = 'v5' if policy == SIMPLE_COURSE_REVIEW_V5_POLICY else 'v4' if policy == SIMPLE_COURSE_REVIEW_V4_POLICY else 'v3'
        action = 'editor-body|editor-cards' if version == 'v5' else 'editor-delta' if version == 'v4' else 'editor-batch'
        match_v3 = re.fullmatch(r'practical:simple:(plan|author-batch|' + action + '):' + version + r':([0-9a-f]{64})(?::unit=([0-9a-f]{64}))?:output=[1-9][0-9]*', group)
        if not match_v3:
            return False
        expected_v3 = {'plan': ('review', 'simple_source_unit_plan'),
                       'author-batch': ('lesson', 'practical_course'),
                       **{item: ('repair', 'simple_course_delta_editor' if version in {'v4', 'v5'} else 'simple_course_editor') for item in action.split('|')}}
        if (stage, response_contract(fmt)) != expected_v3[match_v3[1]]:
            return False
        if (match_v3[1] == 'plan') != (match_v3[3] is None):
            return False
        return (match_v3[1] == 'author-batch'
                or fmt['json_schema']['schema']['properties']['source_fingerprint']['enum'] == [match_v3[2]])

    versions = {SIMPLE_COURSE_REVIEW_POLICY: 'v1', SIMPLE_COURSE_REVIEW_V2_POLICY: 'v2'}
    if type(group) is not str or type(policy) is not str or policy not in versions or not callable(validator):
        return False
    match = re.fullmatch(r'practical:simple:(author|review|review-content|review-assessment|review-explanations|editor):(v[12]):([0-9a-f]{64}):output=[1-9][0-9]*', group)
    if not match or match[2] != versions[policy]:
        return False
    if (match[1] == 'review' and match[2] != 'v1'
            or match[1] in {'review-content', 'review-assessment', 'review-explanations'} and match[2] != 'v2'):
        return False
    expected = {'author': ('lesson', 'practical_course'),
                'review': ('review', 'simple_course_review'),
                'review-content': ('review', 'practical_editorial_review'),
                'review-assessment': ('review', 'practical_option_predicates'),
                'review-explanations': ('review', 'simple_course_review'),
                'editor': ('repair', 'simple_course_editor')}
    if match[2] == 'v2':
        expected['editor'] = ('repair', 'simple_course_revision_v2')
    if (stage, response_contract(fmt)) != expected[match[1]]:
        return False
    return match[1] == 'author' or fmt['json_schema']['schema']['properties']['source_fingerprint']['enum'] == [match[3]]


def _pinned_spans(
    blocks: list[PracticalSourceBlock],
    corpus: DirectSourceCorpus,
    verified_source_hashes: dict[str, str],
) -> list[dict[str, Any]]:
    """Persistence spans have no borrowed limit from a separate correction-tool prompt."""
    docs = {doc.doc_id: doc for doc in corpus.documents}
    merged: list[tuple[str, int, int]] = []
    for b in sorted(blocks, key=lambda b: (b.doc_id, b.start, b.end)):
        text = docs[b.doc_id].source_text
        if (not isinstance(text, str) or b.source_revision != docs[b.doc_id].source_revision
                or text[b.start:b.end] != b.text):
            raise ValueError('simple_source_reference_invalid')
        if merged and b.doc_id == merged[-1][0] and b.start <= merged[-1][2]:
            previous = merged[-1]
            merged[-1] = (previous[0], previous[1], max(previous[2], b.end))
        else:
            merged.append((b.doc_id, b.start, b.end))
    return [{'kind': 'working_text_span_v1', 'doc_id': doc_id,
        'source_revision': docs[doc_id].source_revision,
        'source_text_sha256': verified_source_hashes[doc_id],
        'start': start, 'end': end,
        'span_sha256': hashlib.sha256((docs[doc_id].source_text or '')[start:end].encode('utf-8')).hexdigest()}
        for doc_id, start, end in merged]


def _question_quote(blocks: list[PracticalSourceBlock], corpus: DirectSourceCorpus) -> str:
    if len({b.doc_id for b in blocks}) != 1:
        return ''
    text = next(doc.source_text for doc in corpus.documents if doc.doc_id == blocks[0].doc_id) or ''
    ordered = sorted(blocks, key=lambda b: (b.start, b.end))
    end = ordered[0].end
    for b in ordered[1:]:
        if b.start > end and text[end:b.start].strip():
            return ''  # Keep separate selected refs, never quote unselected intervening instructions.
        end = max(end, b.end)
    return text[ordered[0].start:end]


def simple_course_artifacts(result: SimpleCourseResult, corpus: DirectSourceCorpus,
                            packet: PracticalSourcePacket, source_sha256: str, *,
                            review_policy: str | None = None,
                            compact_final_assessment: bool = False,
                            observe_rules: bool = False) -> GenerationArtifacts:
    """Pin proposed references to owned source spans, without semantic certification."""
    from app.modules.ai.v3.revision_policy import (
        SIMPLE_COURSE_REVIEW_POLICY,
        SIMPLE_COURSE_REVIEW_V2_POLICY,
        SIMPLE_COURSE_REVIEW_V3_POLICY,
        SIMPLE_COURSE_REVIEW_V4_POLICY,
        SIMPLE_COURSE_REVIEW_V5_POLICY,
        SIMPLE_COURSE_REVIEW_V6_POLICY,
        SIMPLE_COURSE_REVIEW_V7_POLICY,
        SIMPLE_COURSE_REVIEW_V8_POLICY,
        SIMPLE_COURSE_REVIEW_V9_POLICY,
        SIMPLE_COURSE_REVIEW_V10_POLICY,
        SIMPLE_COURSE_REVIEW_V11_POLICY,
        SIMPLE_COURSE_REVIEW_V12_POLICY,
    )

    if review_policy is None:
        review_policy = SIMPLE_COURSE_REVIEW_POLICY
    if review_policy not in {SIMPLE_COURSE_REVIEW_POLICY, SIMPLE_COURSE_REVIEW_V2_POLICY, SIMPLE_COURSE_REVIEW_V3_POLICY, SIMPLE_COURSE_REVIEW_V4_POLICY, SIMPLE_COURSE_REVIEW_V5_POLICY, SIMPLE_COURSE_REVIEW_V6_POLICY, SIMPLE_COURSE_REVIEW_V7_POLICY, SIMPLE_COURSE_REVIEW_V8_POLICY, SIMPLE_COURSE_REVIEW_V9_POLICY, SIMPLE_COURSE_REVIEW_V10_POLICY, SIMPLE_COURSE_REVIEW_V11_POLICY, SIMPLE_COURSE_REVIEW_V12_POLICY}:
        raise ValueError('simple_materialization_policy_invalid')

    _source_context(packet, corpus, {})
    verified_source_hashes = {doc_id: digest for doc_id, _, digest in packet.source_documents}
    reviewed = result.before_final_branch or result
    if reviewed is not result:
        from app.modules.ai.v3.simple_course_editor_v10 import _revalidated_parent

        branch = result.review.get('final_branch_consistency')
        if (review_policy != SIMPLE_COURSE_REVIEW_V12_POLICY or not isinstance(branch, dict)
                or reviewed.before_final_branch is not None or reviewed.draft != result.draft
                or branch.get('source_fingerprint') != packet.fingerprint
                or branch.get('draft_fingerprint') != _digest(reviewed.course)
                or branch.get('result_fingerprint') != _digest(result.course)):
            raise ValueError('simple_final_branch_receipt_stale')
        # Earlier evidence applies to the pre-branch course. Recheck any finding
        # dispositions against the final draft without rewriting earlier receipts.
        current = _revalidated_parent(reviewed, result.course, packet)
        result = replace(result, review={**result.review, 'revision_receipt': current['revision_receipt']})
    if 'source_evidence_repair' in result.review:
        from app.modules.ai.v3.simple_finding_evidence import validate_evidence
        if review_policy not in {SIMPLE_COURSE_REVIEW_V11_POLICY, SIMPLE_COURSE_REVIEW_V12_POLICY}:
            raise ValueError('simple_evidence_policy_invalid')
        validate_evidence(packet, reviewed)
    post_issues: list[dict[str, Any]] = []
    post_observations: list[dict[str, Any]] = []
    post_source_hold = False
    if review_policy in {SIMPLE_COURSE_REVIEW_V10_POLICY, SIMPLE_COURSE_REVIEW_V11_POLICY, SIMPLE_COURSE_REVIEW_V12_POLICY}:
        from app.modules.ai.v3.simple_course_editor_v10 import postedit_review_state

        post_issues, post_observations, post_source_hold = postedit_review_state(reviewed, packet)
    envelope = {'source_fingerprint': packet.fingerprint, 'draft_fingerprint': _digest(result.draft),
                'course': result.course, 'source_questions': result.source_questions,
                'lesson_sources': result.lesson_sources}
    if not matches_simple_editor(envelope, _editor_format(
            [b.block_id for b in packet.blocks], packet.fingerprint, _digest(result.draft))):
        raise ValueError('simple_materialization_invalid')
    by_id = {b.block_id: b for b in packet.blocks}
    mapping = {row['lesson_id']: row['source_refs'] for row in result.lesson_sources}
    receipt = result.review.get('revision_receipt', {})
    if receipt and (receipt.get('source_fingerprint') != packet.fingerprint
                    or receipt.get('draft_fingerprint') != _digest(result.draft)):
        raise ValueError('simple_revision_receipt_stale')
    unverified_source_hold = (review_policy in {SIMPLE_COURSE_REVIEW_V9_POLICY, SIMPLE_COURSE_REVIEW_V10_POLICY, SIMPLE_COURSE_REVIEW_V11_POLICY, SIMPLE_COURSE_REVIEW_V12_POLICY}
        and bool(receipt.get('unverified_source_questions', [])))
    source_hold = bool(result.source_questions or unverified_source_hold or post_source_hold or any(doc.conversion_fidelity.needs_review
        or doc.review_only_source_unresolved or doc.review_only_source_context for doc in corpus.documents))
    course = copy.deepcopy(result.course)
    removed_questions: list[dict[str, Any]] = []
    if compact_final_assessment and len(course['lessons']) == 1 and len(result.plan.get('units', [])) == 1:
        from app.modules.ai.v3.simple_final_assessment import compact_final_questions

        # An open decision must still point to a visible question.
        protected = {row['target_id'] for row in post_issues}
        protected.update(row['finding']['target']['id'] for row in receipt.get('unapplied_review_findings', [])
                         if row['finding']['target']['kind'] == 'question')
        protected.update(row['question_id'] for row in
                         result.review.get('independent_option_review', {}).get('unverified_observations', []))
        removed_questions = compact_final_questions(course, protected=protected)
    structures, contents, assessments = [], [], []
    for lesson in course['lessons']:
        references = _pinned_spans([by_id[ref] for ref in mapping[lesson['id']]], corpus, verified_source_hashes)
        structures.append(StructureLesson(title=lesson['title'],
            objectives=[LearningObjective(text=lesson['title'])],
            source_doc_ids=list(dict.fromkeys(ref['doc_id'] for ref in references))))
        contents.append(LessonContent(title=lesson['title'], content=lesson['content'],
            source_references=references, source_validation_status='needs_review' if source_hold else 'verified'))
        questions = []
        for q in lesson['questions']:
            quote = _question_quote([by_id[ref] for ref in q['source_refs']], corpus)
            questions.append(MCQQuestion(question=q['prompt'], explanation=q['explanation'], source_quote=quote,
                options=[MCQOption(text=text, is_correct=i == q['correct_index']) for i, text in enumerate(q['choices'])]))
        assessments.append(LessonAssessment(lesson_title=lesson['title'], mcq=questions))
    source_questions = {_digest(row): row for row in result.source_questions}
    issues = [{'id': 'simple-source-' + identity[:24], 'kind': 'source_question', 'target_id': '',
        'message': row['question'], 'source_refs': row['source_refs'], 'blocking': True}
        for identity, row in source_questions.items()]
    issues.append({'id': 'simple-editorial-review', 'kind': 'editorial_review', 'target_id': '',
        'message': 'Проверьте уроки и тесты перед согласованием курса.', 'source_refs': [], 'blocking': True})
    issues.extend(post_issues)
    if "lesson_recheck" in result.review:
        from app.modules.ai.v3.lesson_recheck import review_issues

        issues.extend(review_issues(result, packet, mapping))
    scope = result.review.get("branch_scope")
    if scope:
        if scope["input_fingerprint"] != _digest(reviewed.course):
            raise ValueError("simple_branch_scope_stale")
        if scope["omitted_paragraphs"] or scope["omitted_questions"] or scope["unmatched_edits"]:
            issues.append({"id": "simple-branch-coverage", "kind": "editorial_review", "target_id": "",
                           "message": "После правки часть материала не вошла в повторную проверку. "
                                      "Сверьте условия и исключения в уроках и тестах с источником.",
                           "source_refs": [], "blocking": True})
    for row in receipt.get('unverified_source_questions', []):
        issues.append({'id': row['id'], 'kind': 'editorial_review', 'target_id': '',
            'message': row['question'], 'source_refs': row['source_refs'], 'blocking': True,
            'evidence': {'unverified': True, 'source_fingerprint': packet.fingerprint,
                         'reviewed_draft_fingerprint': _digest(result.draft)}})
    for row in receipt.get('unapplied_review_findings', []):
        if (row.get('source_fingerprint') != packet.fingerprint
                or row.get('draft_fingerprint') != _digest(result.draft)):
            raise ValueError('simple_unapplied_review_stale')
        finding = row['finding']
        target = finding['target']
        issues.append({'id': row['id'], 'kind': 'editorial_review',
            'target_id': target['id'] if target['kind'] in {'lesson', 'question'} else '',
            'message': finding['problem'] + '\n' + finding['correction'],
            'source_refs': finding['source_refs'], 'blocking': True,
            'evidence': {'unverified': True, 'source_fingerprint': packet.fingerprint,
                         'reviewed_draft_fingerprint': _digest(result.draft)}})
    model_observations = []
    for row in receipt.get('review_finding_dispositions', []):
        if (row.get('source_fingerprint') != packet.fingerprint
                or row.get('draft_fingerprint') != _digest(result.draft)
                or row.get('result_fingerprint') != _digest(result.course)):
            raise ValueError('simple_finding_disposition_stale')
        if not row.get('model_resolved'):
            continue  # The blocking unresolved issue is already materialized above.
        finding = row['finding']
        model_observations.append({'id': 'simple-v9-model-' + row['id'], 'kind': 'editorial_review',
            'target_id': finding['target']['id'] if finding['target']['kind'] in {'lesson', 'question'} else '',
            'message': finding['problem'] + '\nРешение ИИ-редактора: ' + row['decision']['reason'],
            'source_refs': finding['source_refs'], 'blocking': False,
            'evidence': {'unverified': True, 'model_disposition': row['claimed_status'],
                'semantic_approval': False, 'source_fingerprint': packet.fingerprint,
                'reviewed_draft_fingerprint': _digest(result.draft), 'result_fingerprint': _digest(result.course)}})
    independent = result.review.get('independent_option_review', {})
    if independent:
        if (independent.get('source_fingerprint') != packet.fingerprint
                or independent.get('draft_fingerprint') != _digest(result.draft)):
            raise ValueError('simple_independent_review_stale')
        final_questions = {question['id']: question for lesson in result.course['lessons'] for question in lesson['questions']}
        owned_refs = {block.block_id for block in packet.blocks}
        for row in independent.get('unverified_observations', []):
            question_id = row['question_id']
            if (question_id not in final_questions or row.get('status') != 'UNVERIFIED'
                    or not set(row['source_refs']).issubset(owned_refs)):
                raise ValueError('simple_independent_observation_invalid')
            issues.append({'id': 'simple-independent-' + _digest([packet.fingerprint, _digest(result.draft), question_id])[:24],
                'kind': 'editorial_review', 'target_id': question_id, 'message': row['problem'],
                'source_refs': row['source_refs'], 'blocking': True,
                'evidence': {'unverified': True, 'source_fingerprint': packet.fingerprint,
                    'reviewed_draft_fingerprint': _digest(result.draft),
                    'current_question_fingerprint': _digest(final_questions[question_id])}})
    for row in result.review.get('unverified_illustrations', []):
        if (row.get('status') != 'UNVERIFIED' or not row.get('source_refs')
                or not set(row['source_refs']) <= set(by_id)):
            raise ValueError('simple_illustration_observation_invalid')
        issues.append({'id': 'simple-illustration-' + _digest(row)[:24],
            'kind': 'editorial_review', 'target_id': '',
            'message': 'В выбранном разделе есть иллюстрация, которая пока не добавлена в уроки. Проверьте её.',
            'source_refs': row['source_refs'], 'blocking': True,
            'evidence': {'unverified': True, 'source_fingerprint': packet.fingerprint,
                'asset_url': row['asset_url'], 'reviewed_draft_fingerprint': _digest(course)}})
    observations = [{'id': 'simple-observation-' + str(i), 'kind': 'editorial_suggestion',
        'target_id': row['target_id'], 'message': row['correction'], 'source_refs': row['source_refs'],
        'blocking': False, 'evidence': {'unverified': True, 'reviewed_draft_fingerprint': _digest(result.draft)}}
        for i, row in enumerate(result.review['proposals'])]
    observations.extend(model_observations)
    observations.extend(post_observations)
    diagnostics: dict[str, Any] = {'generation_engine': 'v3_cogen', 'v3_review_policy': review_policy,
        'document_sha256': source_sha256, 'source_packet_fingerprint': packet.fingerprint,
        'lessons_count': len(contents), 'assessments_count': len(assessments),
        'quality_verdict': 'needs_review', 'automated_review_passed': False,
        'requires_source_review': source_hold, 'requires_editorial_review': True,
        'practical_course': course, 'practical_display_course': copy.deepcopy(course),
        'practical_question_source_refs': {q['id']: q['source_refs'] for lesson in course['lessons'] for q in lesson['questions']},
        'assessment_option_order_policy': PRESERVE_REVIEWED_OPTION_ORDER,
        'simple_source_order': copy.deepcopy(result.plan), 'simple_review': copy.deepcopy(result.review),
        'simple_changed_paths': list(result.changes), 'simple_lesson_sources': copy.deepcopy(result.lesson_sources),
        'draft_review': {'version': DRAFT_REVIEW_VERSION, 'generation_status': 'draft_prepared',
            'self_review_status': 'needs_attention', 'human_review_required': True,
            'source_fingerprint': packet.fingerprint, 'draft_fingerprint': _digest(course),
            'source_clarification_required': source_hold, 'content_review_required': True,
            'issues': issues, 'observations': observations}}
    if removed_questions:
        removed_ids = {row['question']['id'] for row in removed_questions}
        diagnostics['simple_review']['final_assessment_compaction'] = {
            'reviewed_course_fingerprint': _digest(result.course),
            'saved_course_fingerprint': _digest(course),
            'removed_questions': removed_questions,
            'archived_findings': [row for row in issues + observations if row['target_id'] in removed_ids],
        }
        diagnostics['draft_review']['issues'] = [row for row in issues if row['target_id'] not in removed_ids]
        diagnostics['draft_review']['observations'] = [row for row in observations if row['target_id'] not in removed_ids]
    title = course['title']
    # Exercise the actual publication consumer before persisting generation metadata.
    from app.modules.courses.draft_review import read_draft_review

    read_draft_review({'evidence_v3': diagnostics})
    if observe_rules and review_policy == SIMPLE_COURSE_REVIEW_V12_POLICY:
        from app.modules.ai.v3.rule_registry import shadow_registry

        diagnostics['rule_registry'] = shadow_registry(
            packet, corpus, course, mapping, diagnostics['draft_review']['draft_fingerprint'])
    return GenerationArtifacts(
        CourseStructure(title=title, modules=[StructureModule(title=title, lessons=structures)]),
        CourseContent(title=title, modules=[ModuleContent(title=title, lessons=contents)]),
        CourseAssessment(assessments=assessments), diagnostics)


async def generate_simple_course(corpus: DirectSourceCorpus, *, intent: Any, invoke: Any,
    source_sha256: str, journal: Any, route_fingerprint: str, reference_decisions: tuple[SourceReferenceDecision, ...] = (),
    direct_client: Any = None, direct_max_output_tokens: int,
    cancellation_callback: Any = None, progress_callback: Any = None,
    review_policy: str | None = None, source_access_settings: Any = None,
    recheck_lessons: bool = False,
    blind_language: str | None = None,
    editorial_reason_language: str | None = None) -> GenerationArtifacts:
    from app.modules.ai.editorial_reason_language import with_reason_language
    from app.modules.ai.v3.revision_policy import (
        SIMPLE_COURSE_REVIEW_POLICY,
        SIMPLE_COURSE_REVIEW_V2_POLICY,
        SIMPLE_COURSE_REVIEW_V3_POLICY,
        SIMPLE_COURSE_REVIEW_V4_POLICY,
        SIMPLE_COURSE_REVIEW_V5_POLICY,
        SIMPLE_COURSE_REVIEW_V6_POLICY,
        SIMPLE_COURSE_REVIEW_V7_POLICY,
        SIMPLE_COURSE_REVIEW_V8_POLICY,
        SIMPLE_COURSE_REVIEW_V9_POLICY,
        SIMPLE_COURSE_REVIEW_V10_POLICY,
        SIMPLE_COURSE_REVIEW_V11_POLICY,
        SIMPLE_COURSE_REVIEW_V12_POLICY,
    )

    review_policy = SIMPLE_COURSE_REVIEW_POLICY if review_policy is None else review_policy
    if review_policy not in {SIMPLE_COURSE_REVIEW_POLICY, SIMPLE_COURSE_REVIEW_V2_POLICY, SIMPLE_COURSE_REVIEW_V3_POLICY, SIMPLE_COURSE_REVIEW_V4_POLICY, SIMPLE_COURSE_REVIEW_V5_POLICY, SIMPLE_COURSE_REVIEW_V6_POLICY, SIMPLE_COURSE_REVIEW_V7_POLICY, SIMPLE_COURSE_REVIEW_V8_POLICY, SIMPLE_COURSE_REVIEW_V9_POLICY, SIMPLE_COURSE_REVIEW_V10_POLICY, SIMPLE_COURSE_REVIEW_V11_POLICY, SIMPLE_COURSE_REVIEW_V12_POLICY}:
        raise ValueError('simple_service_policy_invalid')
    total = 5 if review_policy == SIMPLE_COURSE_REVIEW_V2_POLICY else 4 if review_policy == SIMPLE_COURSE_REVIEW_V5_POLICY else 3
    packet = build_practical_source_packet(corpus, reference_decisions)
    premise_source_aliases = None
    if review_policy == SIMPLE_COURSE_REVIEW_V12_POLICY and journal is not None:
        from app.modules.ai.v3.practical_model_view import PracticalModelView

        premise_source_aliases = dict(PracticalModelView(packet).canonical_to_alias)
    completed = 0

    async def stage(name: str, group: str, messages: list[dict[str, str]], fmt: dict[str, Any], validator: Any) -> Any:
        nonlocal completed
        messages = with_reason_language(messages, fmt, editorial_reason_language)
        if cancellation_callback:
            await cancellation_callback()
        if journal is not None:
            from app.modules.ai.v3.stage_checkpoint import stage_once

            value = await stage_once(journal, stage=name, group_id=group + ':output=' + str(direct_max_output_tokens),
                source_sha256=source_sha256, route_fingerprint=route_fingerprint, messages=messages,
                response_format=fmt, invoke=lambda: invoke(messages, fmt), direct_client=direct_client,
                direct_max_output_tokens=direct_max_output_tokens, response_validator=validator,
                _premise_source_aliases=premise_source_aliases)
        else:
            from app.modules.ai.v3.practical_author_transport import (
                PracticalAuthorArtifact,
                validate_practical_author_artifact,
            )

            value = await invoke(messages, fmt)
            if type(value) is PracticalAuthorArtifact:
                if not validate_practical_author_artifact(value, fmt):
                    raise ValueError('simple_author_custody_invalid')
                value = value.normalized_value
            validator(value)
        completed += 1
        if progress_callback:
            await progress_callback('realization', completed, total, None, 1)
        return value

    compact_final_assessment = False
    if review_policy == SIMPLE_COURSE_REVIEW_V12_POLICY:
        from app.modules.ai.v3.simple_course_editor_v12 import run_simple_course_editor_v12
        from app.modules.ai.v3.source_access_config import (
            BOUNDED_JOINT_EDITOR,
            BRANCH_REVIEW_JOINT_EDITOR,
            RELATED_SOURCE_JOINT_EDITOR,
            branch_review_enabled,
            checked_settings,
        )

        pinned = checked_settings(source_access_settings)
        compact_final_assessment = pinned.get("compact_final_assessment", False)
        retry_ledger = getattr(journal, 'explicit_stage_retries', None)
        replacements = {entry.get('replacement') for entry in retry_ledger['entries'].values()} if isinstance(
            retry_ledger, dict) else set()
        bounded_recovery = BOUNDED_JOINT_EDITOR in replacements

        async def planned_v12(count: int) -> None:
            nonlocal total
            total = count

        joint_editor = pinned.get('joint_editor')
        result = await run_simple_course_editor_v12(packet, corpus, intent, stage,
            reference_decisions=reference_decisions, planned_callback=planned_v12,
            recheck_lessons=recheck_lessons,
            blind_language=blind_language,
            literal_budget=pinned['literal_chars'], lookup_rounds=pinned['lookup_rounds'],
            bounded_joint=joint_editor in (BOUNDED_JOINT_EDITOR, RELATED_SOURCE_JOINT_EDITOR,
                                          BRANCH_REVIEW_JOINT_EDITOR) or bounded_recovery,
            related_evidence=joint_editor in (RELATED_SOURCE_JOINT_EDITOR, BRANCH_REVIEW_JOINT_EDITOR),
            branch_review=branch_review_enabled(joint_editor, retry_ledger),
            trace_branch_scope=pinned.get("trace_branch_scope", False),
            compact_source_plan=pinned.get("compact_source_plan", False),
            compact_support_union=pinned.get("compact_support_union", False),
            compact_final_assessment=compact_final_assessment)
    elif review_policy == SIMPLE_COURSE_REVIEW_V11_POLICY:
        from app.modules.ai.v3.simple_course_editor_v11 import run_simple_course_editor_v11

        async def planned_v11(count: int) -> None:
            nonlocal total
            total = count

        result = await run_simple_course_editor_v11(packet, corpus, intent, stage,
            reference_decisions=reference_decisions, planned_callback=planned_v11)
    elif review_policy == SIMPLE_COURSE_REVIEW_V10_POLICY:
        from app.modules.ai.v3.simple_course_editor_v10 import run_simple_course_editor_v10

        async def planned_v10(count: int) -> None:
            nonlocal total
            total = count

        result = await run_simple_course_editor_v10(packet, corpus, intent, stage,
            reference_decisions=reference_decisions, planned_callback=planned_v10)
    elif review_policy == SIMPLE_COURSE_REVIEW_V9_POLICY:
        from app.modules.ai.v3.simple_course_editor_v9 import run_simple_course_editor_v9

        async def planned_v9(count: int) -> None:
            nonlocal total
            total = count

        result = await run_simple_course_editor_v9(packet, corpus, intent, stage,
            reference_decisions=reference_decisions, planned_callback=planned_v9)
    elif review_policy == SIMPLE_COURSE_REVIEW_V8_POLICY:
        from app.modules.ai.v3.simple_course_editor_v8 import run_simple_course_editor_v8

        async def planned_v8(count: int) -> None:
            nonlocal total
            total = count

        result = await run_simple_course_editor_v8(packet, corpus, intent, stage,
            reference_decisions=reference_decisions, planned_callback=planned_v8)
    elif review_policy == SIMPLE_COURSE_REVIEW_V7_POLICY:
        from app.modules.ai.v3.simple_course_editor_v7 import run_simple_course_editor_v7

        async def planned_v7(count: int) -> None:
            nonlocal total
            total = count

        result = await run_simple_course_editor_v7(packet, corpus, intent, stage,
            reference_decisions=reference_decisions, planned_callback=planned_v7)
    elif review_policy == SIMPLE_COURSE_REVIEW_V6_POLICY:
        from app.modules.ai.v3.simple_course_editor_v6 import run_simple_course_editor_v6

        async def planned(count: int) -> None:
            nonlocal total
            total = count

        result = await run_simple_course_editor_v6(packet, corpus, intent, stage,
            reference_decisions=reference_decisions, planned_callback=planned)
    elif review_policy in {SIMPLE_COURSE_REVIEW_V3_POLICY, SIMPLE_COURSE_REVIEW_V4_POLICY, SIMPLE_COURSE_REVIEW_V5_POLICY}:
        from app.modules.ai.v3.simple_course_editor_v3 import run_simple_course_editor_v3

        result = await run_simple_course_editor_v3(packet, corpus, intent, stage,
            reference_decisions=reference_decisions, delta_editor=review_policy in {SIMPLE_COURSE_REVIEW_V4_POLICY, SIMPLE_COURSE_REVIEW_V5_POLICY},
            separate_editors=review_policy == SIMPLE_COURSE_REVIEW_V5_POLICY)
    elif review_policy == SIMPLE_COURSE_REVIEW_V2_POLICY:
        from app.modules.ai.v3.simple_course_editor_v2 import run_simple_course_editor_v2

        result = await run_simple_course_editor_v2(packet, corpus, intent, stage)
    else:
        result = await run_simple_course_editor(packet, corpus, intent, stage)
    return simple_course_artifacts(result, corpus, packet, source_sha256, review_policy=review_policy,
        compact_final_assessment=compact_final_assessment,
        observe_rules=review_policy == SIMPLE_COURSE_REVIEW_V12_POLICY and pinned.get("trace_branch_scope", False))
