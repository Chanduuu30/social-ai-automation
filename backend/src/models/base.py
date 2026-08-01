"""
SQLAlchemy 2.0 Declarative Base Class Definition.

Establishes naming conventions, model metadata registry, and automatic
snake_case table name generation.
"""

import re
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase, declared_attr

# Naming convention for PostgreSQL constraints to ensure consistent migrations
POSTGRES_NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Abstract Base Class for all SQLAlchemy ORM models."""

    metadata = MetaData(naming_convention=POSTGRES_NAMING_CONVENTION)

    @declared_attr.directive
    def __tablename__(cls) -> str:
        """Automatically generates snake_case database table name from class name."""
        name = cls.__name__
        return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
