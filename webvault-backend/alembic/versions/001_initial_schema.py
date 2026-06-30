"""Initial database schema.

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-06-29 18:00:00.000000
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. users table
    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("username", sa.String(length=100), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=True),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("avatar_url", sa.Text(), nullable=True),
        sa.Column("role", sa.String(length=50), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column("is_verified", sa.Boolean(), nullable=True),
        sa.Column("plan", sa.String(length=50), nullable=True),
        sa.Column("crawl_quota", sa.Integer(), nullable=True),
        sa.Column("crawls_used", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_login", sa.DateTime(timezone=True), nullable=True),
        sa.Column("meta", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("username"),
    )
    op.create_index(op.f("idx_users_email"), "users", ["email"], unique=True)
    op.create_index(op.f("idx_users_role"), "users", ["role"], unique=False)

    # 2. projects table
    op.create_table(
        "projects",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("base_url", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("meta", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_projects_base_url"), "projects", ["base_url"], unique=False)
    op.create_index(op.f("idx_projects_user_id"), "projects", ["user_id"], unique=False)

    # 3. crawls table
    op.create_table(
        "crawls",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("project_id", sa.UUID(), nullable=True),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("crawl_depth", sa.Integer(), nullable=True),
        sa.Column("max_pages", sa.Integer(), nullable=True),
        sa.Column("respect_robots", sa.Boolean(), nullable=True),
        sa.Column("follow_external_links", sa.Boolean(), nullable=True),
        sa.Column("include_pdfs", sa.Boolean(), nullable=True),
        sa.Column("include_images", sa.Boolean(), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("pages_discovered", sa.Integer(), nullable=True),
        sa.Column("pages_crawled", sa.Integer(), nullable=True),
        sa.Column("pages_failed", sa.Integer(), nullable=True),
        sa.Column("images_extracted", sa.Integer(), nullable=True),
        sa.Column("pdfs_extracted", sa.Integer(), nullable=True),
        sa.Column("emails_extracted", sa.Integer(), nullable=True),
        sa.Column("phones_extracted", sa.Integer(), nullable=True),
        sa.Column("tables_extracted", sa.Integer(), nullable=True),
        sa.Column("keywords_extracted", sa.Integer(), nullable=True),
        sa.Column("crawl_speed_pages_per_min", sa.Float(), nullable=True),
        sa.Column("queue_size", sa.Integer(), nullable=True),
        sa.Column("error_count", sa.Integer(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("robots_txt_content", sa.Text(), nullable=True),
        sa.Column("crawl_log", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("error_log", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("celery_task_id", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_crawls_created_at"), "crawls", ["created_at"], unique=False)
    op.create_index(op.f("idx_crawls_status"), "crawls", ["status"], unique=False)
    op.create_index(op.f("idx_crawls_url"), "crawls", ["url"], unique=False)
    op.create_index(op.f("idx_crawls_user_id"), "crawls", ["user_id"], unique=False)

    # 4. pages table
    op.create_table(
        "pages",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("canonical_url", sa.Text(), nullable=True),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("meta_description", sa.Text(), nullable=True),
        sa.Column("meta_keywords", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("meta_author", sa.Text(), nullable=True),
        sa.Column("meta_og_title", sa.Text(), nullable=True),
        sa.Column("meta_og_description", sa.Text(), nullable=True),
        sa.Column("meta_og_image", sa.Text(), nullable=True),
        sa.Column("meta_twitter_card", sa.Text(), nullable=True),
        sa.Column("h1_tags", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("h2_tags", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("h3_tags", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("word_count", sa.Integer(), nullable=True),
        sa.Column("paragraph_count", sa.Integer(), nullable=True),
        sa.Column("full_text", sa.Text(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("ai_category", sa.String(length=255), nullable=True),
        sa.Column("ai_tags", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("ai_keywords", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("embedding_id", sa.String(length=255), nullable=True),
        sa.Column("language", sa.String(length=10), nullable=True),
        sa.Column("is_duplicate", sa.Boolean(), nullable=True),
        sa.Column("duplicate_of", sa.UUID(), nullable=True),
        sa.Column("status_code", sa.Integer(), nullable=True),
        sa.Column("content_type", sa.Text(), nullable=True),
        sa.Column("load_time_ms", sa.Integer(), nullable=True),
        sa.Column("page_size_bytes", sa.Integer(), nullable=True),
        sa.Column("depth", sa.Integer(), nullable=True),
        sa.Column("crawl_status", sa.String(length=50), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("crawled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["duplicate_of"], ["pages.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_pages_ai_category"), "pages", ["ai_category"], unique=False)
    op.create_index(op.f("idx_pages_crawl_id"), "pages", ["crawl_id"], unique=False)
    op.create_index(op.f("idx_pages_crawled_at"), "pages", ["crawled_at"], unique=False)
    op.create_index(op.f("idx_pages_is_duplicate"), "pages", ["is_duplicate"], unique=False)
    op.create_index(op.f("idx_pages_url"), "pages", ["url"], unique=False)
    op.create_index(op.f("idx_pages_user_id"), "pages", ["user_id"], unique=False)

    # 5. images table
    op.create_table(
        "images",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=False),
        sa.Column("page_id", sa.UUID(), nullable=True),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("src_url", sa.Text(), nullable=False),
        sa.Column("alt_text", sa.Text(), nullable=True),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("file_size_bytes", sa.Integer(), nullable=True),
        sa.Column("mime_type", sa.String(length=50), nullable=True),
        sa.Column("local_path", sa.Text(), nullable=True),
        sa.Column("is_downloaded", sa.Boolean(), nullable=True),
        sa.Column("ai_description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["page_id"], ["pages.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_images_crawl_id"), "images", ["crawl_id"], unique=False)
    op.create_index(op.f("idx_images_page_id"), "images", ["page_id"], unique=False)

    # 6. pdf_files table
    op.create_table(
        "pdf_files",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=False),
        sa.Column("page_id", sa.UUID(), nullable=True),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("src_url", sa.Text(), nullable=False),
        sa.Column("file_name", sa.Text(), nullable=True),
        sa.Column("file_size_bytes", sa.Integer(), nullable=True),
        sa.Column("page_count", sa.Integer(), nullable=True),
        sa.Column("extracted_text", sa.Text(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("ai_keywords", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("ai_category", sa.String(length=255), nullable=True),
        sa.Column("local_path", sa.Text(), nullable=True),
        sa.Column("is_downloaded", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["page_id"], ["pages.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_pdf_files_crawl_id"), "pdf_files", ["crawl_id"], unique=False)
    op.create_index(op.f("idx_pdf_files_page_id"), "pdf_files", ["page_id"], unique=False)

    # 7. keywords table
    op.create_table(
        "keywords",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("keyword", sa.String(length=500), nullable=False),
        sa.Column("frequency", sa.Integer(), nullable=True),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("source", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_keywords_crawl_id"), "keywords", ["crawl_id"], unique=False)
    op.create_index(op.f("idx_keywords_keyword"), "keywords", ["keyword"], unique=False)
    op.create_index(op.f("idx_keywords_score"), "keywords", ["score"], unique=False)

    # 8. search_indexes table
    op.create_table(
        "search_indexes",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("meilisearch_index_uid", sa.String(length=255), nullable=True),
        sa.Column("chromadb_collection_name", sa.String(length=255), nullable=True),
        sa.Column("total_documents", sa.Integer(), nullable=True),
        sa.Column("index_status", sa.String(length=50), nullable=True),
        sa.Column("last_indexed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_search_indexes_crawl_id"), "search_indexes", ["crawl_id"], unique=False)

    # 9. reports table
    op.create_table(
        "reports",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("stats", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("categories", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("top_keywords", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("contact_summary", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("error_summary", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("ai_insights", sa.Text(), nullable=True),
        sa.Column("is_public", sa.Boolean(), nullable=True),
        sa.Column("share_token", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_reports_crawl_id"), "reports", ["crawl_id"], unique=False)
    op.create_index(op.f("idx_reports_user_id"), "reports", ["user_id"], unique=False)

    # 10. contacts table
    op.create_table(
        "contacts",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=False),
        sa.Column("page_id", sa.UUID(), nullable=True),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("contact_type", sa.String(length=50), nullable=True),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("context", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["page_id"], ["pages.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("crawl_id", "contact_type", "value", name="uq_contacts_crawl_type_value"),
    )
    op.create_index(op.f("idx_contacts_crawl_id"), "contacts", ["crawl_id"], unique=False)
    op.create_index(op.f("idx_contacts_type"), "contacts", ["contact_type"], unique=False)

    # 11. links table
    op.create_table(
        "links",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=False),
        sa.Column("source_page_id", sa.UUID(), nullable=True),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("href", sa.Text(), nullable=False),
        sa.Column("anchor_text", sa.Text(), nullable=True),
        sa.Column("is_internal", sa.Boolean(), nullable=True),
        sa.Column("is_broken", sa.Boolean(), nullable=True),
        sa.Column("status_code", sa.Integer(), nullable=True),
        sa.Column("link_type", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_page_id"], ["pages.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_links_crawl_id"), "links", ["crawl_id"], unique=False)
    op.create_index(op.f("idx_links_is_internal"), "links", ["is_internal"], unique=False)

    # 12. tables_data table
    op.create_table(
        "tables_data",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=False),
        sa.Column("page_id", sa.UUID(), nullable=True),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("table_html", sa.Text(), nullable=True),
        sa.Column("table_data", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("headers", sa.ARRAY(sa.Text()), nullable=True),
        sa.Column("row_count", sa.Integer(), nullable=True),
        sa.Column("col_count", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["page_id"], ["pages.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_tables_data_crawl_id"), "tables_data", ["crawl_id"], unique=False)

    # 13. sessions table
    op.create_table(
        "sessions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("token_hash", sa.String(length=512), nullable=False),
        sa.Column("ip_address", sa.String(length=50), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_sessions_token_hash"), "sessions", ["token_hash"], unique=False)
    op.create_index(op.f("idx_sessions_user_id"), "sessions", ["user_id"], unique=False)

    # 14. search_history table
    op.create_table(
        "search_history",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("crawl_id", sa.UUID(), nullable=True),
        sa.Column("query", sa.Text(), nullable=False),
        sa.Column("filters", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("result_count", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_search_history_created_at"), "search_history", ["created_at"], unique=False)
    op.create_index(op.f("idx_search_history_user_id"), "search_history", ["user_id"], unique=False)

    # 15. logs table
    op.create_table(
        "logs",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=True),
        sa.Column("crawl_id", sa.UUID(), nullable=True),
        sa.Column("level", sa.String(length=20), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("module", sa.String(length=100), nullable=True),
        sa.Column("extra", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crawl_id"], ["crawls.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("idx_logs_created_at"), "logs", ["created_at"], unique=False)
    op.create_index(op.f("idx_logs_crawl_id"), "logs", ["crawl_id"], unique=False)
    op.create_index(op.f("idx_logs_level"), "logs", ["level"], unique=False)
    op.create_index(op.f("idx_logs_user_id"), "logs", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_table("logs")
    op.drop_table("search_history")
    op.drop_table("sessions")
    op.drop_table("tables_data")
    op.drop_table("links")
    op.drop_table("contacts")
    op.drop_table("reports")
    op.drop_table("search_indexes")
    op.drop_table("keywords")
    op.drop_table("pdf_files")
    op.drop_table("images")
    op.drop_table("pages")
    op.drop_table("crawls")
    op.drop_table("projects")
    op.drop_table("users")
