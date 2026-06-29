"""add agent run token usage fields

Revision ID: 0002_agent_run_token_usage
Revises: 0001_initial
Create Date: 2026-06-25
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002_agent_run_token_usage"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("agent_runs", sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column(
        "agent_runs",
        sa.Column("agent_name", sa.String(length=120), nullable=False, server_default="operations_agent"),
    )
    op.add_column(
        "agent_runs",
        sa.Column("token_usage", sa.JSON(), nullable=False, server_default=sa.text("'[]'::json")),
    )
    op.add_column(
        "agent_runs",
        sa.Column("total_tokens", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "agent_runs",
        sa.Column("estimated_cost", sa.Float(), nullable=False, server_default="0"),
    )
    op.create_index("ix_agent_runs_user_id", "agent_runs", ["user_id"])
    op.create_foreign_key(
        "fk_agent_runs_user_id_users",
        "agent_runs",
        "users",
        ["user_id"],
        ["id"],
    )
    op.alter_column("agent_runs", "agent_name", server_default=None)
    op.alter_column("agent_runs", "token_usage", server_default=None)
    op.alter_column("agent_runs", "total_tokens", server_default=None)
    op.alter_column("agent_runs", "estimated_cost", server_default=None)


def downgrade() -> None:
    op.drop_constraint("fk_agent_runs_user_id_users", "agent_runs", type_="foreignkey")
    op.drop_index("ix_agent_runs_user_id", table_name="agent_runs")
    op.drop_column("agent_runs", "estimated_cost")
    op.drop_column("agent_runs", "total_tokens")
    op.drop_column("agent_runs", "token_usage")
    op.drop_column("agent_runs", "agent_name")
    op.drop_column("agent_runs", "user_id")
