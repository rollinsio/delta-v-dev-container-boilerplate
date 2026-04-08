# =============================================================================
# Alembic Environment Configuration
# =============================================================================
# This file tells Alembic how to connect to the database and which models
# to track. Alembic runs this file every time you execute a migration command.
#
# The key concept here is "target_metadata" — by pointing Alembic at our
# SQLAlchemy Base.metadata, it can compare the current database schema against
# our Python models and auto-generate migration scripts.
# =============================================================================

import os
import sys
from logging.config import fileConfig
from pathlib import Path

# Add the backend root directory to Python's import path so we can import
# our modules (database, models). Without this, Python can't find them
# because this file lives in the alembic/ subdirectory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from alembic import context
from sqlalchemy import create_engine

from database import Base

# Import models so SQLAlchemy registers them with Base.metadata.
# Even though we don't use 'models' directly, the import triggers
# SQLAlchemy to discover the User class and its table definition.
import models  # noqa: F401 — registers models with Base.metadata

# Read Alembic's .ini config for logging settings.
config = context.config
fileConfig(config.config_file_name)

# This is how Alembic knows about our tables. Base.metadata contains
# the schema definitions for every model that inherits from Base.
target_metadata = Base.metadata


def run_migrations_online():
    """Run migrations against a live database."""
    # Create a database connection using the URL from environment variables.
    connectable = create_engine(os.environ["DATABASE_URL"])

    with connectable.connect() as connection:
        # Tell Alembic to use this connection and compare against our models.
        context.configure(connection=connection, target_metadata=target_metadata)

        # Run all pending migrations inside a transaction. If any migration
        # fails, the entire batch is rolled back (nothing half-applied).
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
