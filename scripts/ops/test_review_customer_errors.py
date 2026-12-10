import json
import unittest

from scripts.ops.review_customer_errors import parse_event


def test_held_generation_reports_contract_failure():
    prefix = TIMESTAMP + "[2026-12-10 12:38:28,482: WARNING/ForkPoolWorker-1] "
    event = "generation.reconciliation.held"
    diagnostic = " stage=repair phase=model_response error_code=v3_model_response_schema_invalid"
    result = parse_event(prefix + event + diagnostic + " problem_field=/results/0/source_fingerprint")
    assert result["outcome"] == "reconciliation_required"
    assert result["stage"] == "repair"
    assert result["phase"] == "model_response"
    assert result["code"] == "v3_model_response_schema_invalid"
    assert result["problem_field"] == "/results/0/source_fingerprint"
    assert "problem_field" not in parse_event(prefix + event + diagnostic + " problem_field=/external@example.com")
    assert parse_event(prefix + event + " error_code=generation_stage_outcome_unknown")["code"] == (
        "generation_stage_outcome_unknown")


TIMESTAMP = '2026-12-08T05:27:29.159309817Z '


class ReviewCustomerErrorsTest(unittest.TestCase):
    def test_api_error_keeps_only_operational_fields(self):
        log = TIMESTAMP + json.dumps({
            'name': 'app.core.operation_log',
            'message': 'api.request.finished method=POST route=/chat status=503 error_code=example_failure '
                       'request_id=11111111-1111-4111-8111-111111111111 detail=private-text',
            'exception': 'private traceback',
        })
        result = parse_event(log)
        self.assertEqual(result['activity'], 'POST /chat')
        self.assertEqual(result['outcome'], '503')
        self.assertEqual(result['correlation'], '11111111-1111-4111-8111-111111111111')
        self.assertNotIn('private', json.dumps(result))

    def test_celery_failure_with_default_formatter(self):
        prefix = TIMESTAMP + '[2026-12-08 05:27:29,159: WARNING/ForkPoolWorker-2] '
        failure = parse_event(prefix + 'worker.task.finished task=ai.generate_course outcome=failure')
        self.assertEqual(failure['activity'], 'ai.generate_course')
        self.assertEqual(failure['outcome'], 'failure')
        self.assertIsNone(parse_event(prefix + 'worker.task.finished task=ai.generate_course outcome=success'))

    def test_ignores_general_logs_and_routes_with_query_strings(self):
        event = 'api.request.finished method=GET route=/example?private=text status=500'
        self.assertIsNone(parse_event(TIMESTAMP + json.dumps({'name': 'app.core.operation_log', 'message': event})))
        self.assertIsNone(parse_event(TIMESTAMP + json.dumps({'name': 'other', 'message': event})))
