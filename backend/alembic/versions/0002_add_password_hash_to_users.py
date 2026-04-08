"""Add password_hash to users

Revision ID: 0002
Revises: 0001
Create Date: 2026-04-08
"""
# =============================================================================
# Migration: Add password_hash column to users
# =============================================================================
# This migration adds the password_hash column needed for authentication.
#
# server_default="" is set so existing rows (if any) get an empty string
# instead of NULL, since the column is NOT NULL. In a production system with
# real users, you'd handle this more carefully (e.g., requiring a password
# reset).
# =============================================================================

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002"
down_revision: Union[str, None] = "0001"  # This runs after migration 0001
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add the password_hash column to the users table."""
    op.add_column(
        "users",
        sa.Column("password_hash", sa.String(255), nullable=False, server_default=""),
    )


def downgrade() -> None:
    """Remove the password_hash column."""
    op.drop_column("users", "password_hash")
