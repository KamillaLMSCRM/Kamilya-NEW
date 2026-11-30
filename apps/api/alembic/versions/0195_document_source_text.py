"""Allow source-bound searchable chunks before vectors are available."""

from alembic import op

revision = "0195"
down_revision = "0194"
branch_labels = depends_on = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE document_embeddings
        DROP CONSTRAINT ck_document_embeddings_provenance_state,
        ADD CONSTRAINT ck_document_embeddings_provenance_state
            CHECK (embedding_provenance_state IN
                ('legacy_unclassified', 'verified', 'source_text')) NOT VALID,
        ADD CONSTRAINT ck_document_embeddings_source_text
            CHECK (embedding_provenance_state <> 'source_text' OR (
                embedding IS NULL
                AND embedding_provider IS NULL AND embedding_model IS NULL
                AND embedding_revision IS NULL AND embedding_indexed_at IS NULL
                AND embedding_native_dimensions IS NULL AND embedding_storage_dimensions IS NULL
                AND embedding_index_revision_id IS NULL AND embedding_reindex_run_id IS NULL
                AND embedding_source_revision IS NOT NULL
                AND embedding_source_revision ~ '^document:[0-9a-f]{64}$'
                AND embedding_content_sha256 IS NOT NULL AND chunk_index IS NOT NULL
                AND chunk_index >= 0
            )) NOT VALID
    """)
    op.execute("""
        CREATE INDEX ix_document_embeddings_source_text_fts
        ON document_embeddings USING GIN (embedding_fts)
        WHERE embedding_provenance_state = 'source_text'
    """)


def downgrade() -> None:
    op.execute("DROP INDEX ix_document_embeddings_source_text_fts")
    op.execute("DELETE FROM document_embeddings WHERE embedding_provenance_state = 'source_text'")
    op.execute("""
        ALTER TABLE document_embeddings
        DROP CONSTRAINT ck_document_embeddings_source_text,
        DROP CONSTRAINT ck_document_embeddings_provenance_state,
        ADD CONSTRAINT ck_document_embeddings_provenance_state
            CHECK (embedding_provenance_state IN ('legacy_unclassified', 'verified')) NOT VALID
    """)
