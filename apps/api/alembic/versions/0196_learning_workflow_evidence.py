"""Persist optional quiz selections while preserving existing attempt evidence."""

import re

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

from alembic import op

revision = '0196'
down_revision = '0195'
branch_labels = depends_on = None


def schema_name() -> str:
    name = op.get_context().opts.get('version_table_schema') or 'public'
    if not re.fullmatch(r'[a-z][a-z0-9_]{0,62}', name):
        raise ValueError('Unsafe learning evidence schema')
    return name


def create_quiz_variant_attempts(schema: str) -> None:
    table = 'quiz_variant_attempts'
    target = f'"{schema}".{table}'
    op.create_table(
        table,
        sa.Column('id', UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', UUID(as_uuid=True), sa.ForeignKey(f'{schema}.tenants.id', ondelete='CASCADE'), nullable=False),
        sa.Column('quiz_id', UUID(as_uuid=True), sa.ForeignKey(f'{schema}.quizzes.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('enrollment_id', UUID(as_uuid=True), sa.ForeignKey(f'{schema}.enrollments.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('content_release_id', UUID(as_uuid=True), sa.ForeignKey(f'{schema}.content_releases.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('user_id', UUID(as_uuid=True), nullable=False),
        sa.Column('attempt_number', sa.Integer, nullable=False),
        sa.Column('selection', JSONB, nullable=False),
        sa.Column('selection_sha256', sa.String(64), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint('tenant_id', 'quiz_id', 'enrollment_id', 'attempt_number', name='uq_quiz_variant_attempt_number'),
        sa.CheckConstraint("attempt_number > 0 AND jsonb_typeof(selection)='object' AND selection_sha256 ~ '^[0-9a-f]{64}$'", name='ck_quiz_variant_attempt_identity'),
        schema=schema,
    )
    op.create_index('ix_quiz_variant_attempt_release', table, ['content_release_id'], schema=schema)
    tenant = "tenant_id=NULLIF(current_setting('app.tenant_id',true),'')::uuid"
    user = "user_id=NULLIF(current_setting('app.user_id',true),'')::uuid"
    op.execute(f'ALTER TABLE {target} ENABLE ROW LEVEL SECURITY')
    op.execute(f'ALTER TABLE {target} FORCE ROW LEVEL SECURITY')
    op.execute(f'REVOKE ALL ON {target} FROM PUBLIC,lms_app')
    for role in ('anon', 'authenticated', 'service_role', 'lms_recovery'):
        op.execute(f"DO $$ BEGIN IF EXISTS(SELECT 1 FROM pg_roles WHERE rolname='{role}') THEN EXECUTE 'REVOKE ALL ON {target} FROM {role}'; END IF; END $$")
    op.execute(f'GRANT SELECT,INSERT,DELETE ON {target} TO lms_app')
    op.execute(f"""CREATE POLICY quiz_variant_attempt_read ON {target} FOR SELECT TO lms_app
        USING ({tenant} AND ({user} OR COALESCE(current_setting('app.is_superadmin',true),'false')='true'))""")
    op.execute(f'''CREATE POLICY quiz_variant_attempt_insert ON {target} FOR INSERT TO lms_app WITH CHECK (
        {tenant} AND {user} AND EXISTS(
            SELECT 1 FROM "{schema}".enrollments AS e
            JOIN "{schema}".content_releases AS r ON r.tenant_id=e.tenant_id AND r.course_id=e.course_id
            JOIN "{schema}".quizzes AS q ON q.tenant_id=e.tenant_id
            JOIN "{schema}".lessons AS l ON l.id=q.lesson_id AND l.tenant_id=e.tenant_id
            JOIN "{schema}".modules AS m ON m.id=l.module_id AND m.tenant_id=e.tenant_id AND m.course_id=e.course_id
            WHERE e.id={table}.enrollment_id AND e.tenant_id={table}.tenant_id AND e.user_id={table}.user_id
                AND q.id={table}.quiz_id AND r.id={table}.content_release_id
                AND (e.content_release_id IS NULL OR e.content_release_id=r.id)
        ))''')
    op.execute(f"""CREATE POLICY quiz_variant_attempt_purge ON {target} FOR DELETE TO lms_app
        USING ({tenant} AND COALESCE(current_setting('app.is_superadmin',true),'false')='true')""")


def install_knowledge_attempt_validation(schema: str) -> None:
    target = f'"{schema}".knowledge_check_attempts'
    op.execute(f'''CREATE FUNCTION "{schema}".knowledge_variant_attempt_integrity() RETURNS trigger
        LANGUAGE plpgsql SET search_path="{schema}",pg_temp AS $$
        DECLARE parent_snapshot jsonb; parent_hash text; config jsonb; selected_ids jsonb;
        BEGIN
          IF TG_OP='UPDATE' THEN
            IF OLD.status<>'started' OR
              (NEW.id,NEW.tenant_id,NEW.assignment_id,NEW.number,NEW.snapshot,NEW.snapshot_sha256,NEW.started_at,NEW.deadline_at)
              IS DISTINCT FROM (OLD.id,OLD.tenant_id,OLD.assignment_id,OLD.number,OLD.snapshot,OLD.snapshot_sha256,OLD.started_at,OLD.deadline_at) THEN
              RAISE EXCEPTION 'knowledge_attempt_immutable' USING ERRCODE='check_violation';
            END IF;
            RETURN NEW;
          END IF;
          SELECT snapshot,snapshot_sha256 INTO parent_snapshot,parent_hash FROM "{schema}".knowledge_check_assignments
            WHERE id=NEW.assignment_id AND tenant_id=NEW.tenant_id;
          IF parent_snapshot IS NOT NULL AND NEW.snapshot=parent_snapshot AND NEW.snapshot_sha256=parent_hash THEN
            RETURN NEW;
          END IF;
          config:=parent_snapshot->'variant_config';
          IF jsonb_typeof(config) IS DISTINCT FROM 'object' OR jsonb_typeof(NEW.snapshot->'questions') IS DISTINCT FROM 'array' OR
             (NEW.snapshot - 'questions' - 'variant_selection') IS DISTINCT FROM (parent_snapshot - 'questions' - 'variant_config') OR
             jsonb_array_length(NEW.snapshot->'questions') IS DISTINCT FROM (config->>'question_count')::integer THEN
            RAISE EXCEPTION 'knowledge_attempt_snapshot_mismatch' USING ERRCODE='check_violation';
          END IF;
          SELECT jsonb_agg(selected.question->'id' ORDER BY selected.ordinality) INTO selected_ids
            FROM jsonb_array_elements(NEW.snapshot->'questions') WITH ORDINALITY AS selected(question, ordinality);
          IF NEW.snapshot->'variant_selection' IS DISTINCT FROM jsonb_build_object('question_ids',selected_ids,'attempt_number',NEW.number) OR
             NOT(selected_ids @> COALESCE(config->'mandatory_question_ids','[]'::jsonb)) OR
             (SELECT count(DISTINCT id) FROM jsonb_array_elements_text(selected_ids) AS ids(id)) IS DISTINCT FROM jsonb_array_length(selected_ids)::bigint OR
             EXISTS(SELECT 1 FROM jsonb_array_elements(NEW.snapshot->'questions') AS selected(question)
               WHERE NOT EXISTS(SELECT 1 FROM jsonb_array_elements(parent_snapshot->'questions') AS original(question)
                                WHERE original.question=selected.question)) OR
             EXISTS(SELECT 1 FROM jsonb_each_text(COALESCE(config->'topic_quotas','{{}}'::jsonb)) AS quota(topic, n)
               WHERE (SELECT count(*) FROM jsonb_array_elements(NEW.snapshot->'questions') AS selected(question)
                      WHERE selected.question->>'pool_group'=quota.topic)<quota.n::integer) THEN
            RAISE EXCEPTION 'knowledge_attempt_snapshot_mismatch' USING ERRCODE='check_violation';
          END IF;
          RETURN NEW;
        END $$''')
    op.execute(f'DROP TRIGGER knowledge_check_attempts_integrity ON {target}')
    op.execute(f'''CREATE TRIGGER knowledge_check_attempts_integrity BEFORE INSERT OR UPDATE ON {target}
        FOR EACH ROW EXECUTE FUNCTION "{schema}".knowledge_variant_attempt_integrity()''')


def create_practice_observations(schema: str) -> None:
    table = 'practice_observations'
    target = f'"{schema}".{table}'
    op.create_table(
        table,
        sa.Column('id', UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', UUID(as_uuid=True), sa.ForeignKey(f'{schema}.tenants.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('enrollment_id', UUID(as_uuid=True), sa.ForeignKey(f'{schema}.enrollments.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('learner_id', UUID(as_uuid=True), sa.ForeignKey(f'{schema}.users.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('observer_id', UUID(as_uuid=True), sa.ForeignKey(f'{schema}.users.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('created_by_user_id', UUID(as_uuid=True), sa.ForeignKey(f'{schema}.users.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('title', sa.Text, nullable=False),
        sa.Column('checklist_snapshot', JSONB, nullable=False),
        sa.Column('result_snapshot', JSONB, nullable=True),
        sa.Column('observer_note', sa.Text, nullable=True),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint('learner_id <> observer_id AND length(title) BETWEEN 1 AND 300', name='ck_practice_observation_fields'),
        sa.CheckConstraint("jsonb_typeof(checklist_snapshot)='array' AND jsonb_array_length(checklist_snapshot) BETWEEN 1 AND 30", name='ck_practice_observation_checklist'),
        sa.CheckConstraint("(submitted_at IS NULL AND result_snapshot IS NULL AND observer_note IS NULL) OR (submitted_at IS NOT NULL AND result_snapshot IS NOT NULL AND submitted_at>=created_at AND jsonb_typeof(result_snapshot)='array' AND length(COALESCE(observer_note,''))<=2000)", name='ck_practice_observation_state'),
        schema=schema,
    )
    op.create_index('ix_practice_observation_enrollment', table, ['tenant_id', 'enrollment_id'], schema=schema)
    op.create_index('ix_practice_observation_observer', table, ['tenant_id', 'observer_id'], schema=schema)
    tenant = "tenant_id=NULLIF(current_setting('app.tenant_id',true),'')::uuid"
    actor = "NULLIF(current_setting('app.user_id',true),'')::uuid"
    manager = "current_setting('app.practice_manager',true)='true'"
    superadmin = "current_setting('app.is_superadmin',true)='true'"
    op.execute(f'ALTER TABLE {target} ENABLE ROW LEVEL SECURITY')
    op.execute(f'ALTER TABLE {target} FORCE ROW LEVEL SECURITY')
    op.execute(f'REVOKE ALL ON {target} FROM PUBLIC,lms_app')
    for role in ('anon', 'authenticated', 'service_role', 'lms_recovery'):
        op.execute(f"DO $$ BEGIN IF EXISTS(SELECT 1 FROM pg_roles WHERE rolname='{role}') THEN EXECUTE 'REVOKE ALL ON {target} FROM {role}'; END IF; END $$")
    op.execute(f'GRANT SELECT,INSERT,DELETE,UPDATE(result_snapshot,observer_note,submitted_at) ON {target} TO lms_app')
    op.execute(f'CREATE POLICY practice_observation_read ON {target} FOR SELECT TO lms_app USING ({tenant} AND ({manager} OR observer_id={actor} OR {superadmin}))')
    op.execute(f'''CREATE POLICY practice_observation_insert ON {target} FOR INSERT TO lms_app WITH CHECK (
        {tenant} AND {manager} AND created_by_user_id={actor} AND submitted_at IS NULL AND EXISTS(
            SELECT 1 FROM "{schema}".enrollments AS e WHERE e.id={table}.enrollment_id
                AND e.tenant_id={table}.tenant_id AND e.user_id={table}.learner_id
        ) AND EXISTS(SELECT 1 FROM "{schema}".users AS u WHERE u.id={table}.observer_id
            AND u.tenant_id={table}.tenant_id AND u.role='student' AND u.status='active' AND u.is_active))''')
    op.execute(f'''CREATE POLICY practice_observation_submit ON {target} FOR UPDATE TO lms_app
        USING ({tenant} AND observer_id={actor})
        WITH CHECK ({tenant} AND observer_id={actor} AND submitted_at IS NOT NULL)''')
    op.execute(f'CREATE POLICY practice_observation_purge ON {target} FOR DELETE TO lms_app USING ({tenant} AND {superadmin})')
    op.execute(f'''CREATE FUNCTION "{schema}".practice_observation_integrity() RETURNS trigger
        LANGUAGE plpgsql SET search_path="{schema}",pg_temp AS $$
        BEGIN
          IF TG_OP='UPDATE' THEN
            IF OLD.submitted_at IS NOT NULL OR NEW.submitted_at IS NULL OR
                (NEW.id,NEW.tenant_id,NEW.enrollment_id,NEW.learner_id,NEW.observer_id,NEW.created_by_user_id,NEW.title,NEW.checklist_snapshot,NEW.created_at)
                IS DISTINCT FROM
                (OLD.id,OLD.tenant_id,OLD.enrollment_id,OLD.learner_id,OLD.observer_id,OLD.created_by_user_id,OLD.title,OLD.checklist_snapshot,OLD.created_at) OR
                (SELECT array_agg(item->>'key' ORDER BY item->>'key') FROM jsonb_array_elements(NEW.result_snapshot) AS results(item))
                IS DISTINCT FROM
                (SELECT array_agg(item->>'key' ORDER BY item->>'key') FROM jsonb_array_elements(OLD.checklist_snapshot) AS criteria(item)) OR
                EXISTS(SELECT 1 FROM jsonb_array_elements(NEW.result_snapshot) AS results(item)
                       WHERE item->>'status' IS NULL OR item->>'status' NOT IN ('met','needs_repeat')) THEN
              RAISE EXCEPTION 'practice_observation_immutable_or_invalid' USING ERRCODE='check_violation';
            END IF;
          END IF;
          RETURN NEW;
        END $$''')
    op.execute(f'''CREATE TRIGGER practice_observation_integrity BEFORE UPDATE ON {target}
        FOR EACH ROW EXECUTE FUNCTION "{schema}".practice_observation_integrity()''')


def upgrade() -> None:
    schema = schema_name()
    op.add_column('quizzes', sa.Column('variant_config', JSONB, nullable=True), schema=schema)
    create_quiz_variant_attempts(schema)
    install_knowledge_attempt_validation(schema)
    create_practice_observations(schema)


def downgrade() -> None:
    schema = schema_name()
    evidence = ('practice_observations', 'quiz_variant_attempts', 'knowledge_check_attempts', 'quiz_attempts', 'quizzes')
    targets = [f'"{schema}"."{table}"' for table in evidence]
    op.execute("SET LOCAL lock_timeout='5s'")
    op.execute(f'LOCK TABLE {", ".join(targets)} IN ACCESS EXCLUSIVE MODE')
    for table in targets:
        op.execute(f'ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY')
    op.execute(f'''DO $$ BEGIN
        IF EXISTS(SELECT 1 FROM "{schema}".practice_observations)
            OR EXISTS(SELECT 1 FROM "{schema}".quiz_variant_attempts)
            OR EXISTS(SELECT 1 FROM "{schema}".knowledge_check_attempts WHERE snapshot ? 'variant_selection')
            OR EXISTS(SELECT 1 FROM "{schema}".quiz_attempts WHERE evidence_snapshot ? 'variant_selection')
            OR EXISTS(SELECT 1 FROM "{schema}".quizzes WHERE variant_config IS NOT NULL) THEN
            RAISE EXCEPTION '0196 retains learning workflow evidence; keep the additive schema for application rollback';
        END IF;
    END $$''')
    for table in targets[2:]:
        op.execute(f'ALTER TABLE {table} FORCE ROW LEVEL SECURITY')
    op.drop_table('practice_observations', schema=schema)
    op.execute(f'DROP FUNCTION "{schema}".practice_observation_integrity()')
    target = f'"{schema}".knowledge_check_attempts'
    op.execute(f'DROP TRIGGER knowledge_check_attempts_integrity ON {target}')
    op.execute(f'''CREATE TRIGGER knowledge_check_attempts_integrity BEFORE INSERT OR UPDATE ON {target}
        FOR EACH ROW EXECUTE FUNCTION "{schema}".knowledge_check_integrity()''')
    op.execute(f'DROP FUNCTION "{schema}".knowledge_variant_attempt_integrity()')
    op.drop_table('quiz_variant_attempts', schema=schema)
    op.drop_column('quizzes', 'variant_config', schema=schema)
