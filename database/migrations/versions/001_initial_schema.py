"""Initial Database Schema Baseline.

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-07-31

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Initial baseline schema upgrade handler."""
    # Extensions & initial tables will be defined in subsequent feature modules.
    pass


def downgrade() -> None:
    """Initial baseline schema downgrade handler."""
    pass
