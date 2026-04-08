# =============================================================================
# Database Connection Setup
# =============================================================================
# This module creates the database connection and provides a way to get
# database sessions. A "session" is like a conversation with the database —
# you open one, run some queries, then close it.
#
# We use SQLAlchemy, which is an ORM (Object-Relational Mapper). An ORM lets
# you interact with the database using Python classes instead of writing raw
# SQL. For example, instead of:
#   SELECT * FROM users WHERE id = 1
# You write:
#   db.get(User, 1)
# =============================================================================

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Read the database connection string from environment variables.
# This comes from the .env file via Docker (see docker-compose.yml).
# Format: postgresql://username:password@hostname:port/database_name
DATABASE_URL = os.environ["DATABASE_URL"]

# The "engine" is SQLAlchemy's connection to the database. It manages a pool
# of connections so we don't open/close one for every single query.
engine = create_engine(DATABASE_URL)

# A session factory. Each call to SessionLocal() creates a new session.
# Think of it like a template for creating database conversations.
SessionLocal = sessionmaker(bind=engine)


# Base class that all our models (User, etc.) inherit from. SQLAlchemy uses
# this to keep track of all tables and their relationships.
class Base(DeclarativeBase):
    pass


def get_db():
    """
    Dependency that provides a database session to API endpoints.

    FastAPI's "Depends" system calls this function automatically when an
    endpoint needs a database session. The "yield" keyword makes this a
    generator — the session is created before the endpoint runs and closed
    after it finishes, even if an error occurs (thanks to the finally block).

    Usage in an endpoint:
        @app.get("/users")
        def list_users(db: Session = Depends(get_db)):
            return db.query(User).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
