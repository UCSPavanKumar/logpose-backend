"""add pin_hash to address

Revision ID: f1a2b3c4d5e6
Revises: e88e8ab6b217
Create Date: 2026-12-17

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'f1a2b3c4d5e6'
down_revision: Union[str, Sequence[str], None] = 'e88e8ab6b217'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('address', sa.Column('pin_hash', sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column('address', 'pin_hash')
