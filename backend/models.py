# =============================================================================
# Database Models
# =============================================================================
# Models define the structure of your database tables using Python classes.
# Each class = one table. Each attribute = one column.
#
# SQLAlchemy uses "mapped_column" to define columns with type hints. The
# Mapped[str] annotation tells Python (and your IDE) what type the column is,
# while mapped_column() tells the database the constraints (max length, etc.).
# =============================================================================

from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class User(Base):
    # The actual table name in PostgreSQL. By convention, table names are
    # plural and lowercase.
    __tablename__ = "users"

    # Primary key — auto-incrementing integer. PostgreSQL handles the
    # incrementing automatically.
    id: Mapped[int] = mapped_column(primary_key=True)

    # unique=True means no two users can have the same email.
    # nullable=False means this column can't be empty (NULL).
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    name: Mapped[str] = mapped_column(String(255), nullable=False)

    # The hashed version of the user's password. We NEVER store plain-text
    # passwords — see auth.py for how hashing works.
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    # server_default=func.now() tells PostgreSQL to set this to the current
    # time automatically when a row is inserted. The "server" part means the
    # database handles it, not Python.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
