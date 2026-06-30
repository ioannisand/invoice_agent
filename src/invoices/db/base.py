"""Declarative base for all ORM models.

Every table class inherits from `Base`. SQLAlchemy collects them on `Base.metadata`,
which is what creates (and later migrates) the schema.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
