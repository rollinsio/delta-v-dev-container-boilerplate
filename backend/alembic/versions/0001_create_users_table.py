"""Create users table

Revision ID: 0001
Revises:
Create Date: 2026-04-08
"""
# =============================================================================
# Migration: Create the users table
# =============================================================================
# This is the first migration — it creates the initial database table.
#
# Every migration has two functions:
#   upgrade()   — what to do when applying this migration (moving forward)
#   downgrade() — what to do when reverting this migration (rolling back)
#
# The revision chain (revision/down_revision) links migrations in order:
#   None <-- 0001 <-- 0002 <-- ...
# Alembic follows this chain to know which migrations to apply and in what order.
# =============================================================================

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Unique identifier for this migration.
revision: str = "0001"

# The migration that must be applied before this one. None = this is the first.
down_revision: Union[str, None] = None

branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the users table with core fields."""
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(255), unique=True, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),  # Database sets this automatically on insert
        ),
    )


def downgrade() -> None:
    """Remove the users table entirely (irreversible data loss!)."""
    op.drop_table("users")
